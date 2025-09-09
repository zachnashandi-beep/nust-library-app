"""
Secure License Verification Client for PyQt5 Applications
Communicates with Flask backend API for license verification
"""

import requests
import json
from datetime import datetime
from PyQt5.QtWidgets import QApplication, QMessageBox, QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
from PyQt5.QtCore import Qt

class LicenseClient:
    """
    Client for communicating with the Flask license verification server
    """
    
    def __init__(self, server_url="http://localhost:5000"):
        self.server_url = server_url
        self.verify_endpoint = f"{server_url}/verify"
        self.health_endpoint = f"{server_url}/health"
    
    def check_server_health(self):
        """
        Check if the license server is running and accessible
        """
        try:
            response = requests.get(self.health_endpoint, timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def verify_license(self, license_key):
        """
        Verify a license key with the server
        
        Returns:
            dict: {
                "success": bool,
                "valid": bool,
                "user": str (if valid),
                "expires": str (if valid),
                "reason": str (if invalid),
                "error": str (if server error)
            }
        """
        try:
            # Prepare request data
            data = {
                "license_key": license_key
            }
            
            # Send request to server
            response = requests.post(
                self.verify_endpoint,
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            # Parse response
            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "valid": result.get("valid", False),
                    "user": result.get("user", ""),
                    "expires": result.get("expires", ""),
                    "reason": result.get("reason", "")
                }
            else:
                return {
                    "success": False,
                    "error": f"Server returned status code: {response.status_code}"
                }
                
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Cannot connect to license server. Please check your internet connection."
            }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "License verification timed out. Please try again."
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"An error occurred: {str(e)}"
            }

def show_license_dialog():
    """
    Show license input dialog with auto-formatting
    """
    dialog = QDialog()
    dialog.setWindowTitle("License Verification")
    dialog.setFixedSize(450, 250)
    dialog.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.WindowCloseButtonHint)
    
    layout = QVBoxLayout()
    
    # Title
    title = QLabel("Enter License Key")
    title.setAlignment(Qt.AlignCenter)
    title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
    layout.addWidget(title)
    
    # Instructions
    instructions = QLabel("Enter 16 characters (letters and numbers only)")
    instructions.setAlignment(Qt.AlignCenter)
    instructions.setStyleSheet("font-size: 12px; color: #666; margin-bottom: 20px;")
    layout.addWidget(instructions)
    
    # License key input with auto-formatting
    license_input = QLineEdit()
    license_input.setPlaceholderText("XXXX-XXXX-XXXX-XXXX")
    license_input.setMaxLength(19)  # 16 chars + 3 dashes
    license_input.setStyleSheet("""
        QLineEdit {
            padding: 15px;
            font-size: 16px;
            border: 2px solid #ddd;
            border-radius: 8px;
            text-align: center;
            letter-spacing: 2px;
            font-family: 'Courier New', monospace;
        }
        QLineEdit:focus {
            border-color: #2196F3;
        }
    """)
    
    # Auto-formatting function
    def format_license_key(text):
        # Remove all non-alphanumeric characters
        cleaned = ''.join(c for c in text if c.isalnum())
        
        # Limit to 16 characters
        cleaned = cleaned[:16]
        
        # Add dashes every 4 characters
        formatted = ''
        for i, char in enumerate(cleaned):
            if i > 0 and i % 4 == 0:
                formatted += '-'
            formatted += char
        
        return formatted
    
    def on_text_changed():
        current_text = license_input.text()
        formatted_text = format_license_key(current_text)
        
        # Only update if the formatted text is different
        if formatted_text != current_text:
            # Store cursor position
            cursor_pos = license_input.cursorPosition()
            
            # Update text
            license_input.setText(formatted_text)
            
            # Restore cursor position (adjust for added dashes)
            dashes_before_cursor = formatted_text[:cursor_pos].count('-')
            new_cursor_pos = min(cursor_pos + dashes_before_cursor, len(formatted_text))
            license_input.setCursorPosition(new_cursor_pos)
    
    license_input.textChanged.connect(on_text_changed)
    layout.addWidget(license_input)
    
    # Buttons
    button_layout = QHBoxLayout()
    
    verify_btn = QPushButton("Verify License")
    verify_btn.setStyleSheet("""
        QPushButton {
            background-color: #2196F3;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1976D2;
        }
        QPushButton:disabled {
            background-color: #ccc;
        }
    """)
    
    cancel_btn = QPushButton("Cancel")
    cancel_btn.setStyleSheet("""
        QPushButton {
            background-color: #f44336;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #d32f2f;
        }
    """)
    
    button_layout.addWidget(verify_btn)
    button_layout.addWidget(cancel_btn)
    layout.addLayout(button_layout)
    
    dialog.setLayout(layout)
    
    # Connect signals
    result = {'verified': False, 'license_key': None}
    
    def on_verify():
        license_key = license_input.text().strip()
        # Remove dashes for validation
        clean_key = license_key.replace('-', '')
        
        if len(clean_key) == 16:
            result['license_key'] = license_key
            dialog.accept()
        else:
            # Show error message
            QMessageBox.warning(dialog, "Invalid License Key", 
                              "Please enter exactly 16 characters (letters and numbers only).")
    
    def on_cancel():
        dialog.reject()
    
    verify_btn.clicked.connect(on_verify)
    cancel_btn.clicked.connect(on_cancel)
    license_input.returnPressed.connect(on_verify)
    
    # Focus on input
    license_input.setFocus()
    
    if dialog.exec_() == QDialog.Accepted:
        return result['license_key']
    return None

def verify_license_before_startup(app, main_window_class, server_url="http://localhost:5000", *args, **kwargs):
    """
    Verify license before starting the main application using Flask API
    
    Args:
        app: QApplication instance
        main_window_class: Main window class to instantiate
        server_url: URL of the Flask license server
        *args, **kwargs: Arguments to pass to main window class
    """
    # Create license client
    license_client = LicenseClient(server_url)
    
    # Check if server is running
    if not license_client.check_server_health():
        QMessageBox.critical(None, "License Server Unavailable", 
                           "Cannot connect to the license verification server.\n\n"
                           "Please ensure:\n"
                           "1. You have an internet connection\n"
                           "2. The license server is running\n"
                           "3. Your firewall allows the connection")
        app.quit()
        return False
    
    # Keep trying license verification until user cancels or succeeds
    while True:
        # Show license dialog
        license_key = show_license_dialog()
        if not license_key:
            print("No license key provided - user cancelled")
            app.quit()
            return False
        
        print(f"Verifying license key: {license_key}")
        
        # Verify license with server
        result = license_client.verify_license(license_key)
        
        if not result["success"]:
            QMessageBox.critical(None, "License Verification Error", 
                               f"Failed to verify license:\n\n{result['error']}")
            continue
        
        if not result["valid"]:
            # Show appropriate error message based on reason
            reason = result["reason"]
            if reason == "invalid":
                QMessageBox.warning(None, "Invalid License Key", 
                                  "Incorrect license key. Please check your key and try again.")
            elif reason == "expired":
                QMessageBox.warning(None, "License Expired", 
                                  "This license has expired. Please renew your license.")
            elif reason == "revoked":
                QMessageBox.warning(None, "License Revoked", 
                                  "This license has been deactivated.")
            else:
                QMessageBox.warning(None, "License Error", 
                                  f"License verification failed: {reason}")
            continue
        
        # License is valid - show success and launch app
        QMessageBox.information(None, "License Verified", 
                              f"License verified for {result['user']}\n"
                              f"Expires: {result['expires']}")
        
        # Launch main window
        main_window = main_window_class(*args, **kwargs)
        main_window.show()
        return True

# Example usage
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    # Example main window class
    class MainWindow:
        def __init__(self):
            print("Main window created!")
    
    # Verify license before starting
    if verify_license_before_startup(app, MainWindow):
        sys.exit(app.exec_())
    else:
        sys.exit(1)
