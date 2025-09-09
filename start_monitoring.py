"""
Start both the license server and monitoring dashboard
"""

import subprocess
import time
import threading
import webbrowser
import os

def start_monitoring_dashboard():
    """Start the monitoring dashboard"""
    print("Starting monitoring dashboard...")
    subprocess.run(["python", "admin_dashboard.py"])

def start_license_server():
    """Start the license verification server"""
    print("Starting license server...")
    subprocess.run(["python", "monitored_app.py"])

def main():
    print("🚀 Starting License Verification System with Remote Monitoring")
    print("=" * 60)
    
    # Start monitoring dashboard in a separate thread
    dashboard_thread = threading.Thread(target=start_monitoring_dashboard)
    dashboard_thread.daemon = True
    dashboard_thread.start()
    
    # Wait a moment for dashboard to start
    time.sleep(2)
    
    # Open dashboard in browser
    print("Opening monitoring dashboard in browser...")
    webbrowser.open("http://localhost:5001")
    
    # Start license server (this will block)
    print("Starting license server...")
    start_license_server()

if __name__ == "__main__":
    main()
