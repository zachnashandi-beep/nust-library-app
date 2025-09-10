"""
Configuration file for Dynamic DNS setup
This allows your group mates to access your app using a permanent domain name
"""

# Heroku Configuration
HEROKU_MONITORING_SERVER = "https://license-monitoring-dashboard-3071fa4f122b.herokuapp.com"
HEROKU_LICENSE_SERVER = "https://license-monitoring-dashboard-3071fa4f122b.herokuapp.com"

# Dynamic DNS Configuration (fallback)
DYNAMIC_DNS_DOMAIN = "license.ddns.net"  # Your actual No-IP domain
DYNAMIC_DNS_MONITORING_SERVER = f"http://{DYNAMIC_DNS_DOMAIN}:5001"
DYNAMIC_DNS_LICENSE_SERVER = f"http://{DYNAMIC_DNS_DOMAIN}:5000"

# Fallback to public IP if Dynamic DNS fails
FALLBACK_PUBLIC_IP = "197.233.121.9"  # Your current public IP
FALLBACK_MONITORING_SERVER = f"http://{FALLBACK_PUBLIC_IP}:5001"
FALLBACK_LICENSE_SERVER = f"http://{FALLBACK_PUBLIC_IP}:5000"

# Current mode: 'local', 'local_network', 'remote', 'dynamic_dns', or 'heroku'
MODE = "heroku"

def get_monitoring_server():
    """Get the monitoring server URL based on current mode"""
    if MODE == "heroku":
        return HEROKU_MONITORING_SERVER
    elif MODE == "dynamic_dns":
        return DYNAMIC_DNS_MONITORING_SERVER
    elif MODE == "remote":
        return FALLBACK_MONITORING_SERVER
    elif MODE == "local_network":
        from config import LOCAL_NETWORK_MONITORING_SERVER
        return LOCAL_NETWORK_MONITORING_SERVER
    else:
        from config import LOCAL_MONITORING_SERVER
        return LOCAL_MONITORING_SERVER

def get_license_server():
    """Get the license server URL based on current mode"""
    if MODE == "heroku":
        return HEROKU_LICENSE_SERVER
    elif MODE == "dynamic_dns":
        return DYNAMIC_DNS_LICENSE_SERVER
    elif MODE == "remote":
        return FALLBACK_LICENSE_SERVER
    elif MODE == "local_network":
        from config import LOCAL_NETWORK_LICENSE_SERVER
        return LOCAL_NETWORK_LICENSE_SERVER
    else:
        from config import LOCAL_LICENSE_SERVER
        return LOCAL_LICENSE_SERVER

def test_dynamic_dns():
    """Test if Dynamic DNS is working"""
    import socket
    try:
        ip = socket.gethostbyname(DYNAMIC_DNS_DOMAIN)
        print(f"✅ Dynamic DNS working: {DYNAMIC_DNS_DOMAIN} → {ip}")
        return True
    except:
        print(f"❌ Dynamic DNS failed: {DYNAMIC_DNS_DOMAIN}")
        return False
