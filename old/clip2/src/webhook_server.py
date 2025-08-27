#!/usr/bin/env python3
"""FastAPI webhook server for OpenAI evaluation events."""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, Request, HTTPException, Header, Response
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

from src.config import get_webhook_secret, get_port
from src.signing import verify_signature, is_signature_expired
from src.io_utils import append_jsonl, print_success, print_error, safe_makedirs
from src.paths import LOGS_DIR, REPORTS_DIR


app = FastAPI(
    title="OpenAI Evaluation Webhook Server",
    description="Handles webhook events from OpenAI evaluation and batch APIs",
    version="1.0.0",
)


def create_html_report(event: Dict[str, Any]) -> str:
    """Create HTML report for webhook event."""
    event_id = event.get("id", "unknown")
    event_type = event.get("type", "unknown")
    created_at = event.get("created_at", "unknown")
    status = event.get("status", "unknown")
    
    # Extract metrics if available
    metrics_html = ""
    if "metrics" in event:
        metrics = event["metrics"]
        metrics_html = f"""
        <h3>Metrics</h3>
        <table border="1" style="border-collapse: collapse; width: 100%;">
            <tr><th>Metric</th><th>Value</th></tr>
            {''.join(f'<tr><td>{k}</td><td>{v}</td></tr>' for k, v in metrics.items())}
        </table>
        """
    
    # Extract artifact URLs if available
    artifacts_html = ""
    if "output_file_id" in event:
        artifacts_html = f"""
        <h3>Artifacts</h3>
        <p><strong>Output File ID:</strong> {event['output_file_id']}</p>
        <p><a href="https://platform.openai.com/files/{event['output_file_id']}" target="_blank">Download Results</a></p>
        """
    
    # Extract additional details based on event type
    details_html = ""
    if event_type == "eval.run.succeeded":
        details_html = f"""
        <h3>Evaluation Details</h3>
        <p><strong>Model:</strong> {event.get('model', 'unknown')}</p>
        <p><strong>Total Tests:</strong> {event.get('total_tests', 'unknown')}</p>
        <p><strong>Passed Tests:</strong> {event.get('passed_tests', 'unknown')}</p>
        """
    elif event_type == "batch.completed":
        details_html = f"""
        <h3>Batch Details</h3>
        <p><strong>Request Count:</strong> {event.get('request_counts', {}).get('total', 'unknown')}</p>
        <p><strong>Completed:</strong> {event.get('request_counts', {}).get('completed', 'unknown')}</p>
        <p><strong>Failed:</strong> {event.get('request_counts', {}).get('failed', 'unknown')}</p>
        """
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Webhook Event: {event_id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            h1 {{ color: #333; border-bottom: 2px solid #007bff; padding-bottom: 10px; }}
            h2 {{ color: #555; margin-top: 30px; }}
            h3 {{ color: #666; }}
            .status-success {{ color: #28a745; font-weight: bold; }}
            .status-failed {{ color: #dc3545; font-weight: bold; }}
            .status-pending {{ color: #ffc107; font-weight: bold; }}
            table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
            th, td {{ padding: 8px; text-align: left; border: 1px solid #ddd; }}
            th {{ background-color: #f8f9fa; font-weight: bold; }}
            .timestamp {{ color: #666; font-size: 0.9em; }}
            a {{ color: #007bff; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .event-type {{ background-color: #e9ecef; padding: 4px 8px; border-radius: 4px; font-family: monospace; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Webhook Event Report</h1>
            
            <h2>Event Summary</h2>
            <table>
                <tr><td><strong>Event ID:</strong></td><td>{event_id}</td></tr>
                <tr><td><strong>Type:</strong></td><td><span class="event-type">{event_type}</span></td></tr>
                <tr><td><strong>Status:</strong></td><td class="status-{status.lower()}">{status}</td></tr>
                <tr><td><strong>Created At:</strong></td><td class="timestamp">{created_at}</td></tr>
            </table>
            
            {details_html}
            {metrics_html}
            {artifacts_html}
            
            <h2>Raw Event Data</h2>
            <pre style="background-color: #f8f9fa; padding: 15px; border-radius: 4px; overflow-x: auto;">{json.dumps(event, indent=2)}</pre>
            
            <p class="timestamp">Report generated at: {datetime.now().isoformat()}</p>
        </div>
    </body>
    </html>
    """
    
    return html


@app.get("/")
async def root():
    """Root endpoint with server information."""
    return {
        "service": "OpenAI Evaluation Webhook Server",
        "version": "1.0.0",
        "endpoints": {
            "webhook": "/hooks/openai",
            "health": "/health",
            "last_webhook": "/last-webhook"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/last-webhook")
async def last_webhook():
    """Display the last webhook event as HTML."""
    webhook_file = LOGS_DIR / "webhooks.jsonl"
    
    if not webhook_file.exists():
        return HTMLResponse(
            "<h1>No webhook events received yet</h1>",
            status_code=404
        )
    
    try:
        # Read the last webhook event
        with open(webhook_file, 'r') as f:
            lines = f.readlines()
            if not lines:
                return HTMLResponse(
                    "<h1>No webhook events found</h1>",
                    status_code=404
                )
            
            # Get the last line (most recent event)
            last_line = lines[-1].strip()
            if last_line:
                event = json.loads(last_line)
                html_content = create_html_report(event)
                return HTMLResponse(html_content)
            else:
                return HTMLResponse(
                    "<h1>No valid webhook events found</h1>",
                    status_code=404
                )
                
    except Exception as e:
        return HTMLResponse(
            f"<h1>Error reading webhook events: {str(e)}</h1>",
            status_code=500
        )


@app.post("/hooks/openai")
async def openai_webhook(
    request: Request,
    openai_signature: Optional[str] = Header(None, alias="OpenAI-Signature")
):
    """Handle OpenAI webhook events."""
    try:
        # Read raw body bytes
        body = await request.body()
        
        # Verify signature if provided
        if openai_signature:
            secret = get_webhook_secret()
            
            # Check if signature is expired
            if is_signature_expired(openai_signature):
                raise HTTPException(
                    status_code=400,
                    detail="Webhook signature expired"
                )
            
            # Verify signature
            if not verify_signature(secret, body, openai_signature):
                raise HTTPException(
                    status_code=400,
                    detail="Invalid webhook signature"
                )
        else:
            print_error("No OpenAI-Signature header provided")
            # In production, you might want to require signatures
            # raise HTTPException(status_code=400, detail="Missing signature")
        
        # Parse JSON event
        try:
            event = json.loads(body.decode('utf-8'))
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid JSON payload: {str(e)}"
            )
        
        # Validate required fields
        if not isinstance(event, dict):
            raise HTTPException(
                status_code=400,
                detail="Event must be a JSON object"
            )
        
        event_type = event.get("type")
        if not event_type:
            raise HTTPException(
                status_code=400,
                detail="Missing event type"
            )
        
        # Add timestamp if not present
        if "received_at" not in event:
            event["received_at"] = datetime.now().isoformat()
        
        # Log the event
        try:
            webhook_file = LOGS_DIR / "webhooks.jsonl"
            append_jsonl(event, webhook_file)
            print_success(f"Logged webhook event: {event_type}")
        except Exception as e:
            print_error(f"Failed to log webhook event: {e}")
            # Don't fail the request if logging fails
        
        # Generate HTML report
        try:
            html_content = create_html_report(event)
            report_file = REPORTS_DIR / "last_webhook.html"
            
            # Ensure reports directory exists
            safe_makedirs(REPORTS_DIR)
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print_success(f"Generated HTML report: {report_file}")
        except Exception as e:
            print_error(f"Failed to generate HTML report: {e}")
            # Don't fail the request if report generation fails
        
        # Process event based on type
        await process_webhook_event(event)
        
        # Return success response quickly
        return JSONResponse(
            content={"ok": True, "event_type": event_type},
            status_code=200
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        print_error(f"Unexpected error in webhook handler: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )


async def process_webhook_event(event: Dict[str, Any]) -> None:
    """Process webhook event based on type."""
    event_type = event.get("type")
    
    if event_type == "eval.run.succeeded":
        await handle_eval_succeeded(event)
    elif event_type == "batch.completed":
        await handle_batch_completed(event)
    else:
        print_success(f"Received webhook event: {event_type} (no specific handler)")


async def handle_eval_succeeded(event: Dict[str, Any]) -> None:
    """Handle eval.run.succeeded events."""
    eval_id = event.get("id", "unknown")
    print_success(f"Evaluation {eval_id} completed successfully")
    
    # Extract metrics if available
    metrics = event.get("metrics", {})
    if metrics:
        print_success(f"Evaluation metrics: {metrics}")
    
    # TODO: Trigger additional processing if needed
    # For example, download results, generate reports, send notifications


async def handle_batch_completed(event: Dict[str, Any]) -> None:
    """Handle batch.completed events."""
    batch_id = event.get("id", "unknown")
    print_success(f"Batch {batch_id} completed successfully")
    
    # Extract request counts
    request_counts = event.get("request_counts", {})
    if request_counts:
        total = request_counts.get("total", 0)
        completed = request_counts.get("completed", 0)
        failed = request_counts.get("failed", 0)
        print_success(f"Batch results: {completed}/{total} completed, {failed} failed")
    
    # Check for output file
    output_file_id = event.get("output_file_id")
    if output_file_id:
        print_success(f"Results available at file ID: {output_file_id}")
        # TODO: Automatically download and process results
    
    # TODO: Trigger additional processing if needed
    # For example, download results, merge with references, generate reports


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    print_error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


def main():
    """Start the webhook server."""
    port = get_port()
    
    print_success(f"Starting webhook server on port {port}")
    print_success("Available endpoints:")
    print_success("  - POST /hooks/openai (webhook endpoint)")
    print_success("  - GET  /health (health check)")
    print_success("  - GET  /last-webhook (last event report)")
    print_success("  - GET  / (server info)")
    
    uvicorn.run(
        "src.webhook_server:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main() 