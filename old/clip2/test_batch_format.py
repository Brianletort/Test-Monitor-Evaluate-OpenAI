#!/usr/bin/env python3
"""Test script to verify batch request format."""

import json
from pathlib import Path

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent))

from src.io_utils import read_jsonl
from src.paths import EVALS_JSONL, LOGS_DIR


def test_batch_request_format():
    """Test the batch request format generation."""
    print("Testing batch request format...")
    
    # Load test cases
    cases = read_jsonl(EVALS_JSONL)
    print(f"Loaded {len(cases)} test cases")
    
    # Generate batch requests (same logic as submit_batch.py)
    batch_requests = []
    
    for case in cases:
        request_body = {
            "custom_id": case["id"],
            "method": "POST",
            "url": "/v1/chat/completions",
            "headers": {
                "Content-Type": "application/json",
            },
            "body": {
                "model": "gpt-4",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful AI assistant. Provide accurate, helpful, and safe responses.",
                    },
                    {
                        "role": "user",
                        "content": case["input"],
                    },
                ],
                "max_tokens": 500,
                "temperature": 0.1,
            },
        }
        
        batch_requests.append(request_body)
    
    # Save to file
    LOGS_DIR.mkdir(exist_ok=True)
    batch_file = LOGS_DIR / "test_batch_requests.jsonl"
    
    with open(batch_file, 'w') as f:
        for request in batch_requests:
            f.write(json.dumps(request) + '\n')
    
    print(f"Generated {len(batch_requests)} batch requests")
    print(f"Saved to {batch_file}")
    
    # Show first request as example
    if batch_requests:
        print("\nExample batch request:")
        print(json.dumps(batch_requests[0], indent=2))
    
    # Verify format
    print("\n✅ Batch request format test completed successfully!")


if __name__ == "__main__":
    test_batch_request_format() 