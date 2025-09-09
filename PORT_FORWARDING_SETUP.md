# 🌐 Port Forwarding Setup Guide

## Your Public IP: `197.233.166.243`

This guide will help you set up port forwarding so your group mates can access your application from anywhere!

## 🔧 Step 1: Access Your Router

1. **Open your browser** and go to your router's admin panel
2. **Common router addresses:**
   - `192.168.1.1` (most common)
   - `192.168.0.1`
   - `192.168.8.1` (your gateway from ipconfig)
   - `10.0.0.1`

3. **Login credentials** (usually found on router sticker):
   - Username: `admin` (default)
   - Password: Check router sticker or use `admin`/`password`

## 🔧 Step 2: Find Port Forwarding Settings

Look for these sections in your router:
- **Port Forwarding**
- **Virtual Server**
- **NAT Forwarding**
- **Advanced Settings**

## 🔧 Step 3: Configure Port Forwarding

Add these **TWO** port forwarding rules:

### Rule 1: License Server (Port 5000)
- **Service Name:** License Server
- **Protocol:** TCP
- **External Port:** 5000
- **Internal IP:** 192.168.8.104 (your local IP)
- **Internal Port:** 5000
- **Status:** Enabled

### Rule 2: Monitoring Dashboard (Port 5001)
- **Service Name:** Monitoring Dashboard
- **Protocol:** TCP
- **External Port:** 5001
- **Internal IP:** 192.168.8.104 (your local IP)
- **Internal Port:** 5001
- **Status:** Enabled

## 🔧 Step 4: Configure Windows Firewall

1. **Open Windows Defender Firewall**
2. **Click "Allow an app or feature through Windows Defender Firewall"**
3. **Click "Change settings"** (admin required)
4. **Click "Allow another app..."**
5. **Browse to Python** (usually `C:\Python\python.exe` or `C:\Users\Administrator\AppData\Local\Programs\Python\python.exe`)
6. **Check both "Private" and "Public"**
7. **Click "OK"**

## 🚀 Step 5: Test Your Setup

### Start Your Services:
```bash
python start_monitoring.py
```

### Test URLs:
- **Monitoring Dashboard:** http://197.233.166.243:5001
- **License Server:** http://197.233.166.243:5000

### Test from Another Device:
1. **Use your phone's mobile data** (not WiFi)
2. **Open browser** and go to: `http://197.233.166.243:5001`
3. **If it works:** Port forwarding is successful! 🎉

## 📱 Share with Your Group

Send these URLs to your group mates:

**Monitoring Dashboard:** `http://197.233.166.243:5001`
**License Server:** `http://197.233.166.243:5000`

## 🧪 Test License Keys

Your group mates can use these license keys:
- `ALIC-AB12-CD34-EF56` (Alice Johnson)
- `BOBS-XY78-ZT90-UV12` (Bob Smith)
- `CHAR-XX11-YY22-ZZ33` (Charlie Brown)
- `DIAN-AA99-BB88-CC77` (Diana Prince)
- `EVEW-DD66-EE55-FF44` (Eve Wilson)

## ⚠️ Security Notes

1. **Temporary Setup:** Only enable port forwarding when testing
2. **Disable After Testing:** Turn off port forwarding when done
3. **Monitor Access:** Check your monitoring dashboard for unauthorized access
4. **Strong Passwords:** Use strong passwords for your router

## 🔧 Troubleshooting

### Can't Access Router:
- Try different IP addresses
- Check router manual
- Reset router to factory settings

### Port Forwarding Not Working:
- Restart router after changes
- Check Windows Firewall settings
- Verify internal IP address (192.168.8.104)

### Still Not Working:
- Some ISPs block port forwarding
- Try different ports (5002, 5003, etc.)
- Contact your ISP for help

## 🎯 Quick Test Commands

Test if ports are open:
```bash
# Test port 5000
telnet 197.233.166.243 5000

# Test port 5001
telnet 197.233.166.243 5001
```

If these commands work, your port forwarding is successful!
