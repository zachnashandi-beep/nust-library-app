"""
License Verification Server with Remote Monitoring
Logs all login attempts to a central monitoring system
"""

from flask import Flask, request, jsonify
from datetime import datetime
import logging
import requests
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# License database - Friends and Test Users
licenses = [
    # Your Friends
    {"name": "Alan", "license_key": "ALAN-AB12-CD34-EF56", "valid": True, "expires": "2025-09-30"},
    {"name": "Thomas", "license_key": "THOM-XY78-ZT90-UV12", "valid": True, "expires": "2025-09-30"},
    {"name": "Heita", "license_key": "HEIT-XX11-YY22-ZZ33", "valid": True, "expires": "2025-09-30"},
    {"name": "Jerome", "license_key": "JERO-AA99-BB88-CC77", "valid": True, "expires": "2025-09-30"},
    {"name": "Tjatjitua Tjiyahura", "license_key": "TJAT-DD66-EE55-FF44", "valid": True, "expires": "2025-09-30"},
    
    # Test Users
    {"name": "Test User 1", "license_key": "TEST-GG33-HH22-II11", "valid": True, "expires": "2025-09-30"},
    {"name": "Test User 2", "license_key": "TEST-JJ00-KK99-LL88", "valid": True, "expires": "2025-09-30"},
    
    # Old test licenses (expired for testing)
    {"name": "Expired Test", "license_key": "EXPI-1234-TEST-567", "valid": False, "expires": "2024-01-01"},
]

# Import configuration
from config import get_monitoring_server

# Monitoring system configuration
MONITORING_SERVER = get_monitoring_server()

def log_to_monitoring_system(ip_address, license_key, user_name, result, reason=None):
    """Send login attempt to monitoring system"""
    try:
        # Get user agent for device information
        user_agent = request.headers.get('User-Agent', 'Unknown')
        
        # Try to get location from IP (optional - requires external service)
        country = None
        city = None
        try:
            # You can add IP geolocation service here if needed
            # For now, we'll leave it as None
            pass
        except:
            pass
        
        data = {
            'ip_address': ip_address,
            'license_key': license_key,
            'user_name': user_name,
            'result': result,
            'reason': reason,
            'country': country,
            'city': city
        }
        
        response = requests.post(
            f"{MONITORING_SERVER}/api/log_remote_login",
            json=data,
            timeout=5
        )
        
        if response.status_code == 200:
            logger.info(f"Logged to monitoring system: {user_name} - {result}")
        else:
            logger.warning(f"Failed to log to monitoring system: {response.status_code}")
            
    except Exception as e:
        logger.error(f"Error logging to monitoring system: {e}")

def is_license_expired(expires_date_str):
    """Check if a license has expired"""
    try:
        expires_date = datetime.strptime(expires_date_str, '%Y-%m-%d').date()
        return expires_date < datetime.now().date()
    except ValueError:
        return True

@app.route('/verify', methods=['POST'])
def verify_license():
    """Verify a license key"""
    client_ip = request.remote_addr
    
    try:
        data = request.get_json()
        
        if not data or 'license_key' not in data:
            log_to_monitoring_system(client_ip, "INVALID_REQUEST", None, "invalid", "missing_license_key")
            return jsonify({
                "valid": False,
                "reason": "invalid_request"
            }), 400
        
        license_key = data['license_key'].strip()
        
        # Find the license in our database
        license_info = None
        for license_data in licenses:
            if license_data['license_key'] == license_key:
                license_info = license_data
                break
        
        # Check if license exists
        if not license_info:
            log_to_monitoring_system(client_ip, license_key, None, "invalid", "not_found")
            return jsonify({
                "valid": False,
                "reason": "invalid"
            })
        
        # Check if license is valid (not revoked)
        if not license_info['valid']:
            log_to_monitoring_system(client_ip, license_key, license_info['name'], "revoked", "license_revoked")
            return jsonify({
                "valid": False,
                "reason": "revoked"
            })
        
        # Check if license has expired
        if is_license_expired(license_info['expires']):
            log_to_monitoring_system(client_ip, license_key, license_info['name'], "expired", "license_expired")
            return jsonify({
                "valid": False,
                "reason": "expired"
            })
        
        # License is valid - log successful login
        log_to_monitoring_system(client_ip, license_key, license_info['name'], "valid", "successful_login")
        
        return jsonify({
            "valid": True,
            "user": license_info['name'],
            "expires": license_info['expires']
        })
        
    except Exception as e:
        logger.error(f"Error during license verification: {str(e)}")
        log_to_monitoring_system(client_ip, "ERROR", None, "error", f"server_error: {str(e)}")
        return jsonify({
            "valid": False,
            "reason": "server_error"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "license_verification_with_monitoring",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("Starting License Verification Server with Remote Monitoring...")
    print("Monitoring server:", MONITORING_SERVER)
    print("Available endpoints:")
    print("  POST /verify - Verify license key")
    print("  GET /health - Health check")
    print(f"License database loaded with {len(licenses)} licenses")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
