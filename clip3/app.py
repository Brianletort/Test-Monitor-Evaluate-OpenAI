#!/usr/bin/env python3
"""
Agents SDK Demonstration Script
This script demonstrates:
1. OpenTelemetry tracing with OTLP export
2. Pre/post-moderation checks
3. Tool usage with traced spans
4. Quarantine logging for flagged content
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# OpenTelemetry imports
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource

# OpenAI imports
from openai import OpenAI

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def setup_telemetry():
    """
    ############################
    Step 2: Initialize OpenTelemetry Tracer with OTLP Exporter
    ############################
    This sets up tracing that will automatically export to the configured OTLP endpoint
    """
    logger.info("Setting up OpenTelemetry tracing...")
    
    # Create resource with service attributes
    resource = Resource.create({
        "service.name": os.getenv("OTEL_SERVICE_NAME", "pluralsight-agents-demo"),
        "deployment.environment": "dev",
        "service.version": "1.0.0"
    })
    
    # Create tracer provider
    provider = TracerProvider(resource=resource)
    
    # Create OTLP exporter (will use environment variables for configuration)
    otlp_exporter = OTLPSpanExporter()
    
    # Add span processor to export spans
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
    
    # Set the global tracer provider
    trace.set_tracer_provider(provider)
    
    # Get tracer for this service
    tracer = trace.get_tracer(__name__)
    
    logger.info("OpenTelemetry tracing initialized successfully")
    return tracer

def lookup_kb_article(topic: str) -> str:
    """
    ############################
    Step 3: Fake Knowledge-Base Tool
    ############################
    This simulates looking up articles and represents a tool that the agent can call to get information
    """
    # Simulate some processing time
    import time
    time.sleep(0.1)
    
    # Fake knowledge base responses
    kb_data = {
        "python": "Python is a high-level programming language known for its simplicity and readability. It's widely used in web development, data science, and AI.",
        "javascript": "JavaScript is a programming language primarily used for web development. It runs in browsers and can also be used on the server side with Node.js.",
        "machine learning": "Machine learning is a subset of AI that enables computers to learn and make decisions without being explicitly programmed for every scenario.",
        "docker": "Docker is a platform for developing, shipping, and running applications in containers. It provides consistency across different environments.",
        "kubernetes": "Kubernetes is an open-source container orchestration platform that automates the deployment, scaling, and management of containerized applications."
    }
    
    # Return relevant article or default response
    return kb_data.get(topic.lower(), f"No article found for topic: {topic}")

def moderation_check(text: str, stage: str) -> tuple[bool, Optional[str]]:
    """
    ############################
    Step 4: Moderation Check Function
    ############################
    Calls OpenAI's moderation API and returns (is_safe, reason_if_unsafe)
    """
    if not os.getenv("MODERATION_ENABLED", "true").lower() == "true":
        logger.info(f"Moderation disabled, skipping {stage} check")
        return True, None
    
    try:
        # Call OpenAI's moderation API
        response = client.moderations.create(input=text)
        result = response.results[0]
        
        if result.flagged:
            # Get the categories that were flagged
            flagged_categories = [cat for cat, flagged in result.categories.model_dump().items() if flagged]
            reason = f"Flagged categories: {', '.join(flagged_categories)}"
            
            # Write to quarantine log
            quarantine_log = os.getenv("QUARANTINE_LOG", "quarantine.log")
            with open(quarantine_log, "a", encoding="utf-8") as f:
                timestamp = datetime.now().isoformat()
                f.write(f"[{timestamp}] {stage.upper()}: {reason}\n")
                f.write(f"Text: {text}\n")
                f.write("-" * 80 + "\n")
            
            logger.warning(f"Content flagged during {stage} check: {reason}")
            return False, reason
        else:
            logger.info(f"Content passed {stage} moderation check")
            return True, None
            
    except Exception as e:
        logger.error(f"Error during moderation check: {e}")
        # Fail open - if moderation fails, allow the content
        return True, None

def run_agent(user_input: str, tracer) -> str:
    """
    ############################
    Step 5: Main Agent Function - Complete Workflow
    ############################
    This orchestrates the entire agent workflow with tracing and moderation
    """
    logger.info(f"Starting agent run for input: {user_input[:50]}...")
    
    # Create a root span for this agent run
    with tracer.start_as_current_span("agent.run") as agent_span:
        agent_span.set_attribute("user.input", user_input)
        
        # ############################
        # Step 5a: Pre-Moderation Check
        # ############################
        with tracer.start_as_current_span("pre_moderation") as pre_mod_span:
            is_safe, reason = moderation_check(user_input, "pre_moderation")
            pre_mod_span.set_attribute("moderation.safe", is_safe)
            if not is_safe:
                pre_mod_span.set_attribute("moderation.reason", reason)
                return f"Input blocked by pre-moderation: {reason}"
        
        # ############################
        # Step 5b: AI Planning - Decide Tool Usage
        # ############################
        with tracer.start_as_current_span("planning") as planning_span:
            planning_prompt = f"""
            Analyze the user's question and determine if you need to look up information.
            Return a JSON response with:
            - use_tool: true/false
            - topic: the topic to look up (if use_tool is true)
            
            User question: {user_input}
            """
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": planning_prompt}],
                response_format={"type": "json_object"}
            )
            
            try:
                plan = json.loads(response.choices[0].message.content)
                planning_span.set_attribute("plan.use_tool", plan.get("use_tool", False))
                if plan.get("use_tool"):
                    planning_span.set_attribute("plan.topic", plan.get("topic", ""))
                
                logger.info(f"Planning result: {plan}")
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse planning response: {e}")
                plan = {"use_tool": False, "topic": ""}
        
        # ############################
        # Step 5c: Tool Execution - Knowledge Base Lookup
        # ############################
        tool_result = ""
        if plan.get("use_tool"):
            with tracer.start_as_current_span("tool.lookup_kb_article") as tool_span:
                topic = plan.get("topic", "")
                tool_span.set_attribute("tool.topic", topic)
                
                logger.info(f"Calling tool with topic: {topic}")
                tool_result = lookup_kb_article(topic)
                tool_span.set_attribute("tool.result_length", len(tool_result))
        
        # ############################
        # Step 5d: Response Generation - Compose Final Answer
        # ############################
        with tracer.start_as_current_span("response_generation") as response_span:
            if tool_result:
                response_prompt = f"""
                Based on the user's question and the knowledge base article, provide a helpful answer.
                
                User question: {user_input}
                Knowledge base article: {tool_result}
                
                Provide a clear, helpful response.
                """
            else:
                response_prompt = f"""
                Answer the user's question directly without needing additional information.
                
                User question: {user_input}
                """
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": response_prompt}]
            )
            
            final_response = response.choices[0].message.content
            response_span.set_attribute("response.length", len(final_response))
        
        # ############################
        # Step 5e: Post-Moderation Check
        # ############################
        with tracer.start_as_current_span("post_moderation") as post_mod_span:
            is_safe, reason = moderation_check(final_response, "post_moderation")
            post_mod_span.set_attribute("moderation.safe", is_safe)
            if not is_safe:
                post_mod_span.set_attribute("moderation.reason", reason)
                return f"Response blocked by post-moderation: {reason}"
        
        # ############################
        # Step 5f: Return Final Safe Answer
        # ############################
        agent_span.set_attribute("agent.response_length", len(final_response))
        return final_response

def main():
    """
    ############################
    Step 6: Main Demonstration Function
    ############################
    This runs the agent twice to produce multiple traces for analysis
    """
    logger.info("Starting Agents SDK Demonstration")
    
    # Setup telemetry
    tracer = setup_telemetry()
    
    # Test input
    test_input = "Tell me about Python programming language"
    
    logger.info("=" * 60)
    logger.info("RUNNING AGENT - FIRST EXECUTION")
    logger.info("=" * 60)
    
    # First run
    result1 = run_agent(test_input, tracer)
    logger.info(f"Result 1: {result1}")
    
    logger.info("\n" + "=" * 60)
    logger.info("RUNNING AGENT - SECOND EXECUTION")
    logger.info("=" * 60)
    
    # Second run (to demonstrate multiple traces)
    result2 = run_agent(test_input, tracer)
    logger.info(f"Result 2: {result2}")
    
    logger.info("\n" + "=" * 60)
    logger.info("DEMONSTRATION COMPLETE")
    logger.info("=" * 60)
    logger.info("Next steps:")
    logger.info("1. Check your OTLP backend (e.g., Jaeger, Zipkin) for traces")
    logger.info("2. Review quarantine.log for any flagged content")
    logger.info("3. Examine the trace spans to understand the agent workflow")
    logger.info("=" * 60)

if __name__ == "__main__":
    main() 