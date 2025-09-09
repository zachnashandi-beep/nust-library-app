"""
Secure Flask License Verification Server
Production-ready with HTTPS, rate limiting, audit logging, and security best practices
"""

from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from datetime import datetime
import logging
import hashlib
import json
import os
from collections import defaultdict
import time

# Configure secure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('license_audit.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Rate limiting configuration
limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["100 per hour", "10 per minute"]
)

# In-memory license database (in production, use a real database)
licenses = [
    {"name": "Alice Johnson", "license_key": "ALIC-AB12-CD34-EF56", "valid": True, "expires": "2025-12-31"},
    {"name": "Bob Smith", "license_key": "BOBS-XY78-ZT90-UV12", "valid": True, "expires": "2025-12-31"},
    {"name": "Charlie Brown", "license_key": "CHAR-XX11-YY22-ZZ33", "valid": True, "expires": "2025-12-31"},
    {"name": "Diana Prince", "license_key": "DIAN-AA99-BB88-CC77", "valid": True, "expires": "2025-12-31"},
    {"name": "Eve Wilson", "license_key": "EVEW-DD66-EE55-FF44", "valid": True, "expires": "2025-12-31"},
    {"name": "Frank Miller", "license_key": "FRAN-GG33-HH22-II11", "valid": False, "expires": "2024-01-01"},
    {"name": "Grace Lee", "license_key": "GRAC-JJ00-KK99-LL88", "valid": True, "expires": "2024-01-01"},
]

# Brute force protection
failed_attempts = defaultdict(list)
BLOCK_DURATION = 300  # 5 minutes
MAX_FAILED_ATTEMPTS = 5

def hash_license_key(license_key):
    """
    Create a secure hash of the license key for logging
    """
    return hashlib.sha256(license_key.encode()).hexdigest()[:16]

def is_ip_blocked(ip_address):
    """
    Check if an IP address is currently blocked due to brute force attempts
    """
    if ip_address not in failed_attempts:
        return False
    
    # Remove old attempts (older than block duration)
    current_time = time.time()
    failed_attempts[ip_address] = [
        attempt_time for attempt_time in failed_attempts[ip_address]
        if current_time - attempt_time < BLOCK_DURATION
    ]
    
    return len(failed_attempts[ip_address]) >= MAX_FAILED_ATTEMPTS

def record_failed_attempt(ip_address):
    """
    Record a failed attempt for brute force protection
    """
    current_time = time.time()
    failed_attempts[ip_address].append(current_time)

def audit_log(ip_address, license_key, result, user_name=None, reason=None):
    """
    Log all license verification attempts for security auditing
    """
    hashed_key = hash_license_key(license_key)
    
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "ip_address": ip_address,
        "license_key_hash": hashed_key,
        "result": result,
        "user_name": user_name,
        "reason": reason
    }
    
    logger.info(f"AUDIT: {json.dumps(log_entry)}")

def is_license_expired(expires_date_str):
    """
    Check if a license has expired
    """
    try:
        expires_date = datetime.strptime(expires_date_str, '%Y-%m-%d').date()
        return expires_date < datetime.now().date()
    except ValueError:
        return True  # If date format is invalid, consider it expired

@app.before_request
def force_https():
    """
    Force HTTPS in production (security best practice)
    """
    if not request.is_secure and request.headers.get('X-Forwarded-Proto') != 'https':
        if request.url.startswith('http://'):
            return redirect(request.url.replace('http://', 'https://', 1), code=301)

@app.route('/verify', methods=['POST'])
@limiter.limit("10 per minute")  # Additional rate limiting for this endpoint
def verify_license():
    """
    Verify a license key against the license database
    
    Security features:
    - Rate limiting
    - Brute force protection
    - Audit logging
    - No sensitive data exposure
    - HTTPS enforcement
    """
    client_ip = get_remote_address()
    
    try:
        # Check if IP is blocked due to brute force attempts
        if is_ip_blocked(client_ip):
            audit_log(client_ip, "BLOCKED_IP", "blocked", reason="brute_force")
            return jsonify({
                "valid": False,
                "reason": "rate_limited"
            }), 429
        
        # Get the request data
        data = request.get_json()
        
        if not data or 'license_key' not in data:
            audit_log(client_ip, "INVALID_REQUEST", "invalid", reason="missing_license_key")
            return jsonify({
                "valid": False,
                "reason": "invalid_request"
            }), 400
        
        license_key = data['license_key'].strip()
        
        # Validate license key format
        if not license_key or len(license_key.replace('-', '')) != 16:
            audit_log(client_ip, license_key, "invalid", reason="invalid_format")
            record_failed_attempt(client_ip)
            return jsonify({
                "valid": False,
                "reason": "invalid_format"
            })
        
        # Find the license in our database
        license_info = None
        for license_data in licenses:
            if license_data['license_key'] == license_key:
                license_info = license_data
                break
        
        # Check if license exists
        if not license_info:
            audit_log(client_ip, license_key, "invalid", reason="not_found")
            record_failed_attempt(client_ip)
            return jsonify({
                "valid": False,
                "reason": "invalid"
            })
        
        # Check if license is valid (not revoked)
        if not license_info['valid']:
            audit_log(client_ip, license_key, "revoked", reason="license_revoked")
            record_failed_attempt(client_ip)
            return jsonify({
                "valid": False,
                "reason": "revoked"
            })
        
        # Check if license has expired
        if is_license_expired(license_info['expires']):
            audit_log(client_ip, license_key, "expired", reason="license_expired")
            record_failed_attempt(client_ip)
            return jsonify({
                "valid": False,
                "reason": "expired"
            })
        
        # License is valid - clear any failed attempts for this IP
        if client_ip in failed_attempts:
            del failed_attempts[client_ip]
        
        # Log successful verification
        audit_log(client_ip, license_key, "valid", user_name=license_info['name'])
        
        return jsonify({
            "valid": True,
            "user": license_info['name'],
            "expires": license_info['expires']
        })
        
    except Exception as e:
        logger.error(f"Error during license verification from {client_ip}: {str(e)}")
        audit_log(client_ip, "ERROR", "error", reason=f"server_error: {str(e)}")
        return jsonify({
            "valid": False,
            "reason": "server_error"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring
    """
    return jsonify({
        "status": "healthy",
        "service": "secure_license_verification",
        "timestamp": datetime.now().isoformat(),
        "version": "2.0.0"
    })

@app.route('/stats', methods=['GET'])
@limiter.limit("5 per minute")
def get_stats():
    """
    Get basic statistics (admin endpoint)
    """
    return jsonify({
        "total_licenses": len(licenses),
        "valid_licenses": len([l for l in licenses if l['valid']]),
        "blocked_ips": len([ip for ip in failed_attempts if is_ip_blocked(ip)]),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/', methods=['GET'])
def home():
    """
    Home endpoint with basic information
    """
    return jsonify({
        "service": "Secure License Verification API",
        "version": "2.0.0",
        "security_features": [
            "HTTPS enforcement",
            "Rate limiting",
            "Brute force protection",
            "Audit logging",
            "Secure error handling"
        ],
        "endpoints": {
            "POST /verify": "Verify a license key",
            "GET /health": "Health check",
            "GET /stats": "Basic statistics",
            "GET /": "This information"
        }
    })

if __name__ == '__main__':
    # For development
    print("Starting Secure License Verification Server...")
    print("Security Features:")
    print("  ✅ HTTPS enforcement")
    print("  ✅ Rate limiting (100/hour, 10/minute)")
    print("  ✅ Brute force protection")
    print("  ✅ Audit logging")
    print("  ✅ Secure error handling")
    print("\nAvailable endpoints:")
    print("  POST /verify - Verify license key")
    print("  GET /health - Health check")
    print("  GET /stats - Basic statistics")
    print("  GET / - Service information")
    print(f"\nLicense database loaded with {len(licenses)} licenses")
    print("\n⚠️  WARNING: This is a development server!")
    print("   For production, use a proper WSGI server like Gunicorn")
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
