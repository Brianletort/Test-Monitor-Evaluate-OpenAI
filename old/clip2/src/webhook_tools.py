"""Webhook tools for testing and configuration."""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_webhook_secret
from src.signing import create_signature
from src.io_utils import print_success, print_error


def print_webhook_instructions(public_url: str) -> None:
    """Print instructions for registering a project-scoped webhook in OpenAI dashboard.
    
    Args:
        public_url: The public URL where the webhook server is accessible
    """
    webhook_url = f"{public_url}/hooks/openai"
    
    instructions = f"""
🔧 OpenAI Webhook Registration Instructions
{'=' * 50}

1. OPENAI DASHBOARD SETUP:
   - Go to https://platform.openai.com/
   - Navigate to your project settings
   - Find the "Webhooks" or "Integrations" section
   - Click "Add Webhook" or "Configure Webhook"

2. WEBHOOK CONFIGURATION:
   - Webhook URL: {webhook_url}
   - Events to subscribe to:
     * eval.run.succeeded
     * batch.completed
   - Secret: {get_webhook_secret()}

3. ALTERNATIVE API METHOD (if available):
   ```python
   import openai
   
   client = openai.OpenAI()
   
   webhook = client.webhooks.create(
       url="{webhook_url}",
       events=["eval.run.succeeded", "batch.completed"],
       secret="{get_webhook_secret()}"
   )
   print(f"Webhook ID: {{webhook.id}}")
   ```

4. TESTING:
   - Use the send_signed_test_event() function to test locally
   - Or use curl commands from test_webhook.py
   - Check logs/webhooks.jsonl for received events
   - View reports/last_webhook.html for HTML reports

5. VERIFICATION:
   - Start your webhook server: python src/webhook_server.py
   - Send a test event using the tools in this module
   - Verify the event appears in logs/webhooks.jsonl
   - Check the HTML report at reports/last_webhook.html

6. TROUBLESHOOTING:
   - Ensure your server is accessible at {public_url}
   - Verify the webhook secret matches your environment
   - Check server logs for any errors
   - Test with curl before configuring in dashboard
"""
    
    print(instructions)


def create_test_event(event_type: str) -> Dict[str, Any]:
    """Create a minimal test event payload.
    
    Args:
        event_type: Type of event to create ("eval.run.succeeded" or "batch.completed")
        
    Returns:
        Dictionary containing the test event payload
    """
    base_event = {
        "id": f"test_{event_type.replace('.', '_')}_{int(datetime.now().timestamp())}",
        "type": event_type,
        "created_at": datetime.now().isoformat(),
        "status": "succeeded" if "succeeded" in event_type else "completed",
    }
    
    if event_type == "eval.run.succeeded":
        base_event.update({
            "model": "gpt-4",
            "total_tests": 20,
            "passed_tests": 18,
            "metrics": {
                "overall_pass_rate": 0.9,
                "avg_accuracy": 0.85,
                "avg_compliance": 1.0,
                "avg_tone": 0.95,
            }
        })
    elif event_type == "batch.completed":
        base_event.update({
            "request_counts": {
                "total": 20,
                "completed": 19,
                "failed": 1
            },
            "output_file_id": "file_test_output_123"
        })
    else:
        # Generic event for unknown types
        base_event.update({
            "data": f"Test data for {event_type}",
            "timestamp": datetime.now().isoformat()
        })
    
    return base_event


def send_signed_test_event(event_type: str, server_url: str = "http://localhost:8000") -> None:
    """Send a signed test event to the webhook server.
    
    Args:
        event_type: Type of event to send ("eval.run.succeeded" or "batch.completed")
        server_url: URL of the webhook server (default: localhost:8000)
    """
    try:
        import requests
        
        # Create test event
        event = create_test_event(event_type)
        event_body = json.dumps(event)
        
        # Sign the event
        secret = get_webhook_secret()
        signature = create_signature(secret, event_body.encode('utf-8'))
        
        # Send to webhook server
        webhook_url = f"{server_url}/hooks/openai"
        
        print_success(f"Sending {event_type} test event to {webhook_url}")
        print(f"Event ID: {event['id']}")
        print(f"Signature: {signature}")
        
        response = requests.post(
            webhook_url,
            headers={
                "Content-Type": "application/json",
                "OpenAI-Signature": signature
            },
            data=event_body,
            timeout=10
        )
        
        if response.status_code == 200:
            print_success("✅ Test event sent successfully!")
            print(f"Response: {response.json()}")
        else:
            print_error(f"❌ Failed to send test event: {response.status_code}")
            print(f"Response: {response.text}")
            
    except ImportError:
        print_error("requests library not available. Install with: pip install requests")
    except Exception as e:
        print_error(f"Failed to send test event: {e}")


def send_unsigned_test_event(event_type: str, server_url: str = "http://localhost:8000") -> None:
    """Send an unsigned test event (for development only).
    
    Args:
        event_type: Type of event to send
        server_url: URL of the webhook server
    """
    try:
        import requests
        
        # Create test event
        event = create_test_event(event_type)
        event_body = json.dumps(event)
        
        # Send to webhook server without signature
        webhook_url = f"{server_url}/hooks/openai"
        
        print_success(f"Sending unsigned {event_type} test event to {webhook_url}")
        print(f"Event ID: {event['id']}")
        
        response = requests.post(
            webhook_url,
            headers={"Content-Type": "application/json"},
            data=event_body,
            timeout=10
        )
        
        if response.status_code == 200:
            print_success("✅ Unsigned test event sent successfully!")
            print(f"Response: {response.json()}")
        else:
            print_error(f"❌ Failed to send unsigned test event: {response.status_code}")
            print(f"Response: {response.text}")
            
    except ImportError:
        print_error("requests library not available. Install with: pip install requests")
    except Exception as e:
        print_error(f"Failed to send unsigned test event: {e}")


def list_available_events() -> None:
    """List available event types for testing."""
    events = [
        "eval.run.succeeded",
        "batch.completed",
        "eval.run.failed",
        "batch.failed"
    ]
    
    print("Available event types for testing:")
    for event in events:
        print(f"  - {event}")
    
    print("\nUsage:")
    print("  send_signed_test_event('eval.run.succeeded')")
    print("  send_signed_test_event('batch.completed')")


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Webhook testing tools")
    parser.add_argument("action", choices=["instructions", "test", "list"], 
                       help="Action to perform")
    parser.add_argument("--url", default="http://localhost:8000",
                       help="Webhook server URL")
    parser.add_argument("--event-type", choices=["eval.run.succeeded", "batch.completed"],
                       help="Event type for testing")
    parser.add_argument("--unsigned", action="store_true",
                       help="Send unsigned event (development only)")
    
    args = parser.parse_args()
    
    if args.action == "instructions":
        print_webhook_instructions(args.url)
    elif args.action == "test":
        if not args.event_type:
            print_error("Please specify --event-type for testing")
            sys.exit(1)
        
        if args.unsigned:
            send_unsigned_test_event(args.event_type, args.url)
        else:
            send_signed_test_event(args.event_type, args.url)
    elif args.action == "list":
        list_available_events()


if __name__ == "__main__":
    main() 