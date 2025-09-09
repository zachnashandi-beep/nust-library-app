"""
DHCP IP Address Fixer
Automatically updates your local IP address in config.py
Run this before starting your monitoring system
"""

import subprocess
import re
import os

def get_current_local_ip():
    """Get current local IP address from ipconfig"""
    try:
        result = subprocess.run(['ipconfig'], capture_output=True, text=True, shell=True)
        output = result.stdout
        
        # Look for Wi-Fi adapter IP address
        wifi_match = re.search(r'Wireless LAN adapter Wi-Fi:.*?IPv4 Address[.\s]*:\s*(\d+\.\d+\.\d+\.\d+)', output, re.DOTALL)
        if wifi_match:
            return wifi_match.group(1)
        
        # Fallback: look for any 192.168.x.x address
        ip_match = re.search(r'192\.168\.\d+\.\d+', output)
        if ip_match:
            return ip_match.group(0)
            
        return None
    except Exception as e:
        print(f"Error getting IP: {e}")
        return None

def update_config_file(new_ip):
    """Update the local IP in config.py"""
    try:
        with open('config.py', 'r') as f:
            content = f.read()
        
        # Update the local IP address
        pattern = r'YOUR_LOCAL_IP = "192\.168\.\d+\.\d+"'
        replacement = f'YOUR_LOCAL_IP = "{new_ip}"'
        
        updated_content = re.sub(pattern, replacement, content)
        
        with open('config.py', 'w') as f:
            f.write(updated_content)
        
        print(f"✅ Updated config.py with new IP: {new_ip}")
        return True
    except Exception as e:
        print(f"❌ Error updating config.py: {e}")
        return False

def main():
    print("🔧 DHCP IP Address Fixer")
    print("=" * 30)
    
    # Get current IP
    current_ip = get_current_local_ip()
    
    if not current_ip:
        print("❌ Could not determine your local IP address")
        print("Please check your network connection and run ipconfig manually")
        return
    
    print(f"📍 Current local IP: {current_ip}")
    
    # Update config file
    if update_config_file(current_ip):
        print(f"✅ Configuration updated successfully!")
        print(f"📍 Your services will now use: {current_ip}")
        print()
        print("🚀 You can now run: python start_monitoring.py")
        print(f"🌐 Monitoring Dashboard: http://{current_ip}:5001")
        print(f"🔑 License Server: http://{current_ip}:5000")
    else:
        print("❌ Failed to update configuration")

if __name__ == "__main__":
    main()

