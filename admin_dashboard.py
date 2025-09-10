"""
Admin Dashboard for License Verification Monitoring
Allows you to monitor remote users and their login attempts
"""

from flask import Flask, render_template_string, jsonify, request
import sqlite3
import json
from datetime import datetime, timedelta
import os
import requests

app = Flask(__name__)

# IP detection function for Heroku
def get_client_ip():
    """Get the real client IP address, handling Heroku's proxy headers"""
    if request.headers.get("X-Forwarded-For"):
        # X-Forwarded-For may contain multiple IPs (client, proxies)
        # The first one is the real client IP
        return request.headers.get("X-Forwarded-For").split(",")[0].strip()
    return request.remote_addr

def get_ip_location(ip_address):
    """Get location information for an IP address using ipapi.co (free service)"""
    try:
        # Skip private/local IPs
        if ip_address.startswith(('10.', '192.168.', '172.')) or ip_address == '127.0.0.1':
            return None, None
        
        # Use ipapi.co free service (1000 requests/day)
        response = requests.get(f"http://ipapi.co/{ip_address}/json/", timeout=5)
        if response.status_code == 200:
            data = response.json()
            country = data.get('country_name', 'Unknown')
            city = data.get('city', 'Unknown')
            return country, city
    except Exception as e:
        print(f"Error getting location for IP {ip_address}: {e}")
    
    return None, None

# Database setup
def init_database():
    """Initialize the SQLite database for storing login attempts"""
    print("Starting database initialization...")
    conn = sqlite3.connect('license_monitoring.db')
    cursor = conn.cursor()
    
    # Drop and recreate the table to ensure all columns exist
    print("Dropping existing table...")
    cursor.execute('DROP TABLE IF EXISTS login_attempts')
    
    # Create login_attempts table with all columns
    print("Creating new table with all columns...")
    cursor.execute('''
        CREATE TABLE login_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            license_key_hash TEXT NOT NULL,
            user_name TEXT,
            result TEXT NOT NULL,
            reason TEXT,
            country TEXT,
            city TEXT,
            user_agent TEXT
        )
    ''')
    
    print("Database initialized with all columns")
    
    # Verify the table structure
    cursor.execute("PRAGMA table_info(login_attempts)")
    columns = cursor.fetchall()
    print(f"Table columns: {[col[1] for col in columns]}")
    
    conn.commit()
    conn.close()
    print("Database initialization complete")

# Initialize database when the app starts
init_database()

def log_remote_login(ip_address, license_key, user_name, result, reason=None, user_agent=None, country=None, city=None):
    """Log a remote login attempt to the database"""
    conn = sqlite3.connect('license_monitoring.db')
    cursor = conn.cursor()
    
    # Check table structure before inserting
    cursor.execute("PRAGMA table_info(login_attempts)")
    columns = cursor.fetchall()
    print(f"Available columns: {[col[1] for col in columns]}")
    
    # Hash the license key for privacy
    import hashlib
    license_hash = hashlib.sha256(license_key.encode()).hexdigest()[:16]
    
    cursor.execute('''
        INSERT INTO login_attempts 
        (timestamp, ip_address, license_key_hash, user_name, result, reason, country, city, user_agent)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (datetime.now().isoformat(), ip_address, license_hash, user_name, result, reason, country, city, user_agent))
    
    conn.commit()
    conn.close()

def get_recent_logins(hours=24):
    """Get recent login attempts from the database"""
    conn = sqlite3.connect('license_monitoring.db')
    cursor = conn.cursor()
    
    cutoff_time = (datetime.now() - timedelta(hours=hours)).isoformat()
    
    # Check which columns exist in the table
    cursor.execute("PRAGMA table_info(login_attempts)")
    columns = [row[1] for row in cursor.fetchall()]
    
    # Build query based on available columns
    base_columns = ['timestamp', 'ip_address', 'user_name', 'result', 'reason']
    optional_columns = ['country', 'city', 'user_agent']
    
    select_columns = base_columns.copy()
    for col in optional_columns:
        if col in columns:
            select_columns.append(col)
        else:
            select_columns.append('NULL')  # Use NULL for missing columns
    
    query = f'''
        SELECT {', '.join(select_columns)}
        FROM login_attempts 
        WHERE timestamp > ?
        ORDER BY timestamp DESC
    '''
    
    cursor.execute(query, (cutoff_time,))
    results = cursor.fetchall()
    conn.close()
    
    return results

def get_user_stats():
    """Get statistics about user logins"""
    conn = sqlite3.connect('license_monitoring.db')
    cursor = conn.cursor()
    
    # Total successful logins
    cursor.execute('SELECT COUNT(*) FROM login_attempts WHERE result = "valid"')
    total_successful = cursor.fetchone()[0]
    
    # Unique users
    cursor.execute('SELECT COUNT(DISTINCT user_name) FROM login_attempts WHERE result = "valid"')
    unique_users = cursor.fetchone()[0]
    
    # Recent activity (last 24 hours)
    cutoff_time = (datetime.now() - timedelta(hours=24)).isoformat()
    cursor.execute('SELECT COUNT(*) FROM login_attempts WHERE timestamp > ?', (cutoff_time,))
    recent_activity = cursor.fetchone()[0]
    
    # Top users
    cursor.execute('''
        SELECT user_name, COUNT(*) as login_count
        FROM login_attempts 
        WHERE result = "valid"
        GROUP BY user_name
        ORDER BY login_count DESC
        LIMIT 10
    ''')
    top_users = cursor.fetchall()
    
    conn.close()
    
    return {
        'total_successful': total_successful,
        'unique_users': unique_users,
        'recent_activity': recent_activity,
        'top_users': top_users
    }

# HTML template for the dashboard
DASHBOARD_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>License Verification Monitor</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: #2196F3; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 20px; }
        .stat-card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .stat-number { font-size: 2em; font-weight: bold; color: #2196F3; }
        .stat-label { color: #666; margin-top: 5px; }
        .table-container { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background-color: #f8f9fa; font-weight: bold; }
        .success { color: #4CAF50; }
        .error { color: #f44336; }
        .warning { color: #ff9800; }
        .refresh-btn { background: #2196F3; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin-bottom: 20px; }
        .refresh-btn:hover { background: #1976D2; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 License Verification Monitor</h1>
            <p>Real-time monitoring of remote user logins</p>
        </div>
        
        <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Data</button>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ stats.total_successful }}</div>
                <div class="stat-label">Total Successful Logins</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.unique_users }}</div>
                <div class="stat-label">Unique Users</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ stats.recent_activity }}</div>
                <div class="stat-label">Last 24 Hours</div>
            </div>
        </div>
        
        <div class="table-container">
            <h2>📊 Recent Login Attempts (Last 24 Hours)</h2>
            <table>
                <thead>
                    <tr>
                        <th>Timestamp</th>
                        <th>IP Address</th>
                        <th>User</th>
                        <th>Result</th>
                        <th>Reason</th>
                        <th>Location</th>
                        <th>Device</th>
                    </tr>
                </thead>
                <tbody>
                    {% for login in recent_logins %}
                    <tr>
                        <td>{{ login[0] }}</td>
                        <td>{{ login[1] }}</td>
                        <td>{{ login[2] or 'Unknown' }}</td>
                        <td>
                            {% if login[3] == 'valid' %}
                                <span class="success">✅ Valid</span>
                            {% elif login[3] == 'invalid' %}
                                <span class="error">❌ Invalid</span>
                            {% elif login[3] == 'expired' %}
                                <span class="warning">⏰ Expired</span>
                            {% elif login[3] == 'revoked' %}
                                <span class="error">🚫 Revoked</span>
                            {% else %}
                                <span class="error">{{ login[3] }}</span>
                            {% endif %}
                        </td>
                        <td>{{ login[4] or '-' }}</td>
                        <td>
                            {% if login|length > 5 and login|length > 6 and login[5] and login[6] %}
                                {{ login[6] }}, {{ login[5] }}
                            {% elif login|length > 5 and login[5] %}
                                {{ login[5] }}
                            {% else %}
                                -
                            {% endif %}
                        </td>
                        <td>{{ login[7] if login|length > 7 else 'Unknown' }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        
        <div class="table-container">
            <h2>👥 Top Users</h2>
            <table>
                <thead>
                    <tr>
                        <th>User Name</th>
                        <th>Login Count</th>
                    </tr>
                </thead>
                <tbody>
                    {% for user in stats.top_users %}
                    <tr>
                        <td>{{ user[0] }}</td>
                        <td>{{ user[1] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
'''

@app.route('/')
def dashboard():
    """Main dashboard page"""
    stats = get_user_stats()
    recent_logins = get_recent_logins(24)
    return render_template_string(DASHBOARD_HTML, stats=stats, recent_logins=recent_logins)

@app.route('/api/logins')
def api_logins():
    """API endpoint to get login data as JSON"""
    stats = get_user_stats()
    recent_logins = get_recent_logins(24)
    
    return jsonify({
        'stats': stats,
        'recent_logins': [
            {
                'timestamp': login[0],
                'ip_address': login[1],
                'user_name': login[2],
                'result': login[3],
                'reason': login[4],
                'country': login[5] if len(login) > 5 else None,
                'city': login[6] if len(login) > 6 else None,
                'user_agent': login[7] if len(login) > 7 else None
            }
            for login in recent_logins
        ]
    })

@app.route('/api/log_remote_login', methods=['POST'])
def api_log_remote_login():
    """API endpoint for remote servers to log login attempts"""
    data = request.get_json()
    
    # Get user agent from request headers
    user_agent = request.headers.get('User-Agent', 'Unknown')
    
    # Use real client IP instead of the one from data
    client_ip = get_client_ip()
    
    # Get location information for the real client IP
    country, city = get_ip_location(client_ip)
    
    log_remote_login(
        ip_address=client_ip,
        license_key=data.get('license_key'),
        user_name=data.get('user_name'),
        result=data.get('result'),
        reason=data.get('reason'),
        user_agent=user_agent,
        country=country,
        city=city
    )
    
    return jsonify({'status': 'success'})

# License verification endpoints (copied from monitored_app.py)
@app.route('/verify', methods=['POST'])
def verify_license():
    """Verify a license key"""
    try:
        data = request.get_json()
        if not data or 'license_key' not in data:
            return jsonify({
                'valid': False,
                'reason': 'invalid',
                'error': 'No license key provided'
            }), 400
        
        license_key = data['license_key']
        
        # Find the license in our database
        license_info = None
        for license in licenses:
            if license['license_key'] == license_key:
                license_info = license
                break
        
        if not license_info:
            # Log failed login attempt
            try:
                client_ip = get_client_ip()
                user_agent = request.headers.get('User-Agent', 'Unknown')
                country, city = get_ip_location(client_ip)
                log_remote_login(
                    ip_address=client_ip,
                    license_key=license_key,
                    user_name='Unknown',
                    result='invalid',
                    reason='License key not found',
                    user_agent=user_agent,
                    country=country,
                    city=city
                )
            except Exception as e:
                print(f"Error logging failed login: {e}")
            
            return jsonify({
                'valid': False,
                'reason': 'invalid',
                'error': 'License key not found'
            })
        
        if not license_info['valid']:
            # Log revoked license attempt
            try:
                client_ip = get_client_ip()
                user_agent = request.headers.get('User-Agent', 'Unknown')
                country, city = get_ip_location(client_ip)
                log_remote_login(
                    ip_address=client_ip,
                    license_key=license_key,
                    user_name=license_info['name'],
                    result='revoked',
                    reason='License has been revoked',
                    user_agent=user_agent,
                    country=country,
                    city=city
                )
            except Exception as e:
                print(f"Error logging revoked license: {e}")
            
            return jsonify({
                'valid': False,
                'reason': 'revoked',
                'error': 'License has been revoked'
            })
        
        # Check if license has expired
        from datetime import datetime
        try:
            expires_date = datetime.strptime(license_info['expires'], '%Y-%m-%d').date()
            if expires_date < datetime.now().date():
                # Log expired license attempt
                try:
                    client_ip = get_client_ip()
                    user_agent = request.headers.get('User-Agent', 'Unknown')
                    country, city = get_ip_location(client_ip)
                    log_remote_login(
                        ip_address=client_ip,
                        license_key=license_key,
                        user_name=license_info['name'],
                        result='expired',
                        reason='License has expired',
                        user_agent=user_agent,
                        country=country,
                        city=city
                    )
                except Exception as e:
                    print(f"Error logging expired license: {e}")
                
                return jsonify({
                    'valid': False,
                    'reason': 'expired',
                    'error': 'License has expired'
                })
        except ValueError:
            return jsonify({
                'valid': False,
                'reason': 'invalid',
                'error': 'Invalid expiry date format'
            })
        
        # License is valid - log the successful login attempt
        try:
            # Get client IP address
            client_ip = get_client_ip()
            
            # Get user agent
            user_agent = request.headers.get('User-Agent', 'Unknown')
            
            # Get location information
            country, city = get_ip_location(client_ip)
            
            # Log the successful login
            log_remote_login(
                ip_address=client_ip,
                license_key=license_key,
                user_name=license_info['name'],
                result='valid',
                reason=None,
                user_agent=user_agent,
                country=country,
                city=city
            )
        except Exception as e:
            print(f"Error logging successful login: {e}")
        
        return jsonify({
            'valid': True,
            'user': license_info['name'],
            'expires': license_info['expires']
        })
        
    except Exception as e:
        return jsonify({
            'valid': False,
            'reason': 'error',
            'error': str(e)
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'license-monitoring-dashboard'})

# License database (copied from monitored_app.py)
licenses = [
    # Your Friends
    {"name": "Alan", "license_key": "ALAN-AB12-CD34-EF56", "valid": True, "expires": "2025-09-30"},
    {"name": "Thomas", "license_key": "THOM-XY78-ZT90-UV12", "valid": True, "expires": "2025-09-30"},
    {"name": "Heita", "license_key": "HEIT-XX11-YY22-ZZ33", "valid": True, "expires": "2025-09-30"},
    {"name": "Jerome", "license_key": "JERO-AA99-BB88-CC77", "valid": True, "expires": "2025-09-30"},
    {"name": "Tjatjitua Tjiyahura", "license_key": "TJAT-DD66-EE55-FF44", "valid": True, "expires": "2025-09-30"},
    
    # Test Users
    {"name": "Test User 1", "license_key": "TEST-GG33-HH22-II11", "valid": True, "expires": "2025-09-30"},
    {"name": "Test User 2", "license_key": "TEST-JJ00-KK99-LL88", "valid": True, "expires": "2025-09-30"},
    
    # Old test licenses (expired for testing)
    {"name": "Expired Test", "license_key": "EXPI-1234-TEST-5678", "valid": False, "expires": "2024-01-01"},
]

if __name__ == '__main__':
    init_database()
    print("Starting License Monitoring Dashboard...")
    port = int(os.environ.get('PORT', 5001))
    print(f"Dashboard available at: http://localhost:{port}")
    print(f"API endpoint: http://localhost:{port}/api/log_remote_login")
    app.run(host='0.0.0.0', port=port, debug=False)
