"""
Security Audit Script for License Verification System
Analyzes audit logs and provides security insights
"""

import json
import re
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import argparse

def parse_audit_log(log_file="license_audit.log"):
    """
    Parse the audit log file and extract security events
    """
    events = []
    
    try:
        with open(log_file, 'r') as f:
            for line in f:
                if "AUDIT:" in line:
                    # Extract JSON from log line
                    json_start = line.find('{')
                    if json_start != -1:
                        json_str = line[json_start:]
                        try:
                            event = json.loads(json_str)
                            events.append(event)
                        except json.JSONDecodeError:
                            continue
    except FileNotFoundError:
        print(f"Audit log file {log_file} not found")
        return []
    
    return events

def analyze_brute_force_attempts(events, time_window_hours=1):
    """
    Analyze potential brute force attempts
    """
    print("🔍 BRUTE FORCE ANALYSIS")
    print("=" * 50)
    
    # Group events by IP address
    ip_events = defaultdict(list)
    for event in events:
        ip_events[event['ip_address']].append(event)
    
    # Analyze each IP
    suspicious_ips = []
    for ip, ip_events_list in ip_events.items():
        # Count failed attempts in time window
        recent_events = []
        cutoff_time = datetime.now() - timedelta(hours=time_window_hours)
        
        for event in ip_events_list:
            event_time = datetime.fromisoformat(event['timestamp'])
            if event_time > cutoff_time:
                recent_events.append(event)
        
        failed_attempts = [e for e in recent_events if e['result'] in ['invalid', 'revoked', 'expired']]
        
        if len(failed_attempts) >= 5:  # Threshold for suspicious activity
            suspicious_ips.append({
                'ip': ip,
                'failed_attempts': len(failed_attempts),
                'time_window': f"{time_window_hours}h",
                'last_attempt': max(e['timestamp'] for e in failed_attempts)
            })
    
    if suspicious_ips:
        print(f"⚠️  Found {len(suspicious_ips)} suspicious IP addresses:")
        for ip_info in sorted(suspicious_ips, key=lambda x: x['failed_attempts'], reverse=True):
            print(f"   {ip_info['ip']}: {ip_info['failed_attempts']} failed attempts")
            print(f"   Last attempt: {ip_info['last_attempt']}")
    else:
        print("✅ No suspicious brute force activity detected")
    
    print()

def analyze_license_usage(events):
    """
    Analyze license key usage patterns
    """
    print("📊 LICENSE USAGE ANALYSIS")
    print("=" * 50)
    
    # Count by result type
    result_counts = Counter(event['result'] for event in events)
    
    print("Verification Results:")
    for result, count in result_counts.most_common():
        print(f"   {result}: {count}")
    
    # Find most frequently used license keys
    valid_events = [e for e in events if e['result'] == 'valid']
    if valid_events:
        license_usage = Counter(event['license_key_hash'] for event in valid_events)
        print(f"\nMost used license keys (hashed):")
        for license_hash, count in license_usage.most_common(5):
            print(f"   {license_hash}: {count} verifications")
    
    print()

def analyze_geographic_patterns(events):
    """
    Analyze IP address patterns (basic geographic analysis)
    """
    print("🌍 GEOGRAPHIC ANALYSIS")
    print("=" * 50)
    
    # Group by IP ranges (basic analysis)
    ip_ranges = defaultdict(int)
    for event in events:
        ip = event['ip_address']
        # Extract first 3 octets as range
        ip_parts = ip.split('.')
        if len(ip_parts) >= 3:
            ip_range = '.'.join(ip_parts[:3]) + '.x'
            ip_ranges[ip_range] += 1
    
    print("Top IP ranges:")
    for ip_range, count in sorted(ip_ranges.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"   {ip_range}: {count} requests")
    
    print()

def analyze_time_patterns(events):
    """
    Analyze temporal patterns in license verification
    """
    print("⏰ TEMPORAL ANALYSIS")
    print("=" * 50)
    
    # Group by hour of day
    hourly_counts = defaultdict(int)
    for event in events:
        event_time = datetime.fromisoformat(event['timestamp'])
        hourly_counts[event_time.hour] += 1
    
    print("Requests by hour of day:")
    for hour in sorted(hourly_counts.keys()):
        count = hourly_counts[hour]
        bar = "█" * (count // 5)  # Simple bar chart
        print(f"   {hour:02d}:00 - {count:3d} {bar}")
    
    print()

def generate_security_report(events):
    """
    Generate a comprehensive security report
    """
    print("🛡️  SECURITY AUDIT REPORT")
    print("=" * 60)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Total events analyzed: {len(events)}")
    print()
    
    if not events:
        print("No events to analyze")
        return
    
    # Run all analyses
    analyze_brute_force_attempts(events)
    analyze_license_usage(events)
    analyze_geographic_patterns(events)
    analyze_time_patterns(events)
    
    # Security recommendations
    print("💡 SECURITY RECOMMENDATIONS")
    print("=" * 50)
    
    # Check for blocked IPs
    blocked_events = [e for e in events if e['result'] == 'blocked']
    if blocked_events:
        print(f"✅ Brute force protection is working: {len(blocked_events)} blocked attempts")
    else:
        print("ℹ️  No blocked attempts found (this is normal if no brute force detected)")
    
    # Check for rate limiting
    rate_limited_events = [e for e in events if 'rate_limited' in str(e.get('reason', ''))]
    if rate_limited_events:
        print(f"✅ Rate limiting is working: {len(rate_limited_events)} rate limited requests")
    
    # Check for expired licenses
    expired_events = [e for e in events if e['result'] == 'expired']
    if expired_events:
        print(f"⚠️  {len(expired_events)} expired license attempts - consider license renewal notifications")
    
    # Check for revoked licenses
    revoked_events = [e for e in events if e['result'] == 'revoked']
    if revoked_events:
        print(f"⚠️  {len(revoked_events)} revoked license attempts - monitor for potential abuse")
    
    print("\n🔒 GENERAL SECURITY RECOMMENDATIONS:")
    print("   1. Monitor this report regularly")
    print("   2. Set up alerts for suspicious activity")
    print("   3. Consider implementing IP whitelisting for known good clients")
    print("   4. Review and rotate license keys periodically")
    print("   5. Implement additional monitoring for production environments")

def main():
    parser = argparse.ArgumentParser(description="Security Audit for License Verification System")
    parser.add_argument("--log-file", default="license_audit.log", help="Path to audit log file")
    parser.add_argument("--time-window", type=int, default=1, help="Time window for brute force analysis (hours)")
    
    args = parser.parse_args()
    
    # Parse events
    events = parse_audit_log(args.log_file)
    
    # Generate report
    generate_security_report(events)

if __name__ == "__main__":
    main()
