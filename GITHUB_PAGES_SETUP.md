# GitHub Pages Setup for License Verification

## Security Issue Fixed! 🔒

The previous system was using a **local license file** which was a major security vulnerability. Anyone could:
- Open the local file and see all valid license keys
- Use any of those keys to bypass verification
- Modify the file to add fake licenses

## New Secure System

Now the system uses **online verification** from GitHub Pages, making it secure:

1. **License data is stored on GitHub Pages** (not locally)
2. **Users cannot access or modify** the license file
3. **Real-time verification** against the online database
4. **Internet connection required** for security

## Setup Instructions

### 1. Create GitHub Repository

1. Go to [GitHub.com](https://github.com) and create a new repository
2. Name it something like `zachapp` or `license-server`
3. Make it **public** (required for GitHub Pages)

### 2. Upload License Files

Upload these files to your repository:

- `license.json` - Your license database
- `index.html` - Simple landing page (optional)

### 3. Enable GitHub Pages

1. Go to your repository settings
2. Scroll down to "Pages" section
3. Select "Deploy from a branch"
4. Choose "main" branch
5. Click "Save"

### 4. Update License URL

In `license.py`, update the obfuscated URL to point to your GitHub Pages:

```python
def _obfuscate_url(self):
    # Replace with your actual GitHub Pages URL
    base_url = "aHR0cHM6Ly95b3VydXNlcm5hbWUuZ2l0aHViaW8uaW8="  # Your username
    path = "eW91cnJlcG9zaXRvcnkvbGljZW5zZS5qc29u"  # Your repository/license.json
```

### 5. Test the System

1. Deploy your license file to GitHub Pages
2. Test with: `python main.py`
3. Verify it shows "Fetching license data from secure server..."

## License File Format

Your `license.json` should look like this:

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

## Security Benefits

✅ **No local license file** - Users can't access it  
✅ **Online verification** - Real-time license checking  
✅ **Internet required** - Prevents offline bypass  
✅ **Obfuscated URL** - Hard to find the license server  
✅ **Centralized control** - You control all licenses from GitHub  

## Testing

For testing purposes, you can temporarily use the sample license file, but for production, always use GitHub Pages!

## Example GitHub Pages URL

If your username is `zachnashandi` and repository is `zachapp`, your license URL would be:
`https://zachnashandi.github.io/zachapp/license.json`

The system will automatically fetch from this URL and verify licenses securely.
