"""
Demo script to show how to run the NUST Library Reservation Management System
"""

import sys
import os

def check_pyqt5():
    """Check if PyQt5 is installed"""
    try:
        import PyQt5
        print("✅ PyQt5 is installed")
        return True
    except ImportError:
        print("❌ PyQt5 is not installed")
        print("Please install it using: pip install PyQt5")
        return False

def run_application():
    """Run the main application"""
    if not check_pyqt5():
        return
    
    print("\n🚀 Starting NUST Library Reservation Management System...")
    print("=" * 60)
    
    try:
        from main import main
        main()
    except Exception as e:
        print(f"❌ Error running application: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure all files are in the same directory")
        print("2. Check that PyQt5 is properly installed")
        print("3. Verify the library_ui.ui file exists")

def show_instructions():
    """Show usage instructions"""
    print("\n📋 USAGE INSTRUCTIONS")
    print("=" * 30)
    print("1. Click 'Create Queue' to initialize an empty queue")
    print("2. Enter student number and book title")
    print("3. Click 'Add Reservation' to add to queue")
    print("4. Click 'Remove Reservation' to serve the next student")
    print("5. Click 'Print Queue' to view all reservations")
    print("\n💡 Tips:")
    print("- The output area is read-only")
    print("- Empty fields will show error messages")
    print("- Queue follows FIFO (First In, First Out) order")
    print("- All operations are logged in the output area")

if __name__ == "__main__":
    print("🏛️  NUST LIBRARY RESERVATION MANAGEMENT SYSTEM")
    print("=" * 60)
    
    show_instructions()
    
    choice = input("\nPress Enter to start the application (or 'q' to quit): ").strip().lower()
    
    if choice != 'q':
        run_application()
    else:
        print("👋 Goodbye!")
