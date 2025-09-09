"""
Flask License Verification Server
Secure backend API for PyQt5 desktop application license verification
"""

from flask import Flask, request, jsonify
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# In-memory license database (in production, this would be a real database)
licenses = [
    {"name": "Alice Johnson", "license_key": "ALIC-AB12-CD34-EF56", "valid": True, "expires": "2025-12-31"},
    {"name": "Bob Smith", "license_key": "BOBS-XY78-ZT90-UV12", "valid": True, "expires": "2025-12-31"},
    {"name": "Charlie Brown", "license_key": "CHAR-XX11-YY22-ZZ33", "valid": True, "expires": "2025-12-31"},
    {"name": "Diana Prince", "license_key": "DIAN-AA99-BB88-CC77", "valid": True, "expires": "2025-12-31"},
    {"name": "Eve Wilson", "license_key": "EVEW-DD66-EE55-FF44", "valid": True, "expires": "2025-12-31"},
    {"name": "Frank Miller", "license_key": "FRAN-GG33-HH22-II11", "valid": False, "expires": "2024-01-01"},
    {"name": "Grace Lee", "license_key": "GRAC-JJ00-KK99-LL88", "valid": True, "expires": "2024-01-01"},
]

def is_license_expired(expires_date_str):
    """
    Check if a license has expired
    """
    try:
        expires_date = datetime.strptime(expires_date_str, '%Y-%m-%d').date()
        return expires_date < datetime.now().date()
    except ValueError:
        return True  # If date format is invalid, consider it expired

@app.route('/verify', methods=['POST'])
def verify_license():
    """
    Verify a license key against the license database
    
    Request body:
    {
        "license_key": "USER1-AB12-CD34-EF56"
    }
    
    Response:
    {
        "valid": true,
        "user": "Alice Johnson",
        "expires": "2025-12-31"
    }
    or
    {
        "valid": false,
        "reason": "invalid" | "expired" | "revoked"
    }
    """
    try:
        # Get the request data
        data = request.get_json()
        
        if not data or 'license_key' not in data:
            logger.warning("Invalid request: Missing license_key")
            return jsonify({
                "valid": False,
                "reason": "invalid_request"
            }), 400
        
        license_key = data['license_key'].strip()
        logger.info(f"License verification request for key: {license_key}")
        
        # Find the license in our database
        license_info = None
        for license_data in licenses:
            if license_data['license_key'] == license_key:
                license_info = license_data
                break
        
        # Check if license exists
        if not license_info:
            logger.warning(f"License key not found: {license_key}")
            return jsonify({
                "valid": False,
                "reason": "invalid"
            })
        
        # Check if license is valid (not revoked)
        if not license_info['valid']:
            logger.warning(f"License key revoked: {license_key}")
            return jsonify({
                "valid": False,
                "reason": "revoked"
            })
        
        # Check if license has expired
        if is_license_expired(license_info['expires']):
            logger.warning(f"License key expired: {license_key} (expires: {license_info['expires']})")
            return jsonify({
                "valid": False,
                "reason": "expired"
            })
        
        # License is valid
        logger.info(f"License key valid for user: {license_info['name']}")
        return jsonify({
            "valid": True,
            "user": license_info['name'],
            "expires": license_info['expires']
        })
        
    except Exception as e:
        logger.error(f"Error during license verification: {str(e)}")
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
        "service": "license_verification",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/', methods=['GET'])
def home():
    """
    Home endpoint with basic information
    """
    return jsonify({
        "service": "License Verification API",
        "version": "1.0.0",
        "endpoints": {
            "POST /verify": "Verify a license key",
            "GET /health": "Health check",
            "GET /": "This information"
        }
    })

if __name__ == '__main__':
    # For development
    print("Starting License Verification Server...")
    print("Available endpoints:")
    print("  POST /verify - Verify license key")
    print("  GET /health - Health check")
    print("  GET / - Service information")
    print("\nLicense database loaded with", len(licenses), "licenses")
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
