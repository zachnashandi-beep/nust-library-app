"""
License Verification Module for PyQt5 Applications
Handles online license verification with GitHub Pages integration
"""

import requests
import json
import datetime
from PyQt5.QtWidgets import QMessageBox, QApplication
from PyQt5.QtCore import QThread, pyqtSignal
import hashlib
import platform
import os

class LicenseVerifier(QThread):
    """
    Thread-based license verifier to prevent UI blocking during network requests
    """
    verification_complete = pyqtSignal(bool, str)  # success, message
    
    def __init__(self, license_key):
        super().__init__()
        self.license_key = license_key
        self.obfuscated_url = self._obfuscate_url()
    
    def _obfuscate_url(self):
        """
        Obfuscate the GitHub Pages URL to make it less visible to casual users
        """
        # Always use GitHub Pages for security - never use local files
        # Base64 encoded URL parts for GitHub Pages
        base_url = "aHR0cHM6Ly96YWNobmFzaGFuZGktYmVlcC5naXRodWIuaW8="
        path = "emFjaGFwcC9saWNlbnNlLmpzb24="
        
        import base64
        full_url = base64.b64decode(base_url).decode() + "/" + base64.b64decode(path).decode()
        return full_url
    
    def run(self):
        """
        Main verification logic running in separate thread
        """
        try:
            # Check internet connectivity
            if not self._check_internet_connection():
                self.verification_complete.emit(False, "No internet connection detected. Please check your network and try again.")
                return
            
            # Fetch license data
            license_data = self._fetch_license_data()
            if not license_data:
                self.verification_complete.emit(False, "Failed to fetch license information. Please try again later.")
                return
            
            # Verify license key
            verification_result = self._verify_license_key(license_data)
            if verification_result['success']:
                self.verification_complete.emit(True, f"License verified for {verification_result['user_name']}")
            else:
                self.verification_complete.emit(False, verification_result['message'])
                
        except Exception as e:
            self.verification_complete.emit(False, f"An unexpected error occurred: {str(e)}")
    
    def _check_internet_connection(self):
        """
        Check if internet connection is available
        """
        try:
            # Try to connect to a reliable service
            response = requests.get("https://www.google.com", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _fetch_license_data(self):
        """
        Fetch license data from GitHub Pages (secure online verification)
        """
        try:
            # Always fetch from GitHub Pages for security
            response = requests.get(self.obfuscated_url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Network error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error fetching license: {e}")
            return None
    
    def _verify_license_key(self, license_data):
        """
        Verify the provided license key against the fetched data
        """
        try:
            if 'users' not in license_data:
                return {'success': False, 'message': 'Invalid license file format.'}
            
            # Find user with matching license key
            user = None
            for u in license_data['users']:
                if u.get('license_key') == self.license_key:
                    user = u
                    break
            
            if not user:
                return {'success': False, 'message': 'Incorrect license key. Please check your key and try again.'}
            
            # Check if license is valid
            if not user.get('valid', False):
                return {'success': False, 'message': 'This license key has been deactivated.'}
            
            # Check expiration date
            expires_str = user.get('expires', '')
            if not expires_str:
                return {'success': False, 'message': 'License information is incomplete.'}
            
            try:
                expires_date = datetime.datetime.strptime(expires_str, '%Y-%m-%d').date()
                if expires_date < datetime.date.today():
                    return {'success': False, 'message': f'This license expired on {expires_str}. Please renew your license.'}
            except ValueError:
                return {'success': False, 'message': 'License information is corrupted.'}
            
            return {
                'success': True, 
                'user_name': user.get('name', 'Unknown User'),
                'expires': expires_str
            }
            
        except Exception as e:
            return {'success': False, 'message': f'License verification failed: {str(e)}'}

class LicenseManager:
    """
    Main license management class
    """
    
    def __init__(self):
        self.verifier = None
        self.verification_callback = None
    
    def verify_license(self, license_key, callback=None):
        """
        Start license verification process
        """
        if not license_key or not license_key.strip():
            self._show_error("Please enter a license key.")
            return False
        
        # Validate license key format
        if not self._validate_license_format(license_key):
            self._show_error("Incorrect license key format. Please enter exactly 16 characters (letters and numbers only).")
            return False
        
        self.verification_callback = callback
        self.verifier = LicenseVerifier(license_key.strip())
        self.verifier.verification_complete.connect(self._on_verification_complete)
        self.verifier.start()
        return True
    
    def _validate_license_format(self, license_key):
        """
        Validate license key format (XXXX-XXXX-XXXX-XXXX)
        """
        # Remove dashes for validation
        clean_key = license_key.replace('-', '')
        
        # Check if it's exactly 16 characters and alphanumeric
        if len(clean_key) != 16:
            return False
        
        if not clean_key.isalnum():
            return False
        
        return True
    
    def _on_verification_complete(self, success, message):
        """
        Handle verification completion
        """
        print(f"Verification complete: success={success}, message={message}")  # Debug output
        
        if success:
            self._show_success(message)
            if self.verification_callback:
                self.verification_callback(True)
        else:
            self._show_error(message)
            if self.verification_callback:
                self.verification_callback(False)
    
    def _show_success(self, message):
        """
        Show success message
        """
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("License Verified")
        msg.setText("License verification successful!")
        msg.setInformativeText(message)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()
    
    def _show_error(self, message):
        """
        Show error message
        """
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle("License Verification Failed")
        msg.setText("License verification failed!")
        msg.setInformativeText(message)
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()

def show_license_dialog():
    """
    Show license input dialog with auto-formatting
    """
    from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
    from PyQt5.QtCore import Qt
    from PyQt5.QtGui import QRegExpValidator
    from PyQt5.QtCore import QRegExp
    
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
            from PyQt5.QtWidgets import QMessageBox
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

def check_internet_connection():
    """
    Check if internet connection is available
    """
    try:
        import requests
        response = requests.get("https://www.google.com", timeout=5)
        return response.status_code == 200
    except:
        return False

def verify_license_before_startup(app, main_window_class, *args, **kwargs):
    """
    Verify license before starting the main application
    """
    # Check internet connection first
    if not check_internet_connection():
        QMessageBox.critical(None, "No Internet Connection", 
                           "This program requires an internet connection to verify your license.\n\n"
                           "Please check your internet connection and try again.")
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
        
        print(f"License key provided: {license_key}")
        
        # Verify license key
        try:
            # Fetch license data from GitHub Pages (secure online verification)
            print("Fetching license data from secure server...")
            license_data = None
            
            # Use the LicenseVerifier to fetch data securely
            verifier = LicenseVerifier(license_key)
            license_data = verifier._fetch_license_data()
            
            if not license_data:
                QMessageBox.critical(None, "License Error", 
                                   "Failed to fetch license data from server.\n\n"
                                   "Please check your internet connection and try again.")
                continue  # Go back to license dialog
            
            # Verify license key
            if not license_data or 'users' not in license_data:
                QMessageBox.critical(None, "License Error", "Invalid license file format.")
                app.quit()
                return False
            
            # Find user with matching license key
            user = None
            for u in license_data['users']:
                if u.get('license_key') == license_key:
                    user = u
                    break
            
            if not user:
                QMessageBox.warning(None, "Incorrect License Key", 
                                  "Incorrect license key. Please check your key and try again.")
                continue  # Go back to license dialog
            
            # Check if license is valid
            if not user.get('valid', False):
                QMessageBox.warning(None, "License Deactivated", 
                                  "This license key has been deactivated.")
                continue  # Go back to license dialog
            
            # Check expiration date
            expires_str = user.get('expires', '')
            if not expires_str:
                QMessageBox.warning(None, "License Error", 
                                  "License information is incomplete.")
                continue  # Go back to license dialog
            
            try:
                expires_date = datetime.datetime.strptime(expires_str, '%Y-%m-%d').date()
                if expires_date < datetime.date.today():
                    QMessageBox.warning(None, "License Expired", 
                                      f"This license expired on {expires_str}. Please renew your license.")
                    continue  # Go back to license dialog
            except ValueError:
                QMessageBox.warning(None, "License Error", 
                                  "License information is corrupted.")
                continue  # Go back to license dialog
            
            # License is valid - show success and launch app
            QMessageBox.information(None, "License Verified", 
                                  f"License verified for {user.get('name', 'Unknown User')}")
            
            # Launch main window
            main_window = main_window_class(*args, **kwargs)
            main_window.show()
            return True
            
        except Exception as e:
            print(f"License verification error: {e}")
            QMessageBox.critical(None, "License Error", 
                               f"An error occurred during license verification: {str(e)}")
            app.quit()
            return False

# Example usage function
def example_integration():
    """
    Example of how to integrate license verification with your existing app
    """
    from PyQt5.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    
    # Your existing main window class
    class MainWindow:
        def __init__(self):
            # Your existing initialization code
            pass
    
    # Verify license before starting
    if verify_license_before_startup(app, MainWindow):
        sys.exit(app.exec_())
    else:
        sys.exit(1)

if __name__ == "__main__":
    example_integration()
