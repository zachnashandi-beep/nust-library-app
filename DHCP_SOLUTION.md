# 🔧 DHCP IP Address Problem - Solution

## The Problem
Your router uses **DHCP** (Dynamic Host Configuration Protocol), which means:
- Your IP address changes every time you reconnect to WiFi
- Old IP: `192.168.8.104` → New IP: `192.168.8.102`
- This breaks port forwarding and local network access

## 🚀 Quick Solution

### Option 1: Use the IP Fixer Script (Recommended)
```bash
python fix_dhcp_ip.py
```
This automatically updates your config with the current IP address.

### Option 2: Manual Update
1. Run `ipconfig` to get your current IP
2. Update `config.py` with the new IP address
3. Restart your monitoring system

## 🔧 Permanent Solutions

### Solution 1: Set Static IP (Best for Port Forwarding)

#### Step 1: Find Router Settings
- **Router IP:** `192.168.8.210` (your gateway)
- **Current IP:** `192.168.8.102`
- **Subnet:** `255.255.255.0`

#### Step 2: Reserve IP Address
1. **Access router** at `http://192.168.8.210`
2. **Find "DHCP Reservations"** or "Static IP"
3. **Add reservation:**
   - **MAC Address:** Your computer's MAC address
   - **IP Address:** `192.168.8.102` (or choose a fixed one like `192.168.8.100`)
   - **Description:** "License Server Computer"

#### Step 3: Set Static IP on Computer
1. **Open Network Settings**
2. **Wi-Fi Properties** → **Internet Protocol Version 4 (TCP/IPv4)**
3. **Select "Use the following IP address":**
   - **IP Address:** `192.168.8.102` (or your chosen IP)
   - **Subnet Mask:** `255.255.255.0`
   - **Default Gateway:** `192.168.8.210`
   - **DNS Server:** `192.168.8.210` (or `8.8.8.8`)

### Solution 2: Use Dynamic DNS (Advanced)
- Set up a dynamic DNS service
- Use a domain name instead of IP address
- Automatically updates when IP changes

## 🎯 For Your Group Testing

### If Using Port Forwarding:
1. **Set static IP** (Solution 1 above)
2. **Configure port forwarding** with the static IP
3. **Share public URL:** `http://197.233.166.243:5001`

### If Using Local Network Only:
1. **Run IP fixer** before each session:
   ```bash
   python fix_dhcp_ip.py
   python start_monitoring.py
   ```
2. **Share current local URL:** `http://192.168.8.102:5001`

## 🔄 Quick Commands

### Check Current IP:
```bash
ipconfig
```

### Update Config Automatically:
```bash
python fix_dhcp_ip.py
```

### Start Monitoring:
```bash
python start_monitoring.py
```

### Test from Another Device:
- **Local Network:** `http://192.168.8.102:5001`
- **Remote Access:** `http://197.233.166.243:5001` (after port forwarding)

## ⚠️ Important Notes

1. **IP Changes:** Your IP will change every time you reconnect to WiFi
2. **Port Forwarding:** Only works with static IP addresses
3. **Group Testing:** Update them with new IP each time, or use static IP
4. **Backup:** Keep the IP fixer script handy!

## 🎯 Recommended Approach

For **group testing from different locations:**
1. **Set static IP** on your computer
2. **Configure port forwarding** with static IP
3. **Use public URL** for group mates: `http://197.233.166.243:5001`

This way, your group mates can always access the same URL!

