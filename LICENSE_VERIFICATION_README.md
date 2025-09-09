# License Verification System for PyQt5 Applications

A comprehensive license verification system that integrates with PyQt5 applications to enforce online license validation through GitHub Pages.

## Features

- **Online License Verification**: Requires internet connection to validate licenses
- **GitHub Pages Integration**: Fetches license data from a remote JSON file
- **Multiple User Support**: Supports multiple users with unique four-part license keys
- **Professional UI**: Clean, modern license input dialog with progress indicators
- **Thread-Based Verification**: Non-blocking license verification using QThread
- **Comprehensive Error Handling**: Handles network failures, invalid keys, and expired licenses
- **Obfuscated URLs**: GitHub Pages URL is base64 encoded to prevent casual discovery
- **Easy Integration**: Simple integration with existing PyQt5 applications

## Files Structure

```
├── license.py                    # Main license verification module
├── main_with_license.py          # Your app with integrated license verification
├── main.py                       # Original app without license verification
├── sample_license.json           # Sample license file for testing
├── test_license.py              # Test script for license verification
└── LICENSE_VERIFICATION_README.md # This documentation
```

## License File Format

The license verification system expects a JSON file with the following structure:

```json
{
  "users": [
    {
      "name": "Alice Johnson",
      "license_key": "USER1-AB12-CD34-EF56",
      "valid": true,
      "expires": "2025-12-31"
    },
    {
      "name": "Bob Smith", 
      "license_key": "USER2-XY78-ZT90-UV12",
      "valid": true,
      "expires": "2025-12-31"
    }
  ]
}
```

### License Key Format
- **Format**: `XXXX-XXXX-XXXX-XXXX`
- **Characters**: Alphanumeric only
- **Length**: 4 groups of 4 characters each, separated by dashes

## Integration Guide

### 1. Basic Integration

To integrate license verification with your existing PyQt5 application:

```python
from PyQt5.QtWidgets import QApplication
from license import verify_license_before_startup
import sys

def main():
    app = QApplication(sys.argv)
    
    # Your main window class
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
    main()
```

### 2. Advanced Integration

For more control over the verification process:

```python
from license import LicenseManager, show_license_dialog

def custom_verification():
    # Show license dialog
    license_key = show_license_dialog()
    if not license_key:
        return False
    
    # Create license manager
    license_manager = LicenseManager()
    
    # Custom verification callback
    def on_verification_complete(success):
        if success:
            print("License verified successfully!")
            # Launch your main application
        else:
            print("License verification failed!")
            # Handle failure
    
    # Start verification
    license_manager.verify_license(license_key, on_verification_complete)
    return True
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install PyQt5 requests
```

### 2. Deploy License File

1. Create a GitHub repository
2. Enable GitHub Pages in repository settings
3. Upload your `license.json` file to the repository
4. The URL will be: `https://yourusername.github.io/yourrepository/license.json`

### 3. Update License URL

In `license.py`, update the obfuscated URL in the `_obfuscate_url()` method:

```python
def _obfuscate_url(self):
    # Replace with your actual GitHub Pages URL
    base_url = "aHR0cHM6Ly95b3VydXNlcm5hbWUuZ2l0aHViaW8uaW8="  # Your base URL
    path = "eW91cnJlcG9zaXRvcnkvbGljZW5zZS5qc29u"  # Your path
    # ... rest of the method
```

### 4. Test the System

```bash
python test_license.py
```

## Error Handling

The system handles various error conditions:

### Network Errors
- **No Internet Connection**: Shows error message and exits
- **Network Timeout**: Shows error message and exits
- **Server Unavailable**: Shows error message and exits

### License Errors
- **Invalid License Key**: Shows error message and exits
- **Expired License**: Shows error message with expiration date
- **Deactivated License**: Shows error message and exits
- **Invalid License Format**: Shows format error message

### Application Errors
- **JSON Parsing Error**: Shows error message and exits
- **Unexpected Errors**: Shows generic error message and exits

## Security Features

### URL Obfuscation
The GitHub Pages URL is base64 encoded to make it less visible to casual users:

```python
def _obfuscate_url(self):
    base_url = "aHR0cHM6Ly96YWNobmFzaGFuZGktYmVlcC5naXRodWIuaW8="
    path = "emFjaGFwcC9saWNlbnNlLmpzb24="
    # Decoded at runtime
```

### Input Validation
- License key format validation (XXXX-XXXX-XXXX-XXXX)
- Alphanumeric character validation
- Length validation

### Network Security
- HTTPS-only connections
- Request timeout handling
- Error response handling

## Customization

### Styling the License Dialog

The license dialog can be customized by modifying the `show_license_dialog()` function in `license.py`:

```python
def show_license_dialog():
    dialog = QDialog()
    dialog.setWindowTitle("Your Custom Title")
    dialog.setFixedSize(500, 250)  # Custom size
    
    # Custom styling
    title.setStyleSheet("font-size: 20px; color: #yourcolor;")
    # ... more customizations
```

### Adding Machine Binding

To add machine binding (tying licenses to specific computers):

```python
import hashlib
import platform

def get_machine_id():
    """Get unique machine identifier"""
    machine_info = f"{platform.node()}{platform.system()}{platform.processor()}"
    return hashlib.md5(machine_info.encode()).hexdigest()

def verify_machine_binding(license_data, user):
    """Verify license is bound to this machine"""
    machine_id = get_machine_id()
    return user.get('machine_id') == machine_id
```

## Testing

### Test License Keys

Use these test license keys with the sample license file:

- `USER1-AB12-CD34-EF56` - Valid license (Alice Johnson)
- `USER2-XY78-ZT90-UV12` - Valid license (Bob Smith)
- `USER3-XX11-YY22-ZZ33` - Valid license (Charlie Brown)
- `USER4-AA99-BB88-CC77` - Valid license (Diana Prince)
- `USER5-DD66-EE55-FF44` - Valid license (Eve Wilson)
- `USER6-GG33-HH22-II11` - Invalid license (deactivated)
- `USER7-JJ00-KK99-LL88` - Expired license

### Running Tests

```bash
# Test license verification only
python test_license.py

# Test full application with license verification
python main_with_license.py
```

## Troubleshooting

### Common Issues

1. **"No internet connection detected"**
   - Check your internet connection
   - Verify firewall settings
   - Try accessing the license URL in a browser

2. **"Failed to fetch license information"**
   - Check if the GitHub Pages URL is correct
   - Verify the license.json file is accessible
   - Check if the JSON file is valid

3. **"Invalid license key format"**
   - Ensure the license key follows the XXXX-XXXX-XXXX-XXXX format
   - Check for typos in the license key
   - Verify the license key exists in the license file

4. **"License expired"**
   - Check the expiration date in the license file
   - Update the license file with a new expiration date
   - Contact the license provider for renewal

### Debug Mode

To enable debug output, modify the license verification methods to print more information:

```python
def _fetch_license_data(self):
    try:
        print(f"Fetching license from: {self.obfuscated_url}")
        response = requests.get(self.obfuscated_url, timeout=10)
        print(f"Response status: {response.status_code}")
        # ... rest of the method
```

## License

This license verification system is provided as-is for educational and commercial use. Modify and distribute according to your needs.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the error messages carefully
3. Test with the provided sample license file
4. Verify your GitHub Pages setup

## Future Enhancements

- **Offline License Support**: Cache valid licenses for offline use
- **License Renewal**: Built-in license renewal system
- **Usage Tracking**: Track license usage and statistics
- **Multi-App Support**: Support for multiple applications with one license
- **Hardware Binding**: Advanced machine binding with hardware fingerprinting
