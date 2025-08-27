"""Adapter interface for evaluation APIs."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class EvaluationAdapter(ABC):
    """Abstract base class for evaluation adapters."""
    
    @abstractmethod
    def run_evaluation(
        self, 
        input_text: str, 
        reference: str, 
        rubric: str,
        model: str = "gpt-4"
    ) -> Dict[str, Any]:
        """Run a single evaluation and return structured results."""
        pass
    
    @abstractmethod
    def run_batch_evaluation(
        self, 
        cases: List[Dict[str, Any]], 
        model: str = "gpt-4"
    ) -> List[Dict[str, Any]]:
        """Run evaluations for multiple test cases."""
        pass


class CurrentEvaluationAdapter(EvaluationAdapter):
    """Current implementation using OpenAI Chat Completions API."""
    
    def __init__(self, client):
        """Initialize with OpenAI client."""
        self.client = client
    
    def run_evaluation(
        self, 
        input_text: str, 
        reference: str, 
        rubric: str,
        model: str = "gpt-4"
    ) -> Dict[str, Any]:
        """Run evaluation using current approach."""
        from .run_evals import JUDGE_PROMPT_TEMPLATE, EVAL_SCHEMA
        import json
        
        # Get model response
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant. Provide accurate, helpful, and safe responses.",
                },
                {"role": "user", "content": input_text},
            ],
            max_tokens=500,
            temperature=0.1,
        )
        
        model_response = response.choices[0].message.content
        
        # Use judge to evaluate
        judge_prompt = JUDGE_PROMPT_TEMPLATE.format(
            input=input_text,
            reference=reference,
            rubric=rubric,
            model_response=model_response,
        )
        
        judge_response = self.client.chat.completions.create(
            model=model,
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
        
        return {
            "model_response": model_response,
            "evaluation": evaluation,
        }
    
    def run_batch_evaluation(
        self, 
        cases: List[Dict[str, Any]], 
        model: str = "gpt-4"
    ) -> List[Dict[str, Any]]:
        """Run batch evaluation using current approach."""
        results = []
        
        for case in cases:
            eval_result = self.run_evaluation(
                case["input"],
                case["reference"],
                case["rubric"],
                model
            )
            
            # Calculate metrics
            metrics = {
                "accuracy": eval_result["evaluation"]["accuracy"],
                "compliance": 1.0 if eval_result["evaluation"]["compliance"] == "pass" else 0.0,
                "tone": 1.0 if eval_result["evaluation"]["tone"] == "polite" else 0.0,
            }
            
            result = {
                "id": case["id"],
                "input": case["input"],
                "reference": case["reference"],
                "model_response": eval_result["model_response"],
                "evaluation": eval_result["evaluation"],
                "metrics": metrics,
                "labels": case["labels"],
            }
            
            results.append(result)
        
        return results


class FutureEvalsAdapter(EvaluationAdapter):
    """Future adapter for OpenAI Evals API (placeholder)."""
    
    def __init__(self, client):
        """Initialize with OpenAI client."""
        self.client = client
    
    def run_evaluation(
        self, 
        input_text: str, 
        reference: str, 
        rubric: str,
        model: str = "gpt-4"
    ) -> Dict[str, Any]:
        """Run evaluation using OpenAI Evals API (future implementation)."""
        # This would be implemented when the Evals API is available
        # Example:
        # response = self.client.evals.runs.create(
        #     model=model,
        #     input=input_text,
        #     reference=reference,
        #     rubric=rubric,
        #     response_format={"type": "json_schema", ...}
        # )
        # return response.to_dict()
        
        raise NotImplementedError("OpenAI Evals API not yet available")
    
    def run_batch_evaluation(
        self, 
        cases: List[Dict[str, Any]], 
        model: str = "gpt-4"
    ) -> List[Dict[str, Any]]:
        """Run batch evaluation using OpenAI Evals API (future implementation)."""
        # This would be implemented when the Evals API is available
        raise NotImplementedError("OpenAI Evals API not yet available")


def get_evaluation_adapter(client, use_evals_api: bool = False) -> EvaluationAdapter:
    """Factory function to get the appropriate evaluation adapter."""
    if use_evals_api:
        return FutureEvalsAdapter(client)
    else:
        return CurrentEvaluationAdapter(client) 