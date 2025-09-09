"""
Email notification system for license verification
Sends you an email when someone successfully logs in
"""

import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

class LicenseNotificationSystem:
    def __init__(self):
        # Email configuration (set these as environment variables)
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email = os.getenv('NOTIFICATION_EMAIL', 'your-email@gmail.com')
        self.password = os.getenv('EMAIL_PASSWORD', 'your-app-password')
        self.admin_email = os.getenv('ADMIN_EMAIL', 'your-email@gmail.com')
    
    def send_login_notification(self, user_name, ip_address, license_key):
        """Send email notification when someone logs in"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = self.admin_email
            msg['Subject'] = f"🔐 License Login: {user_name}"
            
            # Create email body
            body = f"""
            <h2>🔐 License Verification Login</h2>
            <p><strong>User:</strong> {user_name}</p>
            <p><strong>IP Address:</strong> {ip_address}</p>
            <p><strong>License Key:</strong> {license_key[:8]}...{license_key[-4:]}</p>
            <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            
            <hr>
            <p><em>This is an automated notification from your License Verification System.</em></p>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            text = msg.as_string()
            server.sendmail(self.email, self.admin_email, text)
            server.quit()
            
            print(f"✅ Email notification sent for {user_name}")
            
        except Exception as e:
            print(f"❌ Error sending email notification: {e}")
    
    def send_failed_attempt_notification(self, ip_address, license_key, reason):
        """Send email notification for failed login attempts"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = self.admin_email
            msg['Subject'] = f"⚠️ Failed License Attempt: {reason}"
            
            body = f"""
            <h2>⚠️ Failed License Verification Attempt</h2>
            <p><strong>IP Address:</strong> {ip_address}</p>
            <p><strong>License Key:</strong> {license_key[:8]}...{license_key[-4:]}</p>
            <p><strong>Reason:</strong> {reason}</p>
            <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            
            <hr>
            <p><em>This could be a security concern. Monitor this IP address.</em></p>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            text = msg.as_string()
            server.sendmail(self.email, self.admin_email, text)
            server.quit()
            
            print(f"⚠️ Failed attempt notification sent for {ip_address}")
            
        except Exception as e:
            print(f"❌ Error sending failed attempt notification: {e}")

# Example usage
if __name__ == "__main__":
    # Test the notification system
    notifier = LicenseNotificationSystem()
    
    # Test successful login notification
    notifier.send_login_notification(
        user_name="Alice Johnson",
        ip_address="192.168.1.100",
        license_key="ALIC-AB12-CD34-EF56"
    )
    
    # Test failed attempt notification
    notifier.send_failed_attempt_notification(
        ip_address="192.168.1.101",
        license_key="INVALID-KEY-12345",
        reason="invalid_license_key"
    )
