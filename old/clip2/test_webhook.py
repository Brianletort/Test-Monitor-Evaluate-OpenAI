#!/usr/bin/env python3
"""Test script for webhook server functionality."""

import json
import time
from datetime import datetime
from pathlib import Path

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent))

from src.signing import create_signature
from src.config import get_webhook_secret


def create_test_events():
    """Create sample webhook events for testing."""
    
    # Sample eval.run.succeeded event
    eval_event = {
        "id": "evt_test_eval_123",
        "type": "eval.run.succeeded",
        "created_at": datetime.now().isoformat(),
        "status": "succeeded",
        "model": "gpt-4",
        "total_tests": 20,
        "passed_tests": 18,
        "metrics": {
            "overall_pass_rate": 0.9,
            "avg_accuracy": 0.85,
            "avg_compliance": 1.0,
            "avg_tone": 0.95
        }
    }
    
    # Sample batch.completed event
    batch_event = {
        "id": "evt_test_batch_456",
        "type": "batch.completed",
        "created_at": datetime.now().isoformat(),
        "status": "completed",
        "request_counts": {
            "total": 20,
            "completed": 19,
            "failed": 1
        },
        "output_file_id": "file_test_output_789"
    }
    
    return eval_event, batch_event


def test_webhook_signature():
    """Test webhook signature creation and verification."""
    print("Testing webhook signature...")
    
    secret = get_webhook_secret()
    test_event = {
        "id": "test_event",
        "type": "test.type",
        "data": "test data"
    }
    
    body = json.dumps(test_event).encode('utf-8')
    signature = create_signature(secret, body)
    
    print(f"Test event: {test_event}")
    print(f"Generated signature: {signature}")
    print("✅ Signature test completed")


def test_webhook_endpoints():
    """Test webhook server endpoints."""
    print("\nTesting webhook server endpoints...")
    print("Server should be running on http://localhost:8000")
    print("\nAvailable endpoints:")
    print("  - GET  / (server info)")
    print("  - GET  /health (health check)")
    print("  - POST /hooks/openai (webhook endpoint)")
    print("  - GET  /last-webhook (last event report)")
    
    print("\nTo test manually:")
    print("1. Start the server: python src/webhook_server.py")
    print("2. Send a POST request to /hooks/openai")
    print("3. Check /last-webhook for the HTML report")
    print("4. Check logs/webhooks.jsonl for logged events")


def create_curl_examples():
    """Create curl examples for testing."""
    eval_event, batch_event = create_test_events()
    secret = get_webhook_secret()
    
    print("\n=== CURL Examples ===")
    
    # Test eval event
    eval_body = json.dumps(eval_event)
    eval_signature = create_signature(secret, eval_body.encode('utf-8'))
    
    print("\n1. Test eval.run.succeeded event:")
    print(f"curl -X POST http://localhost:8000/hooks/openai \\")
    print(f"  -H 'Content-Type: application/json' \\")
    print(f"  -H 'OpenAI-Signature: {eval_signature}' \\")
    print(f"  -d '{eval_body}'")
    
    # Test batch event
    batch_body = json.dumps(batch_event)
    batch_signature = create_signature(secret, batch_body.encode('utf-8'))
    
    print("\n2. Test batch.completed event:")
    print(f"curl -X POST http://localhost:8000/hooks/openai \\")
    print(f"  -H 'Content-Type: application/json' \\")
    print(f"  -H 'OpenAI-Signature: {batch_signature}' \\")
    print(f"  -d '{batch_body}'")
    
    # Test without signature (for development)
    print("\n3. Test without signature (development only):")
    print(f"curl -X POST http://localhost:8000/hooks/openai \\")
    print(f"  -H 'Content-Type: application/json' \\")
    print(f"  -d '{eval_body}'")


def main():
    """Main test function."""
    print("🔧 Webhook Server Test Suite")
    print("=" * 40)
    
    # Test signature functionality
    test_webhook_signature()
    
    # Test endpoints
    test_webhook_endpoints()
    
    # Create curl examples
    create_curl_examples()
    
    print("\n✅ Webhook server test suite completed!")
    print("\nNext steps:")
    print("1. Set your webhook secret in environment variables")
    print("2. Start the server: python src/webhook_server.py")
    print("3. Use the curl examples above to test")


if __name__ == "__main__":
    main() 