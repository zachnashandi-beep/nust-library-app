# 🌐 Remote Testing Setup Guide

## For Testing with Group Mates from Different Locations

### Option 1: Using ngrok (Easiest - Recommended)

#### Step 1: Install ngrok
1. Go to https://ngrok.com/download
2. Download ngrok for Windows
3. Extract the `ngrok.exe` file to your project folder
4. Sign up for a free account at https://ngrok.com
5. Get your authtoken from the dashboard
6. Run: `ngrok authtoken YOUR_TOKEN`

#### Step 2: Run Remote Monitoring
```bash
python start_remote_monitoring.py
```

This will:
- Start your license server and monitoring dashboard
- Create public URLs using ngrok
- Display URLs that your group mates can access from anywhere

#### Step 3: Share URLs with Group
The script will show you URLs like:
- **Monitoring Dashboard:** `https://monitoring-license-monitor.ngrok.io`
- **License Server:** `https://license-license-monitor.ngrok.io`

Share these URLs with your group mates!

### Option 2: Deploy to Cloud (More Permanent)

#### Using Heroku (Free)
1. Install Heroku CLI
2. Create `Procfile`:
   ```
   web: python admin_dashboard.py
   ```
3. Deploy:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   heroku create your-app-name
   git push heroku main
   ```

#### Using Railway
1. Go to https://railway.app
2. Connect your GitHub repository
3. Deploy automatically

### Option 3: Use Your Computer as Server (Advanced)

#### Port Forwarding Setup
1. Find your router's admin panel (usually 192.168.1.1)
2. Set up port forwarding for ports 5000 and 5001
3. Find your public IP at https://whatismyipaddress.com
4. Update `config.py` with your public IP

## 🧪 Testing License Keys

Your group mates can use these license keys:
- `ALIC-AB12-CD34-EF56` (Alice Johnson)
- `BOBS-XY78-ZT90-UV12` (Bob Smith)
- `CHAR-XX11-YY22-ZZ33` (Charlie Brown)
- `DIAN-AA99-BB88-CC77` (Diana Prince)
- `EVEW-DD66-EE55-FF44` (Eve Wilson)

## 📱 How Group Mates Test

1. **Access Monitoring Dashboard:** Open the monitoring URL in their browser
2. **Use License Keys:** They can test with any of the provided license keys
3. **See Real-time Updates:** You'll see their login attempts in the dashboard

## 🔧 Troubleshooting

### ngrok Issues
- Make sure ngrok is in your PATH or in the project folder
- Check if your authtoken is set correctly
- Free ngrok URLs change every time you restart

### Firewall Issues
- Windows may ask to allow Python through firewall
- Click "Allow" when prompted

### Network Issues
- Make sure your internet connection is stable
- Check if your ISP blocks certain ports

