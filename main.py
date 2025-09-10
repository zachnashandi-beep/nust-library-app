"""
NUST Library Book Reservation Queue Management System
PyQt5 Implementation with Linked List and License Verification
"""

import sys
import json
import os
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox, QLabel
from PyQt5 import uic
from PyQt5.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt5.QtGui import QMovie
from datetime import datetime

# Application version information
APP_VERSION = "1.1.0"
GITHUB_REPO = "zachnashandi-beep/nust-library-app"  # Your actual GitHub repo
GITHUB_API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"

# Import secure license verification client
from license_client import verify_license_before_startup

class UpdateChecker(QThread):
    """Background thread to check for application updates"""
    update_available = pyqtSignal(str, str, str)  # version, download_url, release_notes
    check_complete = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.github_url = GITHUB_API_URL
    
    def run(self):
        """Check for updates in background"""
        try:
            response = requests.get(self.github_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                latest_version = data.get('tag_name', '').lstrip('v')
                download_url = None
                release_notes = data.get('body', '')
                
                # Find the Windows executable download URL
                for asset in data.get('assets', []):
                    if asset['name'].endswith('.exe'):
                        download_url = asset['browser_download_url']
                        break
                
                if download_url and self.is_newer_version(latest_version, APP_VERSION):
                    self.update_available.emit(latest_version, download_url, release_notes)
            
        except Exception as e:
            print(f"Update check failed: {e}")
        finally:
            self.check_complete.emit()
    
    def is_newer_version(self, latest, current):
        """Compare version strings (e.g., '1.1.0' vs '1.0.0')"""
        try:
            latest_parts = [int(x) for x in latest.split('.')]
            current_parts = [int(x) for x in current.split('.')]
            
            # Pad with zeros if needed
            max_len = max(len(latest_parts), len(current_parts))
            latest_parts.extend([0] * (max_len - len(latest_parts)))
            current_parts.extend([0] * (max_len - len(current_parts)))
            
            return latest_parts > current_parts
        except:
            return False

class Node:
    """Node class for linked list implementation"""
    def __init__(self, student_number, book_title, reservation_time=None):
        self.student_number = student_number
        self.book_title = book_title
        self.reservation_time = reservation_time or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.next = None

class Queue:
    """Queue implementation using linked list"""
    
    def __init__(self, data_file="reservations.json"):
        self.front = None
        self.rear = None
        self.size = 0
        self.data_file = data_file
    
    def create_queue(self):
        """Initialize an empty queue"""
        self.front = None
        self.rear = None
        self.size = 0
    
    def is_empty(self):
        """Check if queue is empty"""
        return self.front is None
    
    def enqueue(self, student_number, book_title):
        """Add a reservation to the end of the queue"""
        new_node = Node(student_number, book_title)
        
        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        
        self.size += 1
    
    def dequeue(self):
        """Remove the first reservation from the queue"""
        if self.is_empty():
            return None
        
        removed_data = {
            'student_number': self.front.student_number,
            'book_title': self.front.book_title
        }
        
        self.front = self.front.next
        
        if self.front is None:
            self.rear = None
        
        self.size -= 1
        return removed_data
    
    def display(self):
        """Return string representation of all reservations"""
        if self.is_empty():
            return "Queue is empty. No reservations to display."
        
        result = f"📚 NUST LIBRARY - BOOK RESERVATION QUEUE\n"
        result += f"{'='*50}\n"
        result += f"Total reservations: {self.size}\n"
        result += f"{'-'*50}\n"
        
        current = self.front
        position = 1
        
        while current:
            result += f"Position {position}:\n"
            result += f"  Student Number: {current.student_number}\n"
            result += f"  Book Title: {current.book_title}\n"
            result += f"  Reservation Time: {current.reservation_time}\n"
            result += f"{'-'*50}\n"
            
            current = current.next
            position += 1
        
        return result
    
    def save_to_file(self):
        """Save current queue to JSON file"""
        try:
            reservations = []
            current = self.front
            
            while current:
                reservation = {
                    "student_number": current.student_number,
                    "book_title": current.book_title,
                    "reservation_time": current.reservation_time
                }
                reservations.append(reservation)
                current = current.next
            
            data = {
                "reservations": reservations,
                "total_count": self.size,
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving to file: {e}")
            return False
    
    def load_from_file(self):
        """Load queue from JSON file"""
        try:
            if not os.path.exists(self.data_file):
                return True  # File doesn't exist, start with empty queue
            
            with open(self.data_file, 'r') as f:
                data = json.load(f)
            
            # Clear current queue
            self.create_queue()
            
            # Load reservations from file
            for reservation in data.get("reservations", []):
                self.enqueue(
                    reservation["student_number"],
                    reservation["book_title"],
                    reservation["reservation_time"]
                )
            
            return True
        except Exception as e:
            print(f"Error loading from file: {e}")
            return False
    
    def get_statistics(self):
        """Get queue statistics"""
        stats = {
            "total_reservations": self.size,
            "is_empty": self.is_empty(),
            "first_reservation": None,
            "last_reservation": None
        }
        
        if not self.is_empty():
            stats["first_reservation"] = {
                "student_number": self.front.student_number,
                "book_title": self.front.book_title,
                "reservation_time": self.front.reservation_time
            }
            
            stats["last_reservation"] = {
                "student_number": self.rear.student_number,
                "book_title": self.rear.book_title,
                "reservation_time": self.rear.reservation_time
            }
        
        return stats

class LoadingAnimation:
    """Class to handle loading animations for buttons"""
    
    def get_resource_path(self, relative_path):
        """Get absolute path to resource, works for dev and for PyInstaller"""
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        
        return os.path.join(base_path, relative_path)
    
    def __init__(self, parent_widget):
        self.parent = parent_widget
        self.loading_gif = self.get_resource_path("gif/loading_1.gif")  # Use loading_1.gif
        self.loading_label = None
        self.original_text = {}
        self.timer = QTimer()
        self.timer.timeout.connect(self.stop_loading)
    
    def start_loading(self, button, duration=3000):
        """Start loading animation for a button"""
        # Store original button text
        self.original_text[button] = button.text()
        
        # Disable the button
        button.setEnabled(False)
        
        # Create loading label if it doesn't exist
        if self.loading_label is None:
            self.loading_label = QLabel(self.parent)
            self.loading_label.setAlignment(Qt.AlignCenter)
            self.loading_label.setStyleSheet("background: transparent; border: none;")
            
            # Set up the GIF animation
            movie = QMovie(self.loading_gif)
            if movie.isValid():
                self.loading_label.setMovie(movie)
                movie.start()
                print(f"Loading GIF started: {self.loading_gif}")
            else:
                print(f"Failed to load GIF: {self.loading_gif}")
                # Fallback: show text instead
                self.loading_label.setText("Loading...")
                self.loading_label.setStyleSheet("color: white; font-weight: bold;")
        
        # Position the loading label over the button with proper sizing
        button_rect = button.geometry()
        # Make the GIF smaller to fit nicely inside the button
        gif_size = min(button_rect.width() - 10, button_rect.height() - 10, 30)  # Max 30px
        x_offset = (button_rect.width() - gif_size) // 2
        y_offset = (button_rect.height() - gif_size) // 2
        
        self.loading_label.setGeometry(
            button_rect.x() + x_offset,
            button_rect.y() + y_offset,
            gif_size,
            gif_size
        )
        self.loading_label.show()
        
        # Clear button text to show only the GIF
        button.setText("")
        
        # Start timer to stop loading after duration (3 seconds)
        self.timer.start(duration)
    
    def stop_loading(self):
        """Stop loading animation and re-enable buttons"""
        # Hide loading label
        if self.loading_label:
            self.loading_label.hide()
        
        # Re-enable all buttons and restore their text
        for button, original_text in self.original_text.items():
            button.setEnabled(True)
            button.setText(original_text)
        
        # Clear the stored text
        self.original_text.clear()
        
        # Stop the timer
        self.timer.stop()

class MainWindow(QMainWindow):
    """Main window class for the application"""
    
    def get_resource_path(self, relative_path):
        """Get absolute path to resource, works for dev and for PyInstaller"""
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        
        return os.path.join(base_path, relative_path)
    
    def __init__(self):
        super().__init__()
        
        # Load the UI file - handle both development and PyInstaller environments
        ui_file_path = None
        
        # Try different possible paths for the UI file
        possible_paths = [
            'Library.ui',  # Development path
            os.path.join(os.path.dirname(__file__), 'Library.ui'),  # Same directory
        ]
        
        # Add PyInstaller paths only if running as executable
        if hasattr(sys, '_MEIPASS'):
            possible_paths.extend([
                os.path.join(sys._MEIPASS, 'Library.ui'),  # PyInstaller temp directory
                os.path.join(os.path.dirname(sys.executable), 'Library.ui'),  # Executable directory
            ])
        
        for path in possible_paths:
            if os.path.exists(path):
                ui_file_path = path
                break
        
        if ui_file_path:
            try:
                uic.loadUi(ui_file_path, self)
                print(f"UI loaded from: {ui_file_path}")
            except Exception as e:
                print(f"Error loading UI from {ui_file_path}: {e}")
                self.setup_ui_programmatically()
        else:
            print("UI file not found, creating programmatic layout")
            self.setup_ui_programmatically()
        
        # Initialize the queue
        self.reservation_queue = Queue()
        
        # Initialize loading animation
        self.loading_animation = LoadingAnimation(self)
        
        # Initialize theme toggle
        self.is_dark_theme = True
        self.setup_theme_toggle()
        
        # Load existing data from file
        self.load_data()
        
        # Connect button signals
        self.connect_buttons()
        
        # Make output read-only
        self.Output.setReadOnly(True)
        
        # Initialize output with welcome message
        self.Output.setText("🏛️ Welcome to NUST Library Reservation Management System\n"
                           "Click 'Create Queue' to start managing reservations.")
        
        # Set up input validation
        self.setup_input_validation()
        
        # Set default window size
        self.resize(1200, 700)  # Width: 1200px, Height: 700px
        
        # Apply dark theme
        self.apply_dark_theme()
        
        # Set up proper layout management
        self.setup_layout_management()
        
        # Initialize update checker
        self.update_checker = UpdateChecker()
        self.update_checker.update_available.connect(self.show_update_dialog)
        self.update_checker.check_complete.connect(self.on_update_check_complete)
        
        # Check for updates after a short delay (don't block startup)
        QTimer.singleShot(3000, self.check_for_updates)  # Check after 3 seconds
    
    def setup_ui_programmatically(self):
        """Create UI programmatically if .ui file is not available"""
        from PyQt5.QtWidgets import (QVBoxLayout, QHBoxLayout, QLabel, 
                                   QLineEdit, QPushButton, QTextEdit, QWidget, QSizePolicy)
        
        # Set window properties
        self.setWindowTitle(f"NUST Library Reservation Management System v{APP_VERSION}")
        self.setGeometry(100, 100, 600, 500)
        
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(25)  # Add more spacing between sections
        layout.setContentsMargins(20, 20, 20, 20)  # Add margins around the layout
        
        # Create input section
        input_layout = QHBoxLayout()
        input_layout.setSpacing(30)  # Add more spacing between input fields
        
        # Student Number input
        student_layout = QVBoxLayout()
        self.StudentNumber_Label = QLabel("Student Number:")
        self.StudentNumber = QLineEdit()
        self.StudentNumber.setPlaceholderText("Enter student number...")
        student_layout.addWidget(self.StudentNumber_Label)
        student_layout.addWidget(self.StudentNumber)
        
        # Book Title input
        book_layout = QVBoxLayout()
        self.BookTitle_Label = QLabel("Book Title:")
        self.BookTitle = QLineEdit()
        self.BookTitle.setPlaceholderText("Enter book title...")
        book_layout.addWidget(self.BookTitle_Label)
        book_layout.addWidget(self.BookTitle)
        
        # Scale up fonts for input fields and labels to match bigger window
        for widget in [self.StudentNumber_Label, self.StudentNumber, self.BookTitle_Label, self.BookTitle]:
            font = widget.font()
            font.setPointSize(font.pointSize() + 6)  # Make text 6 points larger
            widget.setFont(font)
        
        # Set very large height for input fields
        self.StudentNumber.setMinimumHeight(55)
        self.BookTitle.setMinimumHeight(55)
        
        input_layout.addLayout(student_layout)
        input_layout.addLayout(book_layout)
        
        # Create buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)  # Add more spacing between buttons
        
        self.CreateQueue = QPushButton("Create Queue")
        self.AddReservation = QPushButton("Add Reservation")
        self.RemoveReservation = QPushButton("Remove Reservation")
        self.PrintQueue = QPushButton("Print Queue")
        
        # Set very large width and height for buttons to fill the space
        for button in [self.CreateQueue, self.AddReservation, self.RemoveReservation, self.PrintQueue]:
            button.setMinimumWidth(280)  # Very large width
            button.setMinimumHeight(65)  # Very large height
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            # Set very large font for button text
            font = button.font()
            font.setPointSize(font.pointSize() + 6)  # Make text 6 points larger
            button.setFont(font)
        
        button_layout.addWidget(self.CreateQueue)
        button_layout.addWidget(self.AddReservation)
        button_layout.addWidget(self.RemoveReservation)
        button_layout.addWidget(self.PrintQueue)
        
        # Output area
        self.Output = QTextEdit()
        self.Output.setPlaceholderText("Queue output will appear here...")
        
        # Scale up font for output area
        output_font = self.Output.font()
        output_font.setPointSize(output_font.pointSize() + 6)  # Make text 6 points larger
        self.Output.setFont(output_font)
        
        # Set very large minimum height for output area
        self.Output.setMinimumHeight(300)
        
        # Add all sections to main layout
        layout.addLayout(input_layout)
        layout.addLayout(button_layout)
        layout.addWidget(self.Output)
    
    def setup_input_validation(self):
        """Set up input validation for student number field"""
        from PyQt5.QtCore import QRegExp
        from PyQt5.QtGui import QRegExpValidator
        
        # Create a regular expression that only allows digits (0-9)
        # and limits to maximum 10 characters
        regex = QRegExp("^[0-9]{1,10}$")
        validator = QRegExpValidator(regex)
        
        # Apply validator to student number field
        self.StudentNumber.setValidator(validator)
        
        # Set maximum length to 10 characters
        self.StudentNumber.setMaxLength(10)
        
        # Add placeholder text to indicate the format
        self.StudentNumber.setPlaceholderText("Enter student number (digits only)")
    
    def apply_dark_theme(self):
        """Apply sophisticated dark theme with purple accents"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #121212;
                color: #FFFFFF;
            }
            
            QWidget {
                background-color: #121212;
                color: #FFFFFF;
            }
            
            QLabel {
                background-color: transparent;
                color: #FFFFFF;
                font-weight: bold;
                font-size: 17px;
            }
            
            QLineEdit {
                background-color: #2C2C2C;
                color: #FFFFFF;
                border: 2px solid #333333;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 18px;
                font-weight: bold;
                selection-background-color: #3F51B5;
            }
            
            QLineEdit:focus {
                border: 2px solid #BB86FC;
                background-color: #1E1E1E;
            }
            
            QLineEdit:hover {
                border: 2px solid #555555;
            }
            
            QPushButton {
                background-color: #333333;
                color: #FFFFFF;
                border: 2px solid #555555;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 15px;
                min-height: 20px;
            }
            
            QPushButton:hover {
                background-color: #404040;
                border: 2px solid #BB86FC;
            }
            
            QPushButton:pressed {
                background-color: #555555;
                border: 2px solid #9C27B0;
            }
            
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #666666;
                border: 2px solid #333333;
            }
            
            QTextEdit {
                background-color: #1E1E1E;
                color: #FFFFFF;
                border: 2px solid #333333;
                border-radius: 8px;
                padding: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 15px;
                selection-background-color: #3F51B5;
            }
            
            QTextEdit:focus {
                border: 2px solid #BB86FC;
            }
            
            QMenuBar {
                background-color: #121212;
                color: #FFFFFF;
                border-bottom: 1px solid #333333;
            }
            
            QMenuBar::item {
                background-color: transparent;
                padding: 8px 12px;
            }
            
            QMenuBar::item:selected {
                background-color: #333333;
            }
            
            QMenu {
                background-color: #1E1E1E;
                color: #FFFFFF;
                border: 1px solid #333333;
            }
            
            QMenu::item {
                padding: 8px 20px;
            }
            
            QMenu::item:selected {
                background-color: #333333;
            }
            
            QStatusBar {
                background-color: #121212;
                color: #B0B0B0;
                border-top: 1px solid #333333;
            }
            
            QScrollBar:vertical {
                background-color: #1E1E1E;
                width: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #555555;
                border-radius: 6px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #BB86FC;
            }
            
            QScrollBar:horizontal {
                background-color: #1E1E1E;
                height: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:horizontal {
                background-color: #555555;
                border-radius: 6px;
                min-width: 20px;
            }
            
            QScrollBar::handle:horizontal:hover {
                background-color: #BB86FC;
            }
        """)
        
        # Apply sophisticated button styling with purple accents
        button_style = """
            QPushButton {
                background-color: #BB86FC;
                color: #000000;
                border: 2px solid #9C27B0;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 15px;
            }
            QPushButton:hover {
                background-color: #9C27B0;
                border: 2px solid #7B1FA2;
                color: #FFFFFF;
            }
            QPushButton:pressed {
                background-color: #7B1FA2;
                border: 2px solid #6A1B9A;
                color: #FFFFFF;
            }
            QPushButton:disabled {
                background-color: #2a2a2a;
                color: #666666;
                border: 2px solid #333333;
            }
        """
        
        self.CreateQueue.setStyleSheet(button_style)
        self.AddReservation.setStyleSheet(button_style)
        self.RemoveReservation.setStyleSheet(button_style)
        self.PrintQueue.setStyleSheet(button_style)
    
    def setup_theme_toggle(self):
        """Set up theme toggle button"""
        from PyQt5.QtWidgets import QPushButton
        from PyQt5.QtGui import QIcon
        
        # Create theme toggle button
        self.theme_toggle = QPushButton(self)
        self.theme_toggle.setGeometry(10, 10, 50, 40)
        
        # Set initial icon (dark mode icon)
        self.theme_toggle.setIcon(QIcon(self.get_resource_path("icons/darkmode.png")))
        self.theme_toggle.setIconSize(self.theme_toggle.size())
        
        # Theme toggle button will be styled by the current theme
        self.update_theme_toggle_style()
        self.theme_toggle.clicked.connect(self.toggle_theme)
    
    def update_theme_toggle_style(self):
        """Update theme toggle button styling based on current theme"""
        if self.is_dark_theme:
            self.theme_toggle.setStyleSheet("""
                QPushButton {
                    background-color: #BB86FC;
                    border: 2px solid #9C27B0;
                    border-radius: 20px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #9C27B0;
                    border: 2px solid #7B1FA2;
                }
                QPushButton:pressed {
                    background-color: #7B1FA2;
                    border: 2px solid #6A1B9A;
                }
            """)
        else:
            self.theme_toggle.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    border: 2px solid #1976D2;
                    border-radius: 20px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                    border: 2px solid #1565C0;
                }
                QPushButton:pressed {
                    background-color: #1565C0;
                    border: 2px solid #0d47a1;
                }
            """)
    
    def toggle_theme(self):
        """Toggle between dark and light theme"""
        from PyQt5.QtGui import QIcon
        
        self.is_dark_theme = not self.is_dark_theme
        
        if self.is_dark_theme:
            self.theme_toggle.setIcon(QIcon(self.get_resource_path("icons/darkmode.png")))
            self.apply_dark_theme()
        else:
            self.theme_toggle.setIcon(QIcon(self.get_resource_path("icons/lightmode.png")))
            self.apply_light_theme()
        
        # Update theme toggle button styling
        self.update_theme_toggle_style()
    
    def apply_light_theme(self):
        """Apply sophisticated light theme with blue accents"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
                color: #212121;
            }
            
            QWidget {
                background-color: #FFFFFF;
                color: #212121;
            }
            
            QLabel {
                background-color: transparent;
                color: #212121;
                font-weight: bold;
                font-size: 17px;
            }
            
            QLineEdit {
                background-color: #FFFFFF;
                color: #212121;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 18px;
                font-weight: bold;
                selection-background-color: #E3F2FD;
            }
            
            QLineEdit:focus {
                border: 2px solid #2196F3;
                background-color: #F5F5F5;
            }
            
            QLineEdit:hover {
                border: 2px solid #999999;
            }
            
            QPushButton {
                background-color: #F5F5F5;
                color: #212121;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 15px;
                min-height: 20px;
            }
            
            QPushButton:hover {
                background-color: #E0E0E0;
                border: 2px solid #2196F3;
            }
            
            QPushButton:pressed {
                background-color: #D0D0D0;
                border: 2px solid #1976D2;
            }
            
            QPushButton:disabled {
                background-color: #F5F5F5;
                color: #BDBDBD;
                border: 2px solid #E0E0E0;
            }
            
            QTextEdit {
                background-color: #F5F5F5;
                color: #212121;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 15px;
                selection-background-color: #E3F2FD;
            }
            
            QTextEdit:focus {
                border: 2px solid #2196F3;
            }
            
            QMenuBar {
                background-color: #FFFFFF;
                color: #212121;
                border-bottom: 1px solid #E0E0E0;
            }
            
            QMenuBar::item {
                background-color: transparent;
                padding: 8px 12px;
            }
            
            QMenuBar::item:selected {
                background-color: #E0E0E0;
            }
            
            QMenu {
                background-color: #FFFFFF;
                color: #212121;
                border: 1px solid #E0E0E0;
            }
            
            QMenu::item {
                padding: 8px 20px;
            }
            
            QMenu::item:selected {
                background-color: #E0E0E0;
            }
            
            QStatusBar {
                background-color: #FFFFFF;
                color: #757575;
                border-top: 1px solid #E0E0E0;
            }
            
            QScrollBar:vertical {
                background-color: #F5F5F5;
                width: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:vertical {
                background-color: #BDBDBD;
                border-radius: 6px;
                min-height: 20px;
            }
            
            QScrollBar::handle:vertical:hover {
                background-color: #2196F3;
            }
            
            QScrollBar:horizontal {
                background-color: #F5F5F5;
                height: 12px;
                border-radius: 6px;
            }
            
            QScrollBar::handle:horizontal {
                background-color: #BDBDBD;
                border-radius: 6px;
                min-width: 20px;
            }
            
            QScrollBar::handle:horizontal:hover {
                background-color: #2196F3;
            }
        """)
        
        # Apply sophisticated button styling with blue accents
        button_style = """
            QPushButton {
                background-color: #2196F3;
                color: #FFFFFF;
                border: 2px solid #1976D2;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 15px;
            }
            QPushButton:hover {
                background-color: #1976D2;
                border: 2px solid #1565C0;
                color: #FFFFFF;
            }
            QPushButton:pressed {
                background-color: #1565C0;
                border: 2px solid #0d47a1;
                color: #FFFFFF;
            }
            QPushButton:disabled {
                background-color: #F5F5F5;
                color: #BDBDBD;
                border: 2px solid #E0E0E0;
            }
        """
        
        self.CreateQueue.setStyleSheet(button_style)
        self.AddReservation.setStyleSheet(button_style)
        self.RemoveReservation.setStyleSheet(button_style)
        self.PrintQueue.setStyleSheet(button_style)
    
    def load_data(self):
        """Load data from JSON file on startup"""
        if self.reservation_queue.load_from_file():
            if not self.reservation_queue.is_empty():
                self.Output.append("📁 Loaded existing reservations from file!")
                self.Output.append(f"   Total reservations loaded: {self.reservation_queue.size}")
                self.Output.append("=" * 50)
            else:
                self.Output.append("🏛️ Welcome to NUST Library Reservation Management System")
                self.Output.append("Click 'Create Queue' to start managing reservations.")
        else:
            self.Output.append("❌ Error loading data from file!")
            self.Output.append("Starting with empty queue...")
    
    def save_data(self):
        """Save data to JSON file"""
        if self.reservation_queue.save_to_file():
            self.Output.append("💾 Data saved successfully!")
        else:
            self.Output.append("❌ Error saving data to file!")
    
    def setup_layout_management(self):
        """Set up proper layout management for resizing"""
        from PyQt5.QtCore import QTimer
        
        # Set minimum size to prevent window from being too small
        self.setMinimumSize(1000, 500)
        
        # Don't set maximum size - allow full maximization
        
        # Store original geometry for reference
        self.original_geometry = self.geometry()
        self.original_widget_geometries = {}
        
        # Store original widget geometries
        self.store_original_geometries()
        
        # Set up a timer to handle resize events
        self.resize_timer = QTimer()
        self.resize_timer.timeout.connect(self.adjust_layout)
        self.resize_timer.setSingleShot(True)
        
        # Connect resize event
        self.resizeEvent = self.on_resize_event
    
    def store_original_geometries(self):
        """Store the original geometries of all widgets"""
        widgets = [
            self.StudentNumber_Label,
            self.StudentNumber,
            self.BookTitle_Label,
            self.BookTitle,
            self.CreateQueue,
            self.AddReservation,
            self.RemoveReservation,
            self.PrintQueue,
            self.Output
        ]
        
        for widget in widgets:
            if widget is not None:
                self.original_widget_geometries[widget] = widget.geometry()
    
    def on_resize_event(self, event):
        """Handle window resize events"""
        # Start timer to delay layout adjustment
        self.resize_timer.start(50)  # 50ms delay
        super().resizeEvent(event)
    
    def adjust_layout(self):
        """Adjust layout when window is resized"""
        current_size = self.size()
        original_size = self.original_geometry.size()
        
        # Calculate scaling factors
        scale_x = current_size.width() / original_size.width()
        scale_y = current_size.height() / original_size.height()
        
        # Adjust positions and sizes of widgets using original geometries
        for widget, original_rect in self.original_widget_geometries.items():
            if widget is not None:
                # Calculate new position and size based on original geometry
                new_x = int(original_rect.x() * scale_x)
                new_y = int(original_rect.y() * scale_y)
                new_width = int(original_rect.width() * scale_x)
                new_height = int(original_rect.height() * scale_y)
                
                # Apply new geometry
                widget.setGeometry(new_x, new_y, new_width, new_height)
    
    def connect_buttons(self):
        """Connect button signals to their respective methods"""
        self.CreateQueue.clicked.connect(self.create_queue)
        self.AddReservation.clicked.connect(self.add_reservation)
        self.RemoveReservation.clicked.connect(self.remove_reservation)
        self.PrintQueue.clicked.connect(self.print_queue)
    
    def create_queue(self):
        """Create/reset the queue"""
        # Start loading animation
        self.loading_animation.start_loading(self.CreateQueue, 3000)
        
        # Perform the operation
        self.reservation_queue.create_queue()
        self.Output.clear()
        self.Output.append("✅ Queue created successfully!")
        self.Output.append("Queue is now empty and ready for reservations.")
        self.Output.append("=" * 50)
        # Save the empty queue to file
        self.save_data()
    
    def add_reservation(self):
        """Add a new reservation to the queue"""
        student_number = self.StudentNumber.text().strip()
        book_title = self.BookTitle.text().strip()
        
        # Validate input
        if not student_number:
            self.Output.append("❌ Error: Student number cannot be empty!")
            return
        
        if not book_title:
            self.Output.append("❌ Error: Book title cannot be empty!")
            return
        
        # Additional validation for student number format
        if not student_number.isdigit():
            self.Output.append("❌ Error: Student number must contain only digits!")
            return
        
        if len(student_number) < 1 or len(student_number) > 10:
            self.Output.append("❌ Error: Student number must be between 1 and 10 digits!")
            return
        
        # Start loading animation
        self.loading_animation.start_loading(self.AddReservation, 3000)
        
        # Add reservation to queue
        self.reservation_queue.enqueue(student_number, book_title)
        
        # Clear input fields
        self.StudentNumber.clear()
        self.BookTitle.clear()
        
        # Show success message
        self.Output.append(f"✅ Reservation added successfully!")
        self.Output.append(f"   Student: {student_number}")
        self.Output.append(f"   Book: {book_title}")
        self.Output.append(f"   Position in queue: {self.reservation_queue.size}")
        self.Output.append("-" * 50)
        
        # Save data to file
        self.save_data()
    
    def remove_reservation(self):
        """Remove the first reservation from the queue"""
        if self.reservation_queue.is_empty():
            self.Output.append("❌ Error: Queue is empty! No reservations to remove.")
            return
        
        # Start loading animation
        self.loading_animation.start_loading(self.RemoveReservation, 3000)
        
        removed_reservation = self.reservation_queue.dequeue()
        
        if removed_reservation:
            self.Output.append("✅ Reservation removed successfully!")
            self.Output.append(f"   Student: {removed_reservation['student_number']}")
            self.Output.append(f"   Book: {removed_reservation['book_title']}")
            self.Output.append(f"   Remaining in queue: {self.reservation_queue.size}")
            self.Output.append("-" * 50)
            
            # Save data to file
            self.save_data()
    
    def print_queue(self):
        """Print the entire queue"""
        if self.reservation_queue.is_empty():
            self.Output.append("❌ Error: Queue is empty! No reservations to display.")
            return
        
        # Start loading animation
        self.loading_animation.start_loading(self.PrintQueue, 3000)
        
        queue_display = self.reservation_queue.display()
        self.Output.append(queue_display)
    
    def check_for_updates(self):
        """Start checking for updates in background"""
        if not self.update_checker.isRunning():
            self.update_checker.start()
    
    def show_update_dialog(self, version, download_url, release_notes):
        """Show update available dialog"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTextEdit, QLabel
        from PyQt5.QtCore import QUrl
        from PyQt5.QtGui import QDesktopServices
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Update Available!")
        dialog.setFixedSize(500, 400)
        dialog.setWindowFlags(Qt.WindowStaysOnTopHint)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel(f"🎉 New Version {version} Available!")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2E8B57; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Current version info
        current_info = QLabel(f"Current Version: {APP_VERSION}")
        current_info.setStyleSheet("font-size: 12px; color: #666; margin: 5px;")
        current_info.setAlignment(Qt.AlignCenter)
        layout.addWidget(current_info)
        
        # Release notes
        notes_label = QLabel("What's New:")
        notes_label.setStyleSheet("font-weight: bold; margin: 10px 0 5px 0;")
        layout.addWidget(notes_label)
        
        notes_text = QTextEdit()
        notes_text.setPlainText(release_notes or "Bug fixes and improvements")
        notes_text.setReadOnly(True)
        notes_text.setMaximumHeight(150)
        layout.addWidget(notes_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        update_btn = QPushButton("Download Update")
        update_btn.setStyleSheet("""
            QPushButton {
                background-color: #2E8B57;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #228B22;
            }
        """)
        update_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(download_url)))
        
        later_btn = QPushButton("Remind Me Later")
        later_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C757D;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5A6268;
            }
        """)
        later_btn.clicked.connect(dialog.accept)
        
        button_layout.addWidget(update_btn)
        button_layout.addWidget(later_btn)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        dialog.exec_()
    
    def on_update_check_complete(self):
        """Called when update check is complete"""
        print("Update check completed")
    
    def closeEvent(self, event):
        """Handle application close event"""
        # Save data before closing
        self.save_data()
        # Close immediately without confirmation dialog
        event.accept()

def main():
    """Main function to run the application with license verification"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("NUST Library Reservation System")
    app.setApplicationVersion("1.0")
    
    # Verify license before starting the main application
    # Use Heroku monitoring server for license verification
    heroku_server_url = "https://license-monitoring-dashboard-3071fa4f122b.herokuapp.com"
    if verify_license_before_startup(app, MainWindow, heroku_server_url):
        # Start the event loop - this keeps the application running
        app.exec_()
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
