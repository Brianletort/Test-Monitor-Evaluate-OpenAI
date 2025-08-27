import os
import json
import hmac
import hashlib
import time
from typing import List, Dict
from dotenv import load_dotenv
from junitparser import TestSuite, TestCase, Failure


def load_env() -> None:
    """Load .env file with OPENAI_API_KEY, WEBHOOK_SECRET, PORT (default 54321)."""
    load_dotenv()
    # Set default PORT if not in .env
    if not os.getenv('PORT'):
        os.environ['PORT'] = '54321'


def read_jsonl(path: str) -> List[Dict]:
    """Read JSONL file and return list of dictionaries."""
    data = []
    try:
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    data.append(json.loads(line))
    except FileNotFoundError:
        pass
    return data


def write_jsonl(data: List[Dict], path: str) -> None:
    """Write list of dictionaries to JSONL file."""
    with open(path, 'w', encoding='utf-8') as f:
        for item in data:
            f.write(json.dumps(item) + '\n')


def write_junit(results: List[Dict], path: str) -> None:
    """Write minimal JUnit XML file with one testcase per case."""
    suite = TestSuite("Evaluation Results")
    
    for result in results:
        case = TestCase(result.get('name', 'Unknown Test'))
        
        # Check if result is below threshold (assuming 'score' field)
        score = result.get('score', 0)
        threshold = result.get('threshold', 0.5)
        
        if score < threshold:
            failure = Failure(f"Score {score} below threshold {threshold}")
            case.result = failure
        
        suite.add_testcase(case)
    
    # Write to file
    with open(path, 'w', encoding='utf-8') as f:
        f.write(str(suite))


def verify_signature(secret: str, body: bytes, signature_header: str) -> bool:
    """Verify webhook HMAC signature. Header format: t=<unix>,v1=<hex>"""
    try:
        # Parse signature header
        parts = signature_header.split(',')
        timestamp = None
        signature = None
        
        for part in parts:
            if part.startswith('t='):
                timestamp = part[2:]
            elif part.startswith('v1='):
                signature = part[3:]
        
        if not timestamp or not signature:
            return False
        
        # Recreate signed payload: {t}.{body}
        payload = f"{timestamp}.{body.decode('utf-8')}"
        
        # Calculate HMAC
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)
        
    except Exception:
        return False 