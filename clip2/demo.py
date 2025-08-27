#!/usr/bin/env python3
"""
Demo script for the evaluation system
Run with: python demo.py
"""

import subprocess
import time
import json
import requests
import hmac
import hashlib
from utils import read_jsonl

def run_command(cmd, description):
    """Run a command and print description"""
    print(f"\n{'='*60}")
    print(f"🔧 {description}")
    print(f"{'='*60}")
    print(f"Running: {cmd}")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Success!")
        if result.stdout:
            print(result.stdout)
    else:
        print("❌ Error:")
        print(result.stderr)
    
    return result.returncode == 0

def test_webhook():
    """Test webhook functionality"""
    print(f"\n{'='*60}")
    print("🔧 Testing Webhook System")
    print(f"{'='*60}")
    
    # Test webhook payload
    webhook_url = 'http://localhost:54321/webhook'
    secret = 'your_webhook_secret_here'  # Use your actual secret
    payload = {
        'event': 'eval.run.succeeded',
        'data': {
            'test_id': 'case-01',
            'score': 0.95,
            'status': 'completed'
        }
    }
    
    # Create signature
    timestamp = str(int(time.time()))
    body = json.dumps(payload).encode()
    signed_payload = f'{timestamp}.{body.decode()}'
    signature = hmac.new(secret.encode(), signed_payload.encode(), hashlib.sha256).hexdigest()
    header = f't={timestamp},v1={signature}'
    
    try:
        headers = {'x-webhook-signature': header, 'Content-Type': 'application/json'}
        response = requests.post(webhook_url, json=payload, headers=headers, timeout=5)
        print(f"Webhook Response: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Webhook test failed: {e}")
        return False

def show_results():
    """Display evaluation results"""
    print(f"\n{'='*60}")
    print("📊 Evaluation Results Summary")
    print(f"{'='*60}")
    
    try:
        # Show individual results
        results = read_jsonl("results.jsonl")
        if results:
            print(f"Individual Evals: {len(results)} cases")
            passed = sum(1 for r in results if r.get('passed', False))
            print(f"Pass Rate: {passed}/{len(results)} ({passed/len(results)*100:.1f}%)")
        
        # Show batch results
        batch_results = read_jsonl("batch_results.jsonl")
        if batch_results:
            print(f"Batch Evals: {len(batch_results)} cases")
            passed = sum(1 for r in batch_results if r.get('passed', False))
            print(f"Pass Rate: {passed}/{len(batch_results)} ({passed/len(batch_results)*100:.1f}%)")
        
        # Show webhook data
        webhooks = read_jsonl("webhooks.jsonl")
        if webhooks:
            print(f"Webhooks received: {len(webhooks)}")
        
        print("\nGenerated files:")
        import os
        for file in ['results.jsonl', 'junit.xml', 'batch_results.jsonl', 'batch_junit.xml', 'webhooks.jsonl', 'webhook_summary.html']:
            if os.path.exists(file):
                size = os.path.getsize(file)
                print(f"  ✅ {file} ({size} bytes)")
            else:
                print(f"  ❌ {file} (missing)")
                
    except Exception as e:
        print(f"Error reading results: {e}")

def main():
    """Run the complete demo"""
    print("🚀 Evaluation System Demo")
    print("This will demonstrate all features of the evaluation system")
    
    # Step 1: Run individual evaluations
    success = run_command("python main.py evals", "Running Individual Evaluations")
    if not success:
        print("❌ Individual evals failed. Check your OpenAI API key in .env file")
        return
    
    # Step 2: Run batch processing
    run_command("python main.py batch", "Running Batch Processing")
    
    # Step 3: Start webhook server (background)
    print(f"\n{'='*60}")
    print("🔧 Starting Webhook Server (will run in background)")
    print(f"{'='*60}")
    print("Starting server on http://localhost:54321")
    print("Press Ctrl+C to stop the demo")
    
    # Start webhook server in background
    import threading
    import sys
    
    def start_server():
        subprocess.run("python main.py webhook", shell=True)
    
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    
    # Wait for server to start
    time.sleep(3)
    
    # Step 4: Test webhook
    test_webhook()
    
    # Step 5: Show results
    show_results()
    
    print(f"\n{'='*60}")
    print("🎉 Demo Complete!")
    print(f"{'='*60}")
    print("You can now:")
    print("1. View results.jsonl for detailed evaluation data")
    print("2. Check junit.xml for CI integration")
    print("3. Open webhook_summary.html in your browser")
    print("4. Use the webhook endpoint for real-time notifications")
    
    # Keep server running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Demo stopped")

if __name__ == "__main__":
    main() 