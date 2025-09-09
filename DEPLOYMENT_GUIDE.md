# Flask License Server Deployment Guide

## Overview

This guide explains how to deploy the Flask license verification server to production hosting platforms.

## Security Features

✅ **No exposed license data** - Server only returns yes/no responses  
✅ **Server-side validation** - All verification happens on the server  
✅ **Secure API** - Only POST /verify endpoint exposes functionality  
✅ **Logging** - All verification attempts are logged  
✅ **Error handling** - Proper error responses without exposing internals  

## Local Development

### 1. Start the Flask Server

```bash
# Install dependencies
pip install -r requirements_server.txt

# Start the server
python app.py
```

The server will run on `http://localhost:5000`

### 2. Test the Server

```bash
# Test health endpoint
curl http://localhost:5000/health

# Test license verification
curl -X POST http://localhost:5000/verify \
  -H "Content-Type: application/json" \
  -d '{"license_key": "USER1-AB12-CD34-EF56"}'
```

### 3. Test PyQt5 Client

```bash
# Run the PyQt5 application
python main.py
```

## Production Deployment

### Option 1: Render (Recommended)

1. **Create account** at [render.com](https://render.com)
2. **Connect GitHub** repository
3. **Create new Web Service**
4. **Configure settings**:
   - Build Command: `pip install -r requirements_server.txt`
   - Start Command: `python app.py`
   - Environment: Python 3
5. **Deploy**

### Option 2: Railway

1. **Create account** at [railway.app](https://railway.app)
2. **Connect GitHub** repository
3. **Deploy from GitHub**
4. **Set environment variables** if needed

### Option 3: PythonAnywhere

1. **Create account** at [pythonanywhere.com](https://pythonanywhere.com)
2. **Upload files** via web interface
3. **Create new web app**
4. **Configure WSGI** file
5. **Reload** the application

## Production Configuration

### Environment Variables

Set these in your hosting platform:

```bash
FLASK_ENV=production
FLASK_DEBUG=False
PORT=5000
```

### Security Enhancements

For production, consider adding:

1. **HTTPS/SSL** - Use SSL certificates
2. **Rate Limiting** - Prevent brute force attacks
3. **Authentication** - API key authentication
4. **Database** - Move from in-memory to database
5. **Monitoring** - Add application monitoring

### Database Migration

To use a database instead of in-memory storage:

```python
# Example with SQLite
import sqlite3

def init_database():
    conn = sqlite3.connect('licenses.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS licenses (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            license_key TEXT UNIQUE NOT NULL,
            valid BOOLEAN NOT NULL,
            expires DATE NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
```

## Client Configuration

### Update Server URL

In `license_client.py`, update the server URL:

```python
# For production
def verify_license_before_startup(app, main_window_class, 
                                server_url="https://your-app.onrender.com", 
                                *args, **kwargs):
```

### Error Handling

The client handles these scenarios:

- **Server offline** - Shows connection error
- **Invalid license** - Shows invalid key message
- **Expired license** - Shows expiration message
- **Revoked license** - Shows deactivation message
- **Network timeout** - Shows timeout message

## Testing

### Test License Keys

Use these test keys with the deployed server:

- `USER1-AB12-CD34-EF56` - Valid (Alice Johnson)
- `USER2-XY78-ZT90-UV12` - Valid (Bob Smith)
- `USER3-XX11-YY22-ZZ33` - Valid (Charlie Brown)
- `USER4-AA99-BB88-CC77` - Valid (Diana Prince)
- `USER5-DD66-EE55-FF44` - Valid (Eve Wilson)
- `USER6-GG33-HH22-II11` - Revoked (Frank Miller)
- `USER7-JJ00-KK99-LL88` - Expired (Grace Lee)

### API Endpoints

- `GET /` - Service information
- `GET /health` - Health check
- `POST /verify` - License verification

## Monitoring

### Server Logs

The server logs all verification attempts:

```
INFO: License verification request for key: USER1-AB12-CD34-EF56
INFO: License key valid for user: Alice Johnson
WARNING: License key not found: INVALID-KEY
WARNING: License key expired: USER7-JJ00-KK99-LL88
```

### Health Monitoring

Use the `/health` endpoint for monitoring:

```bash
curl https://your-app.onrender.com/health
```

## Security Best Practices

1. **Never expose license data** in API responses
2. **Use HTTPS** in production
3. **Implement rate limiting** to prevent abuse
4. **Log all attempts** for security monitoring
5. **Regular security audits** of the codebase
6. **Keep dependencies updated**

## Troubleshooting

### Common Issues

1. **Server not starting** - Check Python version and dependencies
2. **Client can't connect** - Verify server URL and firewall settings
3. **License verification failing** - Check server logs and license data
4. **Timeout errors** - Increase timeout values or check network

### Debug Mode

Enable debug mode for development:

```python
app.run(host='0.0.0.0', port=5000, debug=True)
```

## Support

For issues with deployment or configuration, check:

1. **Server logs** for error messages
2. **Health endpoint** for server status
3. **Network connectivity** between client and server
4. **License data format** in the server code
