#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Safe Credential Setup Tool
Creates encrypted config file for AICodeMirror Auto Reset

Author: LaoWang (Grumpy Tech Flow)
"""

import json
import base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os
import getpass

SCRIPT_DIR = Path(__file__).parent

def generate_key_from_password(password: str, salt: bytes) -> bytes:
    """Generate encryption key from password"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key

def encrypt_credentials(username: str, password: str, master_password: str):
    """Encrypt and save credentials"""
    try:
        # Generate salt
        salt = os.urandom(16)

        # Generate key from master password
        key = generate_key_from_password(master_password, salt)
        fernet = Fernet(key)

        # Encrypt credentials
        credentials = {
            "username": username,
            "password": password
        }

        encrypted_data = fernet.encrypt(json.dumps(credentials).encode())

        # Save encrypted file
        config_data = {
            "salt": base64.b64encode(salt).decode(),
            "encrypted_credentials": base64.b64encode(encrypted_data).decode()
        }

        config_file = SCRIPT_DIR / 'secure_config.json'
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=2)

        print(f"✅ Credentials encrypted and saved to: {config_file}")
        print("🔐 Remember your master password - you'll need it to run the script!")

        return True

    except Exception as e:
        print(f"❌ Error encrypting credentials: {e}")
        return False

def decrypt_credentials(master_password: str):
    """Decrypt and load credentials"""
    try:
        config_file = SCRIPT_DIR / 'secure_config.json'

        if not config_file.exists():
            print(f"❌ Config file not found: {config_file}")
            return None, None

        with open(config_file, 'r') as f:
            config_data = json.load(f)

        # Decode salt and encrypted data
        salt = base64.b64decode(config_data['salt'])
        encrypted_data = base64.b64decode(config_data['encrypted_credentials'])

        # Generate key from master password
        key = generate_key_from_password(master_password, salt)
        fernet = Fernet(key)

        # Decrypt credentials
        decrypted_data = fernet.decrypt(encrypted_data)
        credentials = json.loads(decrypted_data.decode())

        return credentials['username'], credentials['password']

    except Exception as e:
        print(f"❌ Error decrypting credentials: {e}")
        print("Make sure your master password is correct!")
        return None, None

def setup_credentials():
    """Interactive credential setup"""
    print("LaoWang's Secure Credential Setup")
    print("=================================")
    print()
    print("This tool will encrypt your AICodeMirror login credentials")
    print("You'll need to remember the master password to use them")
    print()

    # Get credentials
    username = input("Enter your AICodeMirror username/email: ").strip()
    if not username:
        print("❌ Username cannot be empty")
        return False

    password = getpass.getpass("Enter your AICodeMirror password: ")
    if not password:
        print("❌ Password cannot be empty")
        return False

    # Confirm password
    password_confirm = getpass.getpass("Confirm your AICodeMirror password: ")
    if password != password_confirm:
        print("❌ Passwords don't match")
        return False

    print()
    print("Now create a master password to encrypt your credentials")
    print("⚠️  IMPORTANT: Remember this master password - you can't recover it!")
    print()

    master_password = getpass.getpass("Create master password: ")
    if len(master_password) < 8:
        print("❌ Master password must be at least 8 characters")
        return False

    master_confirm = getpass.getpass("Confirm master password: ")
    if master_password != master_confirm:
        print("❌ Master passwords don't match")
        return False

    # Encrypt and save
    return encrypt_credentials(username, password, master_password)

def test_credentials():
    """Test credential decryption"""
    print("Testing credential decryption...")
    print()

    master_password = getpass.getpass("Enter your master password: ")
    username, password = decrypt_credentials(master_password)

    if username and password:
        print(f"✅ Successfully decrypted credentials for: {username}")
        print(f"Password length: {len(password)} characters")
        return True
    else:
        print("❌ Failed to decrypt credentials")
        return False

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_credentials()
    else:
        try:
            if setup_credentials():
                print()
                print("🎉 Setup completed successfully!")
                print()
                print("Next steps:")
                print("1. Run 'python setup_credentials.py test' to verify")
                print("2. Use the main script with your encrypted credentials")
        except KeyboardInterrupt:
            print("\n❌ Setup cancelled by user")
        except ImportError:
            print("❌ Missing required package: cryptography")
            print("Install it with: pip install cryptography")