"""
Local License Cache System
Stores verified licenses locally to allow offline usage
"""

import json
import os
import hashlib
from datetime import datetime, timedelta
from PyQt5.QtWidgets import QMessageBox

class LicenseCache:
    """Manages local license verification cache"""
    
    def __init__(self, cache_file="license_cache.json"):
        self.cache_file = cache_file
        self.cache = self.load_cache()
    
    def load_cache(self):
        """Load license cache from file"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading license cache: {e}")
        return {}
    
    def save_cache(self):
        """Save license cache to file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f, indent=2)
        except Exception as e:
            print(f"Error saving license cache: {e}")
    
    def hash_license_key(self, license_key):
        """Create a hash of the license key for storage"""
        return hashlib.sha256(license_key.encode()).hexdigest()
    
    def is_license_cached(self, license_key):
        """Check if license is cached and still valid"""
        license_hash = self.hash_license_key(license_key)
        
        if license_hash not in self.cache:
            return False
        
        cached_data = self.cache[license_hash]
        
        # Check if cache is expired (7 days)
        cache_time = datetime.fromisoformat(cached_data['cached_at'])
        if datetime.now() - cache_time > timedelta(days=7):
            # Remove expired cache
            del self.cache[license_hash]
            self.save_cache()
            return False
        
        # Check if license itself is expired
        expires_date = datetime.fromisoformat(cached_data['expires'])
        if datetime.now() > expires_date:
            # Remove expired license
            del self.cache[license_hash]
            self.save_cache()
            return False
        
        return True
    
    def get_cached_license(self, license_key):
        """Get cached license data"""
        license_hash = self.hash_license_key(license_key)
        return self.cache.get(license_hash)
    
    def cache_license(self, license_key, user_name, expires):
        """Cache a verified license"""
        license_hash = self.hash_license_key(license_key)
        self.cache[license_hash] = {
            'user_name': user_name,
            'expires': expires,
            'cached_at': datetime.now().isoformat(),
            'license_key': license_key  # Store original for reference
        }
        self.save_cache()
    
    def clear_cache(self):
        """Clear all cached licenses"""
        self.cache = {}
        self.save_cache()
    
    def show_offline_mode_dialog(self, user_name, expires):
        """Show dialog indicating offline mode"""
        msg = QMessageBox()
        msg.setWindowTitle("Offline Mode")
        msg.setIcon(QMessageBox.Information)
        msg.setText(f"Welcome back, {user_name}!")
        msg.setInformativeText(
            f"Using cached license verification.\n"
            f"License valid until: {expires}\n\n"
            f"Note: You're running in offline mode. "
            f"Some features may be limited."
        )
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec_()
