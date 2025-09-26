#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configuration Template for AICodeMirror Auto Reset
Copy this file to config.py and fill in your credentials

IMPORTANT: Never commit config.py to git!
"""

# Your AICodeMirror login credentials
USERNAME = "your_email@example.com"  # Replace with your actual email
PASSWORD = "your_password"           # Replace with your actual password

# Optional: Advanced settings
LOGIN_TIMEOUT = 30          # Seconds to wait for login
MANUAL_LOGIN_TIME = 60      # Seconds to wait for manual login if auto-login fails
SCREENSHOT_KEEP_DAYS = 3    # Days to keep screenshot files
RESET_TIME = "23:00"        # Daily reset time (24-hour format)

# Browser settings
HEADLESS_MODE = False       # Set to True to run browser in background
BROWSER_TIMEOUT = 30        # Seconds to wait for page loads