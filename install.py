"""
Installation script for NUST Library Reservation Management System
"""

import subprocess
import sys
import os

def install_pyqt5():
    """Install PyQt5 using pip"""
    print("🔧 Installing PyQt5...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5"])
        print("✅ PyQt5 installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing PyQt5: {e}")
        return False

def check_files():
    """Check if all required files exist"""
    required_files = [
        "main.py",
        "library_ui.ui", 
        "test_app.py",
        "requirements.txt"
    ]
    
    print("📁 Checking required files...")
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ All required files present!")
    return True

def main():
    """Main installation function"""
    print("🏛️  NUST LIBRARY RESERVATION SYSTEM - INSTALLATION")
    print("=" * 60)
    
    # Check files
    if not check_files():
        print("\n❌ Installation failed: Missing required files")
        return
    
    # Check if PyQt5 is already installed
    try:
        import PyQt5
        print("✅ PyQt5 is already installed!")
    except ImportError:
        print("❌ PyQt5 not found. Installing...")
        if not install_pyqt5():
            print("\n❌ Installation failed!")
            return
    
    print("\n🎉 Installation completed successfully!")
    print("\nTo run the application:")
    print("  python main.py")
    print("\nTo run tests:")
    print("  python test_app.py")
    print("\nTo run demo:")
    print("  python run_demo.py")

if __name__ == "__main__":
    main()
