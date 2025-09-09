# NUST Library Reservation Management System - PyQt5

A PyQt5-based application for managing book reservations using a linked list data structure.

## 🎯 Features

- **Create Queue**: Initialize an empty reservation queue
- **Add Reservation**: Add new book reservations to the queue
- **Remove Reservation**: Remove the first reservation (FIFO)
- **Print Queue**: Display all current reservations
- **Error Handling**: Proper validation and error messages
- **Modern UI**: Clean, intuitive interface with styled buttons

## 🏗️ Technical Implementation

### Data Structures
- **Node Class**: Represents individual reservations
  - `student_number`: Student identifier
  - `book_title`: Title of the reserved book
  - `next`: Pointer to next node

- **Queue Class**: Manages the reservation queue
  - `front`: Pointer to first reservation
  - `rear`: Pointer to last reservation
  - `size`: Current queue size

### Key Methods
- `create_queue()`: Initialize empty queue
- `enqueue(student_number, book_title)`: Add reservation
- `dequeue()`: Remove first reservation
- `display()`: Return formatted queue representation
- `is_empty()`: Check if queue is empty

## 🚀 Installation & Setup

### Prerequisites
- Python 3.6 or higher
- PyQt5

### Installation
1. Install PyQt5:
```bash
pip install PyQt5
```

Or install from requirements:
```bash
pip install -r requirements.txt
```

## 🎮 Usage

### Running the Application
```bash
python main.py
```

### Running Tests
```bash
python test_app.py
```

## 📋 UI Components

The application includes the following UI elements as specified:

- **QLabel**: `StudentNumber_Label` - Label for student number input
- **QLabel**: `BookTitle_Label` - Label for book title input
- **QLineEdit**: `StudentNumber` - Input field for student number
- **QLineEdit**: `BookTitle` - Input field for book title
- **QPushButton**: `CreateQueue` - Button to create/reset queue
- **QPushButton**: `AddReservation` - Button to add new reservation
- **QPushButton**: `RemoveReservation` - Button to remove first reservation
- **QPushButton**: `PrintQueue` - Button to display all reservations
- **QTextEdit**: `Output` - Read-only output area for displaying results

## 🔧 Button Functionality

1. **Create Queue**: Resets the queue to empty state
2. **Add Reservation**: 
   - Takes input from StudentNumber and BookTitle fields
   - Validates input (non-empty)
   - Adds reservation to queue
   - Clears input fields
   - Shows success message
3. **Remove Reservation**: 
   - Removes first reservation (FIFO)
   - Shows error if queue is empty
   - Displays removed reservation details
4. **Print Queue**: 
   - Displays all reservations with positions
   - Shows error if queue is empty
   - Formatted output with timestamps

## 🎨 UI Design

The application features:
- **Styled Buttons**: Color-coded buttons for different actions
- **Input Validation**: Real-time validation with error messages
- **Read-only Output**: Prevents user input in output area
- **Responsive Layout**: Clean, organized interface
- **Error Handling**: User-friendly error messages

## 🧪 Testing

The application includes comprehensive testing:
- Linked list implementation tests
- Queue operations validation
- Edge case handling (empty queue)
- Node class functionality

## 📁 File Structure

```
├── main.py              # Main PyQt5 application
├── library_ui.ui        # Qt Designer UI file
├── test_app.py          # Test suite for linked list
├── requirements.txt     # Python dependencies
└── README.md           # This documentation
```

## 🔍 Algorithm Complexity

- **Enqueue**: O(1) - Constant time
- **Dequeue**: O(1) - Constant time
- **Display**: O(n) - Linear time (where n = queue size)
- **Space**: O(n) - Linear space for n reservations

## 🎓 Educational Value

This project demonstrates:
- Linked list data structure implementation
- Queue (FIFO) operations
- PyQt5 GUI development
- Object-oriented programming
- Event handling and signal-slot connections
- Input validation and error handling
- UI/UX design principles

## 🚨 Error Handling

The application handles various error conditions:
- Empty input fields
- Operations on empty queue
- Invalid user inputs
- Application exit confirmation

## 🔄 Queue Operations Flow

1. **Create Queue** → Initialize empty queue
2. **Add Reservation** → Validate input → Add to rear → Clear inputs
3. **Remove Reservation** → Check if empty → Remove from front → Show details
4. **Print Queue** → Check if empty → Display all reservations

## 📱 Screenshots

The application provides a clean, modern interface with:
- Input fields for student number and book title
- Color-coded action buttons
- Scrollable output area
- Real-time feedback and validation
