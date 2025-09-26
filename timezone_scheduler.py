#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Smart Timezone Scheduler for AICodeMirror Auto Reset
Automatically calculates local time for UTC+8 23:00

Author: LaoWang (Grumpy Tech Flow)
"""

import schedule
import time
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import sys

# Try to import our main script
try:
    from aicodemirror_auto_login import load_credentials, AICodeMirrorAutoReset
except ImportError:
    print("❌ Cannot import aicodemirror_auto_login.py")
    print("Make sure the script is in the same directory")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_local_time_for_beijing_2300():
    """
    Calculate what local time corresponds to Beijing 23:00

    Returns:
        str: Local time in HH:MM format
    """
    # Beijing timezone (UTC+8)
    beijing_tz = ZoneInfo("Asia/Shanghai")

    # Create Beijing 23:00 today
    now_beijing = datetime.now(beijing_tz)
    beijing_target = now_beijing.replace(hour=23, minute=0, second=0, microsecond=0)

    # Convert to local timezone
    local_target = beijing_target.astimezone()
    local_time_str = local_target.strftime("%H:%M")

    logger.info(f"Beijing 23:00 = Local {local_time_str} ({local_target.tzname()})")

    return local_time_str

def daily_reset_task():
    """Daily reset task with timezone logging"""
    local_time = datetime.now()
    beijing_time = datetime.now(ZoneInfo("Asia/Shanghai"))

    logger.info(f"🕙 Daily reset task triggered")
    logger.info(f"Local time: {local_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    logger.info(f"Beijing time: {beijing_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")

    username, password = load_credentials()
    if username and password:
        auto_reset = AICodeMirrorAutoReset(username, password)
        asyncio.run(auto_reset.reset_credits(test_mode=False))
    else:
        logger.error("❌ Could not load credentials")

def test_timezone_calculation():
    """Test timezone calculation"""
    print("=== Timezone Calculation Test ===")

    local_time_str = get_local_time_for_beijing_2300()
    local_now = datetime.now()
    beijing_now = datetime.now(ZoneInfo("Asia/Shanghai"))

    print(f"Current local time: {local_now.strftime('%Y-%m-%d %H:%M:%S %Z%z')}")
    print(f"Current Beijing time: {beijing_now.strftime('%Y-%m-%d %H:%M:%S %Z%z')}")
    print(f"To run at Beijing 23:00, set scheduler to local {local_time_str}")
    print()

    # Calculate time difference
    time_diff = beijing_now.utcoffset() - local_now.astimezone().utcoffset()
    hours_diff = time_diff.total_seconds() / 3600
    print(f"Time difference: Beijing is {hours_diff:+.0f} hours ahead of your local time")

def start_smart_scheduler():
    """Start scheduler with automatic timezone conversion"""
    print("LaoWang's Smart Timezone Scheduler")
    print("=================================")
    print()

    # Calculate local execution time
    local_execution_time = get_local_time_for_beijing_2300()

    # Schedule the task
    schedule.every().day.at(local_execution_time).do(daily_reset_task)

    logger.info(f"✅ Scheduler set to run daily at {local_execution_time} (local time)")
    logger.info("This corresponds to 23:00 Beijing time")
    logger.info("Press Ctrl+C to stop the scheduler")
    print()

    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")

def test_now():
    """Test the reset function immediately"""
    logger.info("🧪 Testing reset function now...")
    daily_reset_task()

if __name__ == "__main__":
    try:
        # Check if zoneinfo is available (Python 3.9+)
        from zoneinfo import ZoneInfo
    except ImportError:
        print("❌ This script requires Python 3.9+ with zoneinfo support")
        print("Alternative: install backports.zoneinfo")
        print("pip install backports.zoneinfo")
        sys.exit(1)

    if len(sys.argv) > 1:
        if sys.argv[1] == "test-time":
            test_timezone_calculation()
        elif sys.argv[1] == "test-run":
            test_now()
        elif sys.argv[1] == "schedule":
            start_smart_scheduler()
        else:
            print("Usage:")
            print("  python timezone_scheduler.py test-time    # Test timezone calculation")
            print("  python timezone_scheduler.py test-run     # Test reset function")
            print("  python timezone_scheduler.py schedule     # Start smart scheduler")
    else:
        print("Usage:")
        print("  python timezone_scheduler.py test-time    # Test timezone calculation")
        print("  python timezone_scheduler.py test-run     # Test reset function")
        print("  python timezone_scheduler.py schedule     # Start smart scheduler")
        print()
        choice = input("Test timezone calculation? (y/n): ")
        if choice.lower() == 'y':
            test_timezone_calculation()