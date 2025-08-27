#!/usr/bin/env python3
"""Test script to demonstrate webhook tools functionality."""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.webhook_tools import (
    print_webhook_instructions,
    send_signed_test_event,
    send_unsigned_test_event,
    create_test_event,
    list_available_events
)


def test_webhook_tools():
    """Test the webhook tools functionality."""
    print("🔧 Testing Webhook Tools")
    print("=" * 40)
    
    # Test 1: List available events
    print("\n1. Available event types:")
    list_available_events()
    
    # Test 2: Create test events
    print("\n2. Creating test events:")
    eval_event = create_test_event("eval.run.succeeded")
    batch_event = create_test_event("batch.completed")
    
    print(f"Eval event ID: {eval_event['id']}")
    print(f"Batch event ID: {batch_event['id']}")
    
    # Test 3: Print webhook instructions
    print("\n3. Webhook setup instructions:")
    print_webhook_instructions("https://example.ngrok.io")
    
    # Test 4: Test event sending (if server is running)
    print("\n4. Testing event sending:")
    print("Note: This requires the webhook server to be running on localhost:8000")
    print("Start the server with: make serve")
    
    try:
        # Try to send a test event
        send_signed_test_event("eval.run.succeeded")
    except Exception as e:
        print(f"Could not send test event (server may not be running): {e}")
    
    print("\n✅ Webhook tools test completed!")
    print("\nNext steps:")
    print("1. Start the webhook server: make serve")
    print("2. Expose it with ngrok or cloudflared")
    print("3. Use the instructions above to configure in OpenAI dashboard")
    print("4. Test with: python src/webhook_tools.py test --event-type eval.run.succeeded")


if __name__ == "__main__":
    test_webhook_tools() 