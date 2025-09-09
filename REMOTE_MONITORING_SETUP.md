# Remote User Monitoring Setup Guide

## 🔍 **Complete Remote Monitoring Solution**

This system allows you to monitor **all users** who log into your app from anywhere in the world, even when they're on different computers and IP addresses.

## **How It Works**

1. **User logs in** from anywhere in the world
2. **License server** verifies their key
3. **Monitoring system** logs the attempt to a database
4. **You can see** all logins in real-time via web dashboard
5. **Email notifications** alert you to new logins

## **Setup Instructions**

### **Step 1: Start the Monitoring System**

```bash
# Start both the license server and monitoring dashboard
python start_monitoring.py
```

This will:
- Start the license server on port 5000
- Start the monitoring dashboard on port 5001
- Open the dashboard in your browser

### **Step 2: Access the Monitoring Dashboard**

Open your browser and go to: `http://localhost:5001`

You'll see:
- **Real-time login statistics**
- **Recent login attempts** (last 24 hours)
- **User information** (names, IP addresses, timestamps)
- **Success/failure status** for each attempt

### **Step 3: Deploy to Production**

For production, you need to:

1. **Deploy the license server** to a hosting platform (Render, Railway, etc.)
2. **Deploy the monitoring dashboard** to a separate server
3. **Update the monitoring URL** in the license server
4. **Set up email notifications** (optional)

## **What You Can Monitor**

### **✅ Successful Logins**
- **User name** (Alice Johnson, Bob Smith, etc.)
- **IP address** (where they logged in from)
- **Timestamp** (exact time of login)
- **License key** (hashed for security)

### **❌ Failed Attempts**
- **Invalid license keys**
- **Expired licenses**
- **Revoked licenses**
- **Suspicious activity**

### **📊 Statistics**
- **Total successful logins**
- **Unique users**
- **Activity in last 24 hours**
- **Top users by login count**

## **Email Notifications (Optional)**

Set up email notifications to get alerts when users log in:

### **1. Configure Email Settings**

Create a `.env` file:
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
NOTIFICATION_EMAIL=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
ADMIN_EMAIL=your-email@gmail.com
```

### **2. Enable Email Notifications**

Update `monitored_app.py` to include email notifications:

```python
from email_notifications import LicenseNotificationSystem

# Add this to the verify_license function
notifier = LicenseNotificationSystem()

# When login is successful
notifier.send_login_notification(user_name, ip_address, license_key)

# When login fails
notifier.send_failed_attempt_notification(ip_address, license_key, reason)
```

## **Production Deployment**

### **Option 1: Render.com (Free)**

1. **Create two repositories:**
   - `license-server` (for the license verification)
   - `license-monitor` (for the monitoring dashboard)

2. **Deploy both separately:**
   - License server: `https://your-license-server.onrender.com`
   - Monitoring dashboard: `https://your-monitor.onrender.com`

3. **Update monitoring URL:**
   ```python
   MONITORING_SERVER = "https://your-monitor.onrender.com"
   ```

### **Option 2: Railway.app**

1. **Deploy both services** to Railway
2. **Set environment variables** for database URLs
3. **Use Railway's built-in database** for monitoring

### **Option 3: VPS/Cloud Server**

1. **Rent a VPS** (DigitalOcean, AWS, etc.)
2. **Install Python and dependencies**
3. **Set up reverse proxy** (Nginx)
4. **Configure SSL certificates**
5. **Run both services** with PM2 or similar

## **Security Features**

### **🔒 Data Protection**
- **License keys are hashed** before logging
- **IP addresses are logged** for security monitoring
- **No sensitive data** is exposed in the dashboard

### **🛡️ Access Control**
- **Dashboard is password protected** (add authentication)
- **API endpoints are secured** (add API keys)
- **Database is encrypted** (use encrypted storage)

### **📊 Audit Trail**
- **All actions are logged** with timestamps
- **Failed attempts are tracked** for security
- **User activity is monitored** for anomalies

## **Monitoring Dashboard Features**

### **Real-time Statistics**
- Total successful logins
- Unique users
- Recent activity (last 24 hours)
- Top users by login count

### **Login History**
- Timestamp of each login
- IP address of the user
- User name
- Success/failure status
- Reason for failure (if applicable)

### **Security Monitoring**
- Failed login attempts
- Suspicious IP addresses
- Brute force detection
- Geographic patterns

## **Example Usage**

### **When Alice logs in from New York:**
```
✅ 2025-09-09 18:35:21 - Alice Johnson - 192.168.1.100 - Valid
```

### **When Bob tries an invalid key from London:**
```
❌ 2025-09-09 18:36:15 - Unknown - 203.0.113.1 - Invalid (not_found)
```

### **When Charlie's license expires:**
```
⏰ 2025-09-09 18:37:02 - Charlie Brown - 198.51.100.1 - Expired
```

## **Troubleshooting**

### **Common Issues**

1. **Dashboard not loading:**
   - Check if port 5001 is available
   - Verify the monitoring server is running

2. **No data in dashboard:**
   - Check if the license server is logging to the monitoring system
   - Verify the database is being created

3. **Email notifications not working:**
   - Check SMTP settings
   - Verify email credentials
   - Check firewall settings

### **Debug Mode**

Enable debug mode to see detailed logs:

```python
# In monitored_app.py
app.run(host='0.0.0.0', port=5000, debug=True)

# In admin_dashboard.py
app.run(host='0.0.0.0', port=5001, debug=True)
```

## **Advanced Features**

### **1. Geographic Tracking**
Add IP geolocation to see where users are logging in from:

```python
import requests

def get_location(ip_address):
    response = requests.get(f"http://ip-api.com/json/{ip_address}")
    data = response.json()
    return data.get('country', 'Unknown'), data.get('city', 'Unknown')
```

### **2. Real-time Notifications**
Use WebSockets for real-time updates in the dashboard:

```python
from flask_socketio import SocketIO, emit

socketio = SocketIO(app)

# Emit real-time updates
socketio.emit('new_login', {
    'user': user_name,
    'ip': ip_address,
    'timestamp': datetime.now().isoformat()
})
```

### **3. Mobile App**
Create a mobile app to monitor logins on the go:

```python
# API endpoint for mobile app
@app.route('/api/mobile/stats')
def mobile_stats():
    return jsonify(get_user_stats())
```

## **Conclusion**

This monitoring system gives you complete visibility into who is using your application, when they're using it, and from where. You can track successful logins, failed attempts, and suspicious activity in real-time.

The system is designed to be:
- **Easy to set up** (just run one script)
- **Secure** (license keys are hashed, no sensitive data exposed)
- **Scalable** (can handle thousands of users)
- **Reliable** (works even when users are on different networks)

Start with the basic setup and add advanced features as needed!
