#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AICodeMirror Auto Reset Script - With Auto Login
Uses encrypted credentials and full automation

Author: LaoWang (Grumpy Tech Flow)
"""

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from playwright.async_api import async_playwright
import schedule
import time
import getpass

# Try to import zoneinfo for smart timezone handling
try:
    from zoneinfo import ZoneInfo
    TIMEZONE_SUPPORT = True
except ImportError:
    try:
        from backports.zoneinfo import ZoneInfo
        TIMEZONE_SUPPORT = True
    except ImportError:
        TIMEZONE_SUPPORT = False
        logger = logging.getLogger(__name__)
        logger.warning("⚠️ No timezone support, using manual time calculation")

# Get script directory
SCRIPT_DIR = Path(__file__).parent

# Configure logging
log_file = SCRIPT_DIR / 'aicodemirror_reset.log'
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def load_credentials():
    """Load credentials from encrypted config file"""
    try:
        from setup_credentials import decrypt_credentials

        master_password = getpass.getpass("Enter your master password: ")
        username, password = decrypt_credentials(master_password)

        if username and password:
            logger.info(f"✅ Successfully loaded credentials for: {username}")
            return username, password
        else:
            logger.error("❌ Failed to decrypt credentials")
            return None, None
    except ImportError:
        logger.error("❌ setup_credentials.py not found")
        return None, None
    except Exception as e:
        logger.error(f"❌ Error loading credentials: {e}")
        return None, None

class AICodeMirrorAutoReset:
    def __init__(self, username, password):
        self.url = "https://www.aicodemirror.com/dashboard"
        self.login_url = "https://www.aicodemirror.com/login"
        self.username = username
        self.password = password
        self.screenshots_dir = SCRIPT_DIR / 'screenshots'
        self.screenshots_dir.mkdir(exist_ok=True)

    def cleanup_old_screenshots(self, keep_days=3):
        """Clean up screenshots older than specified days"""
        try:
            cutoff_time = datetime.now() - timedelta(days=keep_days)
            screenshot_files = list(self.screenshots_dir.glob('*.png'))
            deleted_count = 0

            for file_path in screenshot_files:
                file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_time < cutoff_time:
                    file_path.unlink()
                    deleted_count += 1

            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} old screenshot files")

        except Exception as e:
            logger.error(f"Error during screenshot cleanup: {str(e)}")

    async def auto_login(self, page):
        """Auto login to AICodeMirror"""
        try:
            logger.info("🔑 Starting auto login...")

            # Check if already logged in
            current_url = page.url
            if "dashboard" in current_url and "login" not in current_url:
                logger.info("✅ Already logged in!")
                return True

            # Navigate to login page if needed
            if "login" not in current_url:
                logger.info("Navigating to login page...")
                await page.goto(self.login_url, wait_until='networkidle', timeout=30000)

            await asyncio.sleep(3)

            # Take screenshot of login page
            login_screenshot = self.screenshots_dir / f'login_page_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            await page.screenshot(path=str(login_screenshot))

            # Find and fill username field
            username_selectors = [
                'input[type="email"]',
                'input[name="email"]',
                'input[placeholder*="邮箱"]',
                'input[placeholder*="用户名"]',
                'input[placeholder*="手机"]',
                'form input:first-of-type'
            ]

            username_field = None
            for selector in username_selectors:
                try:
                    field = page.locator(selector).first
                    if await field.is_visible(timeout=2000):
                        username_field = field
                        logger.info(f"Found username field: {selector}")
                        break
                except:
                    continue

            if not username_field:
                logger.error("❌ Cannot find username field")
                return False

            # Find password field
            password_selectors = [
                'input[type="password"]',
                'input[name="password"]',
                'input[placeholder*="密码"]'
            ]

            password_field = None
            for selector in password_selectors:
                try:
                    field = page.locator(selector).first
                    if await field.is_visible(timeout=2000):
                        password_field = field
                        logger.info(f"Found password field: {selector}")
                        break
                except:
                    continue

            if not password_field:
                logger.error("❌ Cannot find password field")
                return False

            # Fill credentials
            logger.info("Filling login credentials...")
            await username_field.fill(self.username)
            await asyncio.sleep(1)
            await password_field.fill(self.password)
            await asyncio.sleep(1)

            # Find and click login button
            login_button_selectors = [
                'button[type="submit"]',
                'button:has-text("登录")',
                'button:has-text("登 录")',
                '.btn-primary',
                'form button'
            ]

            login_button = None
            for selector in login_button_selectors:
                try:
                    button = page.locator(selector).first
                    if await button.is_visible(timeout=2000):
                        login_button = button
                        logger.info(f"Found login button: {selector}")
                        break
                except:
                    continue

            if not login_button:
                logger.error("❌ Cannot find login button")
                return False

            # Click login
            logger.info("Clicking login button...")
            await login_button.click()
            await asyncio.sleep(5)

            # Check if login successful
            current_url = page.url
            if "dashboard" in current_url or ("login" not in current_url and "aicodemirror.com" in current_url):
                logger.info("✅ Login successful!")
                success_screenshot = self.screenshots_dir / f'login_success_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(success_screenshot))
                return True
            else:
                logger.error("❌ Login failed")
                failed_screenshot = self.screenshots_dir / f'login_failed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(failed_screenshot))
                return False

        except Exception as e:
            logger.error(f"Error during auto login: {str(e)}")
            return False

    async def reset_credits(self, test_mode=True):
        """Main function to reset credits"""
        logger.info("Starting credit reset task...")
        self.cleanup_old_screenshots(keep_days=3)

        async with async_playwright() as p:
            try:
                # Launch browser
                browser = await p.chromium.launch(
                    headless=False,
                    args=['--no-sandbox', '--disable-web-security']
                )

                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )

                page = await context.new_page()

                # Visit dashboard
                logger.info(f"Opening: {self.url}")
                await page.goto(self.url, wait_until='networkidle', timeout=30000)
                await asyncio.sleep(3)

                # Auto login if needed
                login_success = await self.auto_login(page)
                if not login_success:
                    logger.error("❌ Auto login failed")
                    return False

                await asyncio.sleep(5)

                # Navigate to dashboard
                if "dashboard" not in page.url:
                    await page.goto(self.url, wait_until='networkidle')
                    await asyncio.sleep(3)

                # Handle popups
                await self._handle_popups(page)

                # Take dashboard screenshot
                dashboard_screenshot = self.screenshots_dir / f'dashboard_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(dashboard_screenshot))

                # Find reset button
                reset_button = await self._find_reset_button(page)
                if not reset_button:
                    logger.error("❌ Cannot find reset button")
                    debug_screenshot = self.screenshots_dir / f'no_button_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(debug_screenshot))
                    await asyncio.sleep(5)
                    return False

                # Check button status
                button_text = await reset_button.text_content()
                logger.info(f"Found reset button: {button_text}")

                if "0/1" in button_text or "已使用" in button_text:
                    logger.warning("⚠️ Today's reset quota used, try tomorrow!")
                    return True

                if test_mode:
                    logger.info("🧪 TEST MODE: Found button, won't click")
                    test_screenshot = self.screenshots_dir / f'test_found_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(test_screenshot))
                    await asyncio.sleep(5)
                else:
                    logger.info("🔥 PRODUCTION: Clicking reset button...")
                    await asyncio.sleep(3)
                    await reset_button.click()
                    await asyncio.sleep(3)

                    # Verify success
                    success = await self._verify_reset(page)
                    screenshot_name = f'{"success" if success else "failed"}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    result_screenshot = self.screenshots_dir / screenshot_name
                    await page.screenshot(path=str(result_screenshot))

                    if success:
                        logger.info("✅ Reset successful!")
                    else:
                        logger.error("❌ Reset may have failed")

                    await asyncio.sleep(5)

                return True

            except Exception as e:
                logger.error(f"Error: {str(e)}")
                try:
                    error_screenshot = self.screenshots_dir / f'error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(error_screenshot))
                except:
                    pass
                return False

            finally:
                try:
                    await browser.close()
                except:
                    pass

    async def _handle_popups(self, page):
        """Handle popup dialogs"""
        try:
            await asyncio.sleep(2)
            logger.info("🔍 Checking for popups...")

            # First, try specific close buttons for this popup
            specific_selectors = [
                # Try the X button in top right corner
                'div:has-text("欢迎使用 Claude Code") button',
                'div:has-text("欢迎使用 Claude Code") .close',
                '[role="dialog"] button:last-child',
                '[role="dialog"] [aria-label="Close"]',
                # Generic X button selectors
                'button:has-text("×")',
                'button:has-text("✕")',
                'button:has-text("X")',
                'button[title="关闭"]',
                'button[title="Close"]',
                '.modal-header .close',
                '.modal-header button:last-child'
            ]

            # Try specific selectors first
            popup_closed = False
            for selector in specific_selectors:
                try:
                    close_btn = page.locator(selector).first
                    if await close_btn.is_visible(timeout=2000):
                        await close_btn.click()
                        logger.info(f"✅ Closed popup with specific selector: {selector}")
                        popup_closed = True
                        await asyncio.sleep(3)
                        break
                except:
                    continue

            # If specific selectors didn't work, try generic ones
            if not popup_closed:
                generic_selectors = [
                    'button:has-text("关闭")',
                    'button:has-text("确定")',
                    'button:has-text("知道了")',
                    'button:has-text("我知道了")',
                    'button:has-text("取消")',
                    '.close',
                    '.modal-close',
                    '.dialog-close',
                    '.popup-close',
                    '[aria-label="Close"]',
                    '[aria-label="close"]',
                    '.ant-modal-close',
                    '.el-dialog__close',
                    '.layui-layer-close',
                    '[role="dialog"] button',
                    '.swal2-close',
                    '.modal .close',
                    'button[class*="close"]',
                    'div[class*="modal"] button:last-child',
                    'div[class*="dialog"] button:last-child'
                ]

                for selector in generic_selectors:
                    try:
                        close_btn = page.locator(selector).first
                        if await close_btn.is_visible(timeout=1000):
                            await close_btn.click()
                            logger.info(f"✅ Closed popup with generic selector: {selector}")
                            popup_closed = True
                            await asyncio.sleep(3)
                            break
                    except:
                        continue

            if not popup_closed:
                logger.info("ℹ️ No popups found or all popups already closed")

            # Always try ESC key (very effective for this site)
            try:
                await page.keyboard.press('Escape')
                await asyncio.sleep(2)
                logger.info("🎯 Pressed ESC to close any remaining popups")
            except:
                pass

            # Verify popup is actually closed after ESC
            await asyncio.sleep(3)  # Give more time for popup to disappear
            popup_still_visible = False
            try:
                popup_check_selectors = [
                    'div:has-text("欢迎使用 Claude Code")',
                    '[role="dialog"]:visible',
                    '.modal:visible',
                    '.popup:visible'
                ]

                for selector in popup_check_selectors:
                    try:
                        popup_element = page.locator(selector).first
                        if await popup_element.is_visible(timeout=500):  # Shorter timeout for final check
                            popup_still_visible = True
                            logger.warning(f"⚠️ Popup still visible after ESC: {selector}")
                            break
                    except:
                        continue  # Element not found or not visible - that's good

                if popup_still_visible:
                    logger.warning("⚠️ Popup still visible after all close attempts!")
                    # Take a screenshot to debug
                    popup_screenshot = self.screenshots_dir / f'popup_still_visible_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(popup_screenshot))
                    logger.info(f"📸 Screenshot saved: {popup_screenshot}")
                else:
                    logger.info("✅ Confirmed: All popups are closed (likely by ESC key)")

            except Exception as e:
                logger.info("✅ Popup verification completed (assuming closed)")
                logger.debug(f"Verification exception: {e}")

            # Try clicking any overlay that might be blocking content
            try:
                overlay_selectors = [
                    '.overlay',
                    '.modal-backdrop',
                    '.popup-backdrop',
                    '[class*="backdrop"]',
                    '[class*="overlay"]'
                ]

                for selector in overlay_selectors:
                    overlay = page.locator(selector).first
                    if await overlay.is_visible(timeout=1000):
                        await overlay.click()
                        logger.info(f"🎯 Clicked overlay: {selector}")
                        await asyncio.sleep(1)
                        break
            except:
                pass

        except Exception as e:
            logger.debug(f"Popup handling exception: {e}")

    async def _find_reset_button(self, page):
        """Find reset button"""
        try:
            selectors = [
                'button:has-text("点击重置积分至上限")',
                'button:has-text("重置积分")',
                'button:has-text("今日可用完")',
                'button:has-text("可用完")',
                'button:has-text("重置")'
            ]

            for selector in selectors:
                try:
                    button = page.locator(selector).first
                    if await button.is_visible(timeout=5000):
                        logger.info(f"Found button: {selector}")
                        return button
                except:
                    continue

            # Debug: show all buttons on page
            all_buttons = await page.locator('button').all()
            logger.info(f"Found {len(all_buttons)} buttons for debugging:")
            for i, btn in enumerate(all_buttons[:10]):
                try:
                    btn_text = await btn.text_content()
                    logger.info(f"  Button {i+1}: '{btn_text.strip()}'")
                except:
                    pass

            return None
        except Exception as e:
            logger.error(f"Error finding button: {e}")
            return None

    async def _verify_reset(self, page):
        """Verify reset success"""
        try:
            await asyncio.sleep(5)
            button = await self._find_reset_button(page)
            if button:
                button_text = await button.text_content()
                logger.info(f"After reset: {button_text}")
                return "0/1" in button_text or "已使用" in button_text
            return False
        except:
            return False

def test_with_stored_credentials():
    """Test with stored credentials"""
    logger.info("🧪 Starting test with stored credentials...")

    username, password = load_credentials()
    if not username or not password:
        return

    auto_reset = AICodeMirrorAutoReset(username, password)
    asyncio.run(auto_reset.reset_credits(test_mode=True))

def run_with_stored_credentials():
    """Run with stored credentials"""
    logger.info("🔥 Starting production run...")

    username, password = load_credentials()
    if not username or not password:
        return

    auto_reset = AICodeMirrorAutoReset(username, password)
    asyncio.run(auto_reset.reset_credits(test_mode=False))

def get_local_time_for_beijing_2300():
    """
    Calculate what local time corresponds to Beijing 23:00
    Returns: str - Local time in HH:MM format
    """
    if TIMEZONE_SUPPORT:
        try:
            # Beijing timezone (UTC+8)
            beijing_tz = ZoneInfo("Asia/Shanghai")

            # Create Beijing 23:00 today
            now_beijing = datetime.now(beijing_tz)
            beijing_target = now_beijing.replace(hour=23, minute=0, second=0, microsecond=0)

            # Convert to local timezone
            local_target = beijing_target.astimezone()
            local_time_str = local_target.strftime("%H:%M")

            logger.info(f"🌏 Beijing 23:00 = Local {local_time_str} ({local_target.tzname()})")
            return local_time_str
        except Exception as e:
            logger.warning(f"Timezone calculation failed: {e}, using fallback")

    # Fallback: Manual calculation for common timezones
    # This is a simplified approach - Beijing is UTC+8
    local_tz = datetime.now().astimezone().utcoffset()
    beijing_offset = timedelta(hours=8)

    # Calculate hour difference
    time_diff = beijing_offset - local_tz
    hours_diff = int(time_diff.total_seconds() / 3600)

    # Beijing 23:00 - time_difference = local time
    local_hour = (23 - hours_diff) % 24
    local_time_str = f"{local_hour:02d}:00"

    logger.info(f"🌏 Beijing 23:00 = Local {local_time_str} (manual calculation)")
    return local_time_str

def daily_reset_task():
    """Daily reset task for scheduler with timezone logging"""
    local_time = datetime.now()

    logger.info(f"🕙 Daily reset task triggered")
    logger.info(f"Local time: {local_time.strftime('%Y-%m-%d %H:%M:%S')}")

    if TIMEZONE_SUPPORT:
        try:
            beijing_time = datetime.now(ZoneInfo("Asia/Shanghai"))
            logger.info(f"Beijing time: {beijing_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        except:
            pass

    username, password = load_credentials()
    if username and password:
        auto_reset = AICodeMirrorAutoReset(username, password)
        asyncio.run(auto_reset.reset_credits(test_mode=False))
    else:
        logger.error("❌ Could not load credentials")

def test_timezone_calculation():
    """Test and display timezone calculation"""
    print("=== Timezone Calculation Test ===")

    local_execution_time = get_local_time_for_beijing_2300()
    local_now = datetime.now()

    print(f"Current local time: {local_now.strftime('%Y-%m-%d %H:%M:%S')}")

    if TIMEZONE_SUPPORT:
        try:
            beijing_now = datetime.now(ZoneInfo("Asia/Shanghai"))
            print(f"Current Beijing time: {beijing_now.strftime('%Y-%m-%d %H:%M:%S %Z')}")

            # Calculate time difference
            time_diff = beijing_now.utcoffset() - local_now.astimezone().utcoffset()
            hours_diff = time_diff.total_seconds() / 3600
            print(f"Time difference: Beijing is {hours_diff:+.0f} hours ahead of your local time")
        except Exception as e:
            print(f"Timezone info unavailable: {e}")

    print(f"✅ To run at Beijing 23:00, set scheduler to local {local_execution_time}")
    print()

def test_dst_detection():
    """Test DST detection mechanism"""
    print("=== DST Detection Test ===")
    print()

    # Get current calculation
    current_time = get_local_time_for_beijing_2300()
    print(f"Current calculation: Beijing 23:00 = Local {current_time}")

    # Simulate the DST drift checker
    global _initial_scheduled_time
    _initial_scheduled_time = current_time

    print(f"Simulated scheduled time: {_initial_scheduled_time}")
    print()

    # Test drift detection logic (same as in scheduler)
    def simulate_drift_checker():
        test_local_time = get_local_time_for_beijing_2300()
        print(f"Checking: Scheduled={_initial_scheduled_time}, Current={test_local_time}")

        if test_local_time != _initial_scheduled_time:
            print("⚠️ DST CHANGE DETECTED!")
            print(f"Old schedule: {_initial_scheduled_time} → New schedule: {test_local_time}")
            print("🔄 Would auto-reschedule now...")
            return True
        else:
            print("✅ No timezone drift detected - schedule remains accurate")
            return False

    # Run drift check
    drift_detected = simulate_drift_checker()

    print()
    print("🧪 Testing DST logic:")
    print("- Function checks every 6 hours for timezone changes")
    print("- Compares current calculation vs initial scheduled time")
    print("- Auto-reschedules if DST causes time shift")
    print()

    if drift_detected:
        print("🚨 DST handling would activate!")
        print("✅ Drift detection mechanism working")
    else:
        print("😎 System stable, no DST adjustment needed")
        print("✅ Current timezone settings are consistent")

    print()
    print("DST Detection Test Complete")

def smart_daily_task():
    """
    Smart daily task that recalculates timezone before execution
    This ensures DST changes are handled automatically
    """
    # Recalculate timezone right before execution
    current_local_time = get_local_time_for_beijing_2300()
    logger.info(f"🔄 Pre-execution timezone check: Beijing 23:00 = Local {current_local_time}")

    # Execute the actual reset task
    daily_reset_task()

# Global variable to track initial scheduled time
_initial_scheduled_time = None

def start_scheduler():
    """Start daily scheduler with smart timezone calculation and DST handling"""
    global _initial_scheduled_time

    print("LaoWang's Smart AICodeMirror Scheduler")
    print("====================================")
    print("🌍 With Dynamic DST Support!")

    # Calculate correct local execution time
    local_execution_time = get_local_time_for_beijing_2300()
    _initial_scheduled_time = local_execution_time

    logger.info(f"📅 Scheduler set to run daily at {local_execution_time} (local time)")
    logger.info("🕚 This corresponds to 23:00 Beijing time")
    logger.info("🔄 Will automatically handle DST changes")

    # Set up the schedule with smart task (tagged for DST management)
    schedule.every().day.at(local_execution_time).do(smart_daily_task).tag('daily')

    # Add DST drift detection with auto-rescheduling (check every 6 hours)
    def dst_drift_checker():
        global _initial_scheduled_time
        current_local_time = get_local_time_for_beijing_2300()

        if current_local_time != _initial_scheduled_time:
            logger.warning("⚠️ DST CHANGE DETECTED!")
            logger.warning(f"Old schedule: {_initial_scheduled_time} → New schedule: {current_local_time}")
            logger.info("🔄 Auto-rescheduling to maintain Beijing 23:00 target...")

            # Clear existing daily schedule
            schedule.clear('daily')

            # Reschedule with new time
            schedule.every().day.at(current_local_time).do(smart_daily_task).tag('daily')

            # Update tracking variable
            _initial_scheduled_time = current_local_time

            logger.info(f"✅ Successfully rescheduled to {current_local_time} (local time)")
            logger.info("🌍 DST adjustment complete!")

    schedule.every(6).hours.do(dst_drift_checker)

    logger.info("✅ Smart scheduler started with DST monitoring!")
    logger.info("Press Ctrl+C to stop")

    try:
        while True:
            schedule.run_pending()
            time.sleep(300)  # Check every 5 minutes (more efficient)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")

if __name__ == "__main__":
    import sys

    print("LaoWang's AICodeMirror Auto Reset - Smart Timezone Edition")
    print("========================================================")
    print("Automatically handles timezone conversion for UTC+8 23:00")
    print()

    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            test_with_stored_credentials()
        elif sys.argv[1] == "run":
            run_with_stored_credentials()
        elif sys.argv[1] == "schedule":
            start_scheduler()
        elif sys.argv[1] == "test-timezone":
            test_timezone_calculation()
        elif sys.argv[1] == "test-dst":
            test_dst_detection()
        else:
            print("Usage:")
            print("  python aicodemirror_auto_login.py test           # Test mode")
            print("  python aicodemirror_auto_login.py run            # Production mode")
            print("  python aicodemirror_auto_login.py schedule       # Start smart scheduler")
            print("  python aicodemirror_auto_login.py test-timezone  # Test timezone calculation")
            print("  python aicodemirror_auto_login.py test-dst       # Test DST detection")
    else:
        print("Usage:")
        print("  python aicodemirror_auto_login.py test           # Test mode")
        print("  python aicodemirror_auto_login.py run            # Production mode")
        print("  python aicodemirror_auto_login.py schedule       # Start smart scheduler")
        print("  python aicodemirror_auto_login.py test-timezone  # Test timezone calculation")
        print("  python aicodemirror_auto_login.py test-dst       # Test DST detection")
        print()
        print("📍 Smart timezone handling: Automatically converts Beijing 23:00 to your local time")
        print("Make sure you've run 'python setup_credentials.py' first!")
        print()

        choice = input("Test timezone calculation? (y/n): ")
        if choice.lower() == 'y':
            test_timezone_calculation()
        else:
            choice = input("Run test mode? (y/n): ")
            if choice.lower() == 'y':
                test_with_stored_credentials()