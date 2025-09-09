"""
Start monitoring system with ngrok for remote access
This allows your group mates to test from anywhere!
"""

import subprocess
import time
import threading
import webbrowser
import os
import requests
import json

def start_monitoring_dashboard():
    """Start the monitoring dashboard"""
    print("Starting monitoring dashboard...")
    subprocess.run(["python", "admin_dashboard.py"])

def start_license_server():
    """Start the license verification server"""
    print("Starting license server...")
    subprocess.run(["python", "monitored_app.py"])

def get_ngrok_url(port):
    """Get the public ngrok URL for a given port"""
    try:
        response = requests.get("http://localhost:4040/api/tunnels")
        tunnels = response.json()["tunnels"]
        
        for tunnel in tunnels:
            if tunnel["config"]["addr"] == f"localhost:{port}":
                return tunnel["public_url"]
        return None
    except:
        return None

def start_ngrok_tunnel(port, service_name):
    """Start ngrok tunnel for a specific port"""
    print(f"Starting ngrok tunnel for {service_name} on port {port}...")
    subprocess.run([
        "ngrok", "http", str(port), 
        "--log=stdout", 
        f"--subdomain={service_name}-license-monitor"
    ])

def main():
    print("🌐 Starting License Verification System with Remote Access")
    print("=" * 60)
    print("This will create public URLs that your group mates can access from anywhere!")
    print()
    
    # Check if ngrok is installed
    try:
        subprocess.run(["ngrok", "version"], check=True, capture_output=True)
        print("✅ ngrok is installed")
    except:
        print("❌ ngrok is not installed!")
        print("Please install ngrok first:")
        print("1. Go to https://ngrok.com/download")
        print("2. Download and extract ngrok")
        print("3. Add ngrok to your PATH or put it in this folder")
        print("4. Sign up for a free account and get your authtoken")
        print("5. Run: ngrok authtoken YOUR_TOKEN")
        return
    
    # Start monitoring dashboard in a separate thread
    dashboard_thread = threading.Thread(target=start_monitoring_dashboard)
    dashboard_thread.daemon = True
    dashboard_thread.start()
    
    # Start license server in a separate thread
    license_thread = threading.Thread(target=start_license_server)
    license_thread.daemon = True
    license_thread.start()
    
    # Wait for services to start
    print("Waiting for services to start...")
    time.sleep(3)
    
    # Start ngrok tunnels
    print("Starting ngrok tunnels...")
    
    # Start ngrok for monitoring dashboard (port 5001)
    ngrok_dashboard_thread = threading.Thread(
        target=start_ngrok_tunnel, 
        args=(5001, "monitoring")
    )
    ngrok_dashboard_thread.daemon = True
    ngrok_dashboard_thread.start()
    
    # Start ngrok for license server (port 5000)
    ngrok_license_thread = threading.Thread(
        target=start_ngrok_tunnel, 
        args=(5000, "license")
    )
    ngrok_license_thread.daemon = True
    ngrok_license_thread.start()
    
    # Wait for ngrok to start
    time.sleep(5)
    
    # Get public URLs
    monitoring_url = get_ngrok_url(5001)
    license_url = get_ngrok_url(5000)
    
    if monitoring_url and license_url:
        print("\n🎉 SUCCESS! Your services are now accessible remotely:")
        print(f"📊 Monitoring Dashboard: {monitoring_url}")
        print(f"🔑 License Server: {license_url}")
        print()
        print("Share these URLs with your group mates!")
        print("They can access the monitoring dashboard from anywhere.")
        print()
        print("Test license keys:")
        print("- ALIC-AB12-CD34-EF56 (Alice Johnson)")
        print("- BOBS-XY78-ZT90-UV12 (Bob Smith)")
        print("- CHAR-XX11-YY22-ZZ33 (Charlie Brown)")
        print("- DIAN-AA99-BB88-CC77 (Diana Prince)")
        print("- EVEW-DD66-EE55-FF44 (Eve Wilson)")
        print()
        print("Press Ctrl+C to stop all services")
        
        # Open dashboard in browser
        webbrowser.open(monitoring_url)
        
        # Keep running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Stopping all services...")
    else:
        print("❌ Failed to get ngrok URLs. Please check if ngrok is running properly.")

if __name__ == "__main__":
    main()

