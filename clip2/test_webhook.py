#!/usr/bin/env python3
"""
Test webhook functionality
"""

import requests
import hmac
import hashlib
import time
import json
import os

def test_webhook():
    """Test webhook functionality"""
    print("🔧 Testing Webhook System")
    print("=" * 50)
    
    # Configuration
    webhook_url = 'http://localhost:54321/webhook'
    secret = 'my_secret_key_123'  # Use your actual secret from .env
    
    # Test payload
    payload = {
        'event': 'eval.run.succeeded',
        'data': {
            'test_id': 'case-01',
            'score': 0.95,
            'status': 'completed'
        }
    }
    
    print(f"Webhook URL: {webhook_url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    # Create signature
    timestamp = str(int(time.time()))
    body = json.dumps(payload).encode()
    signed_payload = f'{timestamp}.{body.decode()}'
    signature = hmac.new(secret.encode(), signed_payload.encode(), hashlib.sha256).hexdigest()
    header = f't={timestamp},v1={signature}'
    
    print(f"Timestamp: {timestamp}")
    print(f"Signature: {signature}")
    print(f"Header: {header}")
    
    try:
        headers = {'x-webhook-signature': header, 'Content-Type': 'application/json'}
        print("\nSending webhook request...")
        response = requests.post(webhook_url, json=payload, headers=headers, timeout=10)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            print("✅ Webhook test successful!")
            return True
        else:
            print("❌ Webhook test failed!")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed - is the webhook server running?")
        print("Start it with: python main.py webhook")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def check_server():
    """Check if server is running"""
    print("🔍 Checking if webhook server is running...")
    
    try:
        response = requests.get('http://localhost:54321/docs', timeout=5)
        print(f"✅ Server is running (status: {response.status_code})")
        return True
    except:
        print("❌ Server is not running")
        print("Start it with: python main.py webhook")
        return False

if __name__ == "__main__":
    print("🧪 Webhook Test Script")
    print("=" * 50)
    
    if check_server():
        test_webhook()
    else:
        print("\nTo start the webhook server:")
        print("1. Open a new terminal")
        print("2. Run: python main.py webhook")
        print("3. Then run this test script again") 