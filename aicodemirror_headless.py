#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AICodeMirror Auto Reset Script - Pure Headless Version
Simplified for VPS deployment without Xvfb

Author: LaoWang (Grumpy Tech Flow)
"""

import asyncio
import logging
from datetime import datetime, timedelta
from pathlib import Path
from playwright.async_api import async_playwright
import schedule
import time
import getpass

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
                return True
            else:
                logger.error("❌ Login failed")
                return False

        except Exception as e:
            logger.error(f"Error during auto login: {str(e)}")
            return False

    async def reset_credits(self, test_mode=True):
        """Main function to reset credits - Pure headless version"""
        logger.info("Starting credit reset task (headless mode)...")
        self.cleanup_old_screenshots(keep_days=3)

        async with async_playwright() as p:
            try:
                # Launch browser in pure headless mode
                browser = await p.chromium.launch(
                    headless=True,  # Pure headless - no display needed
                    args=[
                        '--no-sandbox',
                        '--disable-web-security',
                        '--disable-dev-shm-usage',
                        '--disable-gpu',
                        '--disable-extensions',
                        '--disable-background-timer-throttling',
                        '--disable-backgrounding-occluded-windows',
                        '--disable-renderer-backgrounding',
                        '--disable-features=TranslateUI',
                        '--disable-blink-features=AutomationControlled'
                    ]
                )

                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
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

                # Handle popups with ESC (most effective)
                logger.info("🎯 Pressing ESC to close any popups...")
                await page.keyboard.press('Escape')
                await asyncio.sleep(3)

                # Take dashboard screenshot
                dashboard_screenshot = self.screenshots_dir / f'dashboard_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(dashboard_screenshot))

                # Find reset button
                reset_button = await self._find_reset_button(page)
                if not reset_button:
                    logger.error("❌ Cannot find reset button")
                    debug_screenshot = self.screenshots_dir / f'no_button_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(debug_screenshot))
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

def test_headless():
    """Test with headless mode"""
    logger.info("🧪 Starting headless test...")

    username, password = load_credentials()
    if not username or not password:
        return

    auto_reset = AICodeMirrorAutoReset(username, password)
    asyncio.run(auto_reset.reset_credits(test_mode=True))

def run_headless():
    """Run with headless mode"""
    logger.info("🔥 Starting headless production run...")

    username, password = load_credentials()
    if not username or not password:
        return

    auto_reset = AICodeMirrorAutoReset(username, password)
    asyncio.run(auto_reset.reset_credits(test_mode=False))

if __name__ == "__main__":
    import sys

    print("LaoWang's AICodeMirror Auto Reset - Pure Headless Version")
    print("=======================================================")
    print("Optimized for VPS deployment without X11/Xvfb")
    print()

    if len(sys.argv) > 1:
        if sys.argv[1] == "test":
            test_headless()
        elif sys.argv[1] == "run":
            run_headless()
        else:
            print("Usage:")
            print("  python aicodemirror_headless.py test    # Test mode")
            print("  python aicodemirror_headless.py run     # Production mode")
    else:
        print("Usage:")
        print("  python aicodemirror_headless.py test    # Test mode")
        print("  python aicodemirror_headless.py run     # Production mode")
        print()
        choice = input("Run test mode now? (y/n): ")
        if choice.lower() == 'y':
            test_headless()