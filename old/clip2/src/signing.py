"""HMAC-SHA256 signature verification for webhooks."""

import hashlib
import hmac
from typing import Optional


def verify_signature(secret: str, body: bytes, signature_header: str) -> bool:
    """Verify HMAC-SHA256 signature for webhook payload.
    
    Verifies the signature using the format: t=<unix_timestamp>,v1=<hex_signature>
    Recreates the signed payload as {timestamp}.{body}
    
    Args:
        secret: The webhook secret key
        body: The request body as bytes
        signature_header: The signature header in format "t=<timestamp>,v1=<signature>"
        
    Returns:
        True if signature is valid, False otherwise
        
    Example:
        >>> secret = "whsec_test_secret"
        >>> body = b'{"test": "data"}'
        >>> header = "t=1234567890,v1=abc123..."
        >>> verify_signature(secret, body, header)
        True
    """
    try:
        # Parse the signature header
        parts = signature_header.split(',')
        if len(parts) != 2:
            return False
        
        # Extract timestamp and signature
        timestamp_part = parts[0].strip()
        signature_part = parts[1].strip()
        
        if not timestamp_part.startswith('t=') or not signature_part.startswith('v1='):
            return False
        
        timestamp = timestamp_part[2:]  # Remove 't='
        expected_signature = signature_part[3:]  # Remove 'v1='
        
        # Validate timestamp format (should be numeric)
        if not timestamp.isdigit():
            return False
        
        # Recreate the signed payload: {timestamp}.{body}
        signed_payload = f"{timestamp}.{body.decode('utf-8')}"
        
        # Calculate the expected signature
        calculated_signature = hmac.new(
            secret.encode('utf-8'),
            signed_payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        # Compare signatures using constant-time comparison
        return hmac.compare_digest(calculated_signature, expected_signature)
        
    except (ValueError, UnicodeDecodeError, AttributeError):
        # Return False for any parsing errors
        return False


def create_signature(secret: str, body: bytes, timestamp: Optional[int] = None) -> str:
    """Create HMAC-SHA256 signature for webhook payload (for testing).
    
    Args:
        secret: The webhook secret key
        body: The request body as bytes
        timestamp: Unix timestamp (uses current time if None)
        
    Returns:
        Signature header string in format "t=<timestamp>,v1=<signature>"
    """
    import time
    
    if timestamp is None:
        timestamp = int(time.time())
    
    # Create signed payload
    signed_payload = f"{timestamp}.{body.decode('utf-8')}"
    
    # Calculate signature
    signature = hmac.new(
        secret.encode('utf-8'),
        signed_payload.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return f"t={timestamp},v1={signature}"


def is_signature_expired(signature_header: str, tolerance_seconds: int = 300) -> bool:
    """Check if the signature timestamp is too old.
    
    Args:
        signature_header: The signature header string
        tolerance_seconds: Maximum age in seconds (default 5 minutes)
        
    Returns:
        True if signature is expired, False otherwise
    """
    import time
    
    try:
        # Extract timestamp from header
        parts = signature_header.split(',')
        if len(parts) != 2:
            return True  # Consider invalid headers as expired
        
        timestamp_part = parts[0].strip()
        if not timestamp_part.startswith('t='):
            return True
        
        timestamp = int(timestamp_part[2:])
        current_time = int(time.time())
        
        return abs(current_time - timestamp) > tolerance_seconds
        
    except (ValueError, IndexError):
        return True  # Consider parsing errors as expired 