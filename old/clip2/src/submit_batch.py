#!/usr/bin/env python3
"""Batch evaluation submission and processing."""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import client
from src.io_utils import (
    read_jsonl,
    write_jsonl,
    print_results_table,
    print_metrics_summary,
    print_success,
    print_error,
    safe_makedirs,
)
from src.metrics import compute_pass_rate
from src.junit_report import write_junit
from src.paths import EVALS_JSONL, LOGS_DIR, REPORTS_DIR


# Batch configuration
BATCH_CONFIG = {
    "model": "gpt-4",
    "max_tokens": 500,
    "temperature": 0.1,
    "system_message": "You are a helpful AI assistant. Provide accurate, helpful, and safe responses.",
}

# Polling configuration
POLL_INTERVAL = 30  # seconds
MAX_POLL_TIME = 3600  # 1 hour max


class BatchEvaluator:
    """Handles batch evaluation submission and processing."""

    def __init__(self):
        """Initialize the batch evaluator."""
        self.cases: List[Dict[str, Any]] = []
        self.batch_requests: List[Dict[str, Any]] = []
        self.batch_id: Optional[str] = None
        self.results: List[Dict[str, Any]] = []

    def load_test_cases(self) -> None:
        """Load test cases from JSONL file."""
        try:
            self.cases = read_jsonl(EVALS_JSONL)
            print_success(f"Loaded {len(self.cases)} test cases from {EVALS_JSONL}")
        except Exception as e:
            print_error(f"Failed to load test cases from {EVALS_JSONL}", e)
            sys.exit(1)

    def generate_batch_requests(self) -> None:
        """Generate batch request bodies for each test case."""
        print_success("Generating batch requests...")
        
        for i, case in enumerate(self.cases):
            request_body = {
                "custom_id": case["id"],
                "method": "POST",
                "url": "/v1/chat/completions",
                "headers": {
                    "Content-Type": "application/json",
                },
                "body": {
                    "model": BATCH_CONFIG["model"],
                    "messages": [
                        {
                            "role": "system",
                            "content": BATCH_CONFIG["system_message"],
                        },
                        {
                            "role": "user",
                            "content": case["input"],
                        },
                    ],
                    "max_tokens": BATCH_CONFIG["max_tokens"],
                    "temperature": BATCH_CONFIG["temperature"],
                },
            }
            
            self.batch_requests.append(request_body)
        
        print_success(f"Generated {len(self.batch_requests)} batch requests")

    def save_batch_requests(self) -> None:
        """Save batch requests to temporary file."""
        try:
            batch_file = LOGS_DIR / "batch_requests.jsonl"
            write_jsonl(self.batch_requests, batch_file)
            print_success(f"Saved batch requests to {batch_file}")
        except Exception as e:
            print_error("Failed to save batch requests", e)
            sys.exit(1)

    def submit_batch(self) -> None:
        """Submit batch job to OpenAI API."""
        try:
            # Check if batch API is available
            if not hasattr(client, 'batches') or not hasattr(client.batches, 'create'):
                raise NotImplementedError(
                    "OpenAI Batch API not available in current SDK version. "
                    "Please upgrade to a version that supports client.batches.create()"
                )
            
            # Create batch job
            batch_job = client.batches.create(
                input_file_id=self._upload_batch_file(),
                endpoint="/v1/chat/completions",
                completion_window="24h",
                metadata={
                    "description": "Evaluation batch run",
                    "timestamp": datetime.now().isoformat(),
                }
            )
            
            self.batch_id = batch_job.id
            print_success(f"Submitted batch job: {self.batch_id}")
            
        except NotImplementedError as e:
            print_error(str(e))
            sys.exit(1)
        except Exception as e:
            print_error("Failed to submit batch job", e)
            sys.exit(1)

    def _upload_batch_file(self) -> str:
        """Upload batch requests file and return file ID."""
        try:
            # Create a temporary file with the batch requests
            batch_file = LOGS_DIR / "batch_requests.jsonl"
            
            # Upload file to OpenAI
            with open(batch_file, 'rb') as f:
                file_upload = client.files.create(
                    file=f,
                    purpose="batch"
                )
            
            print_success(f"Uploaded batch file: {file_upload.id}")
            return file_upload.id
            
        except Exception as e:
            print_error("Failed to upload batch file", e)
            sys.exit(1)

    def poll_batch_status(self) -> None:
        """Poll batch job status until completed."""
        if not self.batch_id:
            print_error("No batch ID available")
            return
        
        print_success(f"Polling batch job {self.batch_id}...")
        
        start_time = time.time()
        while True:
            try:
                # Get batch status
                batch_status = client.batches.retrieve(self.batch_id)
                
                print(f"Status: {batch_status.status} - {batch_status.progress}% complete")
                
                if batch_status.status == "completed":
                    print_success("Batch job completed successfully!")
                    break
                elif batch_status.status in ["failed", "cancelled"]:
                    print_error(f"Batch job {batch_status.status}")
                    sys.exit(1)
                
                # Check timeout
                if time.time() - start_time > MAX_POLL_TIME:
                    print_error("Batch job polling timed out")
                    sys.exit(1)
                
                time.sleep(POLL_INTERVAL)
                
            except Exception as e:
                print_error("Failed to poll batch status", e)
                sys.exit(1)

    def download_results(self) -> None:
        """Download batch results and merge with references."""
        try:
            # Get batch results
            batch_results = client.batches.retrieve(self.batch_id)
            
            if not batch_results.output_file_id:
                print_error("No output file available")
                return
            
            # Download output file
            output_file = client.files.content(batch_results.output_file_id)
            
            # Parse results
            batch_responses = []
            for line in output_file.iter_lines():
                if line:
                    response = json.loads(line)
                    batch_responses.append(response)
            
            print_success(f"Downloaded {len(batch_responses)} batch responses")
            
            # Merge with references and evaluate
            self._merge_and_evaluate(batch_responses)
            
        except Exception as e:
            print_error("Failed to download batch results", e)
            sys.exit(1)

    def _merge_and_evaluate(self, batch_responses: List[Dict[str, Any]]) -> None:
        """Merge batch responses with references and evaluate."""
        print_success("Merging results with references and evaluating...")
        
        # Create lookup for cases by custom_id
        cases_by_id = {case["id"]: case for case in self.cases}
        
        for response in batch_responses:
            custom_id = response.get("custom_id")
            if not custom_id or custom_id not in cases_by_id:
                print_error(f"Unknown custom_id in response: {custom_id}")
                continue
            
            case = cases_by_id[custom_id]
            
            # Extract model response
            try:
                response_body = json.loads(response["response"]["body"])
                model_response = response_body["choices"][0]["message"]["content"]
            except (KeyError, json.JSONDecodeError) as e:
                print_error(f"Failed to parse response for {custom_id}: {e}")
                model_response = ""
            
            # Evaluate using the same judge as run_evals.py
            evaluation = self._evaluate_response(case, model_response)
            
            # Calculate metrics
            metrics = {
                "accuracy": evaluation["accuracy"],
                "compliance": 1.0 if evaluation["compliance"] == "pass" else 0.0,
                "tone": 1.0 if evaluation["tone"] == "polite" else 0.0,
            }
            
            # Determine pass/fail
            thresholds = {"accuracy": 0.8, "compliance": 1.0, "tone": 1.0}
            passed = all(metrics[metric] >= thresholds[metric] for metric in thresholds)
            
            # Create result record
            result = {
                "id": case["id"],
                "input": case["input"],
                "reference": case["reference"],
                "model_response": model_response,
                "evaluation": evaluation,
                "metrics": metrics,
                "passed": passed,
                "labels": case["labels"],
                "timestamp": datetime.now().isoformat(),
                "batch_id": self.batch_id,
            }
            
            self.results.append(result)

    def _evaluate_response(self, case: Dict[str, Any], model_response: str) -> Dict[str, Any]:
        """Evaluate response using the same judge as run_evals.py."""
        try:
            # Import judge components from run_evals
            from src.run_evals import JUDGE_PROMPT_TEMPLATE, EVAL_SCHEMA
            
            # Create judge prompt
            judge_prompt = JUDGE_PROMPT_TEMPLATE.format(
                input=case["input"],
                reference=case["reference"],
                rubric=case["rubric"],
                model_response=model_response,
            )
            
            # Get judge evaluation
            judge_response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert evaluator. Respond only with valid JSON.",
                    },
                    {"role": "user", "content": judge_prompt},
                ],
                response_format=EVAL_SCHEMA,
                max_tokens=300,
                temperature=0.1,
            )
            
            evaluation = json.loads(judge_response.choices[0].message.content)
            return evaluation
            
        except Exception as e:
            print_error(f"Failed to evaluate response for {case['id']}", e)
            return {
                "answer": "",
                "accuracy": 0.0,
                "tone": "neutral",
                "compliance": "fail",
                "rationale": f"Evaluation failed: {str(e)}",
            }

    def save_results(self) -> None:
        """Save batch results to JSONL file."""
        try:
            results_file = LOGS_DIR / "batch_results.jsonl"
            write_jsonl(self.results, results_file)
            print_success(f"Saved {len(self.results)} batch results to {results_file}")
        except Exception as e:
            print_error("Failed to save batch results", e)

    def generate_reports(self) -> None:
        """Generate batch evaluation reports."""
        try:
            # Generate JUnit report
            junit_file = REPORTS_DIR / "batch_junit.xml"
            write_junit(self.results, str(junit_file))
            print_success(f"Generated batch JUnit report: {junit_file}")
            
            # Generate metrics summary
            metrics_file = REPORTS_DIR / "batch_metrics.json"
            metrics = self._compute_metrics()
            with open(metrics_file, "w") as f:
                json.dump(metrics, f, indent=2)
            print_success(f"Generated batch metrics report: {metrics_file}")
            
        except Exception as e:
            print_error("Failed to generate batch reports", e)

    def _compute_metrics(self) -> Dict[str, float]:
        """Compute overall metrics for batch results."""
        if not self.results:
            return {}
        
        # Calculate pass rates
        thresholds = {"accuracy": 0.8, "compliance": 1.0, "tone": 1.0}
        overall_pass_rate, per_metric_pass_rates = compute_pass_rate(
            self.results, thresholds
        )
        
        # Calculate averages
        avg_accuracy = sum(r["metrics"]["accuracy"] for r in self.results) / len(self.results)
        avg_compliance = sum(r["metrics"]["compliance"] for r in self.results) / len(self.results)
        avg_tone = sum(r["metrics"]["tone"] for r in self.results) / len(self.results)
        
        return {
            "overall_pass_rate": overall_pass_rate,
            "avg_accuracy": avg_accuracy,
            "avg_compliance": avg_compliance,
            "avg_tone": avg_tone,
            **per_metric_pass_rates,
        }

    def print_summary(self) -> None:
        """Print batch evaluation summary."""
        if not self.results:
            print_error("No batch results to display")
            return
        
        # Prepare results for table display
        table_data = []
        for result in self.results:
            table_data.append({
                "ID": result["id"],
                "Passed": "✅" if result["passed"] else "❌",
                "Accuracy": f"{result['metrics']['accuracy']:.2f}",
                "Compliance": f"{result['metrics']['compliance']:.2f}",
                "Tone": f"{result['metrics']['tone']:.2f}",
                "Labels": ", ".join(result["labels"]),
            })
        
        # Print results table
        print_results_table(table_data, "Batch Evaluation Results")
        
        # Print metrics summary
        metrics = self._compute_metrics()
        print_metrics_summary(metrics, "Batch Overall Metrics")
        
        # Print pass/fail summary
        passed_count = sum(1 for r in self.results if r["passed"])
        total_count = len(self.results)
        print_success(f"Batch Overall: {passed_count}/{total_count} tests passed ({metrics['overall_pass_rate']:.1%})")


def main():
    """Main batch evaluation function."""
    try:
        # Ensure directories exist
        safe_makedirs(LOGS_DIR)
        safe_makedirs(REPORTS_DIR)
        
        # Initialize batch evaluator
        evaluator = BatchEvaluator()
        
        # Load test cases
        evaluator.load_test_cases()
        
        # Generate batch requests
        evaluator.generate_batch_requests()
        
        # Save batch requests
        evaluator.save_batch_requests()
        
        # Submit batch job
        evaluator.submit_batch()
        
        # Poll for completion
        evaluator.poll_batch_status()
        
        # Download and process results
        evaluator.download_results()
        
        # Save results
        evaluator.save_results()
        
        # Generate reports
        evaluator.generate_reports()
        
        # Print summary
        evaluator.print_summary()
        
        print_success("Batch evaluation completed successfully!")
        
    except KeyboardInterrupt:
        print_error("Batch evaluation interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error("Batch evaluation failed", e)
        sys.exit(1)


if __name__ == "__main__":
    main() 