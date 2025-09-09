"""
Test script for license verification system
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from license import LicenseManager, show_license_dialog

def test_license_verification():
    """Test the license verification system"""
    app = QApplication(sys.argv)
    
    print("Testing License Verification System")
    print("=" * 40)
    
    # Test 1: Show license dialog
    print("\n1. Testing License Dialog...")
    license_key = show_license_dialog()
    
    if license_key:
        print(f"License key entered: {license_key}")
        
        # Test 2: Create license manager and verify
        print("\n2. Testing License Verification...")
        license_manager = LicenseManager()
        
        def on_verification_complete(success):
            if success:
                print("✅ License verification successful!")
            else:
                print("❌ License verification failed!")
            app.quit()
        
        license_manager.verify_license(license_key, on_verification_complete)
        
        # Keep the app running to show results
        sys.exit(app.exec_())
    else:
        print("No license key entered. Exiting...")
        app.quit()

if __name__ == "__main__":
    test_license_verification()
