"""
License Hash Generator
Generates secure hashes for license keys
"""

import hashlib
import json

def generate_license_hash(license_key):
    """
    Generate a secure hash for a license key
    """
    # Remove dashes and convert to uppercase
    clean_key = license_key.replace('-', '').upper()
    
    # Create a hash using SHA-256
    hash_object = hashlib.sha256(clean_key.encode())
    return hash_object.hexdigest()

def create_secure_license_file():
    """
    Create a secure license file with hashed keys
    """
    # Original license keys (keep these secret!)
    original_licenses = [
        {"name": "Alice Johnson", "license_key": "USER1-AB12-CD34-EF56"},
        {"name": "Bob Smith", "license_key": "USER2-XY78-ZT90-UV12"},
        {"name": "Charlie Brown", "license_key": "USER3-XX11-YY22-ZZ33"},
        {"name": "Diana Prince", "license_key": "USER4-AA99-BB88-CC77"},
        {"name": "Eve Wilson", "license_key": "USER5-DD66-EE55-FF44"},
    ]
    
    # Create secure license data
    secure_licenses = []
    for license_info in original_licenses:
        secure_license = {
            "name": license_info["name"],
            "license_hash": generate_license_hash(license_info["license_key"]),
            "valid": True,
            "expires": "2025-12-31"
        }
        secure_licenses.append(secure_license)
    
    # Save to file
    with open("secure_license.json", "w") as f:
        json.dump({"users": secure_licenses}, f, indent=2)
    
    print("Secure license file created: secure_license.json")
    print("\nOriginal license keys (keep these secret!):")
    for license_info in original_licenses:
        print(f"  {license_info['name']}: {license_info['license_key']}")
    
    print("\nHashed versions (safe to put on GitHub Pages):")
    for license_info in secure_licenses:
        print(f"  {license_info['name']}: {license_info['license_hash']}")

if __name__ == "__main__":
    create_secure_license_file()
