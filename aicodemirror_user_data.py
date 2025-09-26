#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AICodeMirror Auto Reset Script - Use Chrome User Data
Use your existing Chrome profile and login data

Author: LaoWang (Grumpy Tech Flow)
"""

import asyncio
import logging
from datetime import datetime, timedelta
from pathlib import Path
from playwright.async_api import async_playwright
import os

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

class AICodeMirrorAutoReset:
    def __init__(self):
        self.url = "https://www.aicodemirror.com/dashboard"
        self.reset_button_text = "点击重置积分至上限"
        self.screenshots_dir = SCRIPT_DIR / 'screenshots'
        self.screenshots_dir.mkdir(exist_ok=True)

    def get_chrome_user_data_dir(self):
        """Get Chrome user data directory"""
        # Common Chrome user data locations on Windows
        user_data_paths = [
            os.path.expanduser("~\\AppData\\Local\\Google\\Chrome\\User Data"),
            os.path.expanduser("~\\AppData\\Local\\Chromium\\User Data"),
            "C:\\Users\\Default\\AppData\\Local\\Google\\Chrome\\User Data"
        ]

        for path in user_data_paths:
            if os.path.exists(path):
                logger.info(f"Found Chrome user data: {path}")
                return path

        logger.warning("Chrome user data directory not found")
        return None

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
                    logger.info(f"Deleted old screenshot: {file_path.name}")

            if deleted_count > 0:
                logger.info(f"Cleanup completed, deleted {deleted_count} old screenshot files")

        except Exception as e:
            logger.error(f"Error during screenshot cleanup: {str(e)}")

    async def reset_credits(self, test_mode=True):
        """
        Reset credits using Chrome user data

        Args:
            test_mode (bool): Test mode, won't actually click button when True
        """
        logger.info("Starting credit reset task using Chrome user data...")

        # Clean up old screenshots first
        self.cleanup_old_screenshots(keep_days=3)

        # Get Chrome user data directory
        user_data_dir = self.get_chrome_user_data_dir()
        if not user_data_dir:
            logger.error("Cannot find Chrome user data directory")
            return False

        async with async_playwright() as p:
            try:
                # Launch browser with user data using persistent context
                logger.info("Launching Chrome with existing user data...")
                context = await p.chromium.launch_persistent_context(
                    user_data_dir=user_data_dir,
                    headless=False,  # Show browser for debugging
                    args=[
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-web-security',
                        '--disable-features=VizDisplayCompositor'
                    ]
                )

                page = await context.new_page()

                logger.info(f"Navigating to: {self.url}")

                # Visit dashboard page
                await page.goto(self.url, wait_until='networkidle', timeout=30000)
                await asyncio.sleep(5)

                # Take screenshot of current page for debugging
                debug_screenshot = self.screenshots_dir / f'debug_page_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(debug_screenshot))
                logger.info(f"Debug screenshot saved: {debug_screenshot}")

                # Check if we need to login
                if "login" in page.url.lower() or "登录" in await page.title():
                    logger.warning("Appears to be on login page. Need to login first!")
                    logger.info("Please login manually in the browser window, then run the script again")
                    await asyncio.sleep(10)  # Give user time to see the message
                    return False

                # Handle popup dialogs
                await self._handle_popup_dialogs(page)

                # Find reset button
                reset_button = await self._find_reset_button(page)

                if not reset_button:
                    logger.error("Cannot find reset credits button!")
                    logger.info("Possible reasons:")
                    logger.info("1. Today's reset quota has been used")
                    logger.info("2. Not logged in properly")
                    logger.info("3. Page structure has changed")

                    # Take another screenshot for debugging
                    error_screenshot = self.screenshots_dir / f'error_no_button_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(error_screenshot))
                    logger.info(f"Error screenshot saved: {error_screenshot}")

                    # Wait so user can see the page
                    await asyncio.sleep(5)
                    return False

                # Check button status
                button_text = await reset_button.text_content()
                logger.info(f"Found button: {button_text}")

                if "0/1" in button_text or "已使用" in button_text:
                    logger.warning("Today's reset quota has been used, try tomorrow!")
                    return True  # Not an error, just already used

                if test_mode:
                    logger.info("🧪 TEST MODE: Found reset button, but won't actually click")
                    logger.info("🧪 Button text: " + button_text)
                    logger.info("🧪 To run for real, change test_mode to False")

                    # Screenshot current state
                    screenshot_path = self.screenshots_dir / f'test_found_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(screenshot_path))
                    logger.info(f"Screenshot saved: {screenshot_path}")

                    # Wait so user can see the result
                    await asyncio.sleep(5)

                else:
                    # Production mode: actually click the button
                    logger.info("🔥 PRODUCTION MODE: Clicking reset button...")
                    await reset_button.click()
                    await asyncio.sleep(3)

                    # Verify if successful
                    success = await self._verify_reset_success(page)
                    if success:
                        logger.info("✅ Credits reset successfully!")
                        screenshot_name = f'success_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    else:
                        logger.error("❌ Credits reset may have failed")
                        screenshot_name = f'failed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'

                    # Screenshot result
                    screenshot_path = self.screenshots_dir / screenshot_name
                    await page.screenshot(path=str(screenshot_path))
                    logger.info(f"Result screenshot saved: {screenshot_path}")

                    # Wait so user can see the result
                    await asyncio.sleep(5)

                return True

            except Exception as e:
                logger.error(f"Error during execution: {str(e)}")
                try:
                    error_screenshot = self.screenshots_dir / f'error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(error_screenshot))
                    logger.info(f"Error screenshot saved: {error_screenshot}")
                except:
                    pass
                return False

            finally:
                try:
                    await context.close()
                except:
                    pass

    async def _handle_popup_dialogs(self, page):
        """Handle popup dialogs that may appear"""
        try:
            await asyncio.sleep(2)

            # Try to find and close various popups
            close_selectors = [
                'button:has-text("关闭")',
                'button:has-text("确定")',
                'button:has-text("知道了")',
                'button:has-text("我知道了")',
                '.close',
                '.modal-close',
                '[aria-label="Close"]',
                '[role="dialog"] button',
                '.ant-modal-close',
                '.el-dialog__close'
            ]

            for selector in close_selectors:
                try:
                    close_btn = page.locator(selector).first
                    if await close_btn.is_visible(timeout=1000):
                        await close_btn.click()
                        logger.info(f"Closed popup: {selector}")
                        await asyncio.sleep(1)
                        break
                except:
                    continue

            # Try ESC key if there's an overlay
            try:
                await page.keyboard.press('Escape')
                await asyncio.sleep(1)
            except:
                pass

        except Exception as e:
            logger.debug(f"Exception during popup handling (ignorable): {e}")

    async def _find_reset_button(self, page):
        """Find the reset credits button"""
        try:
            selectors = [
                f'button:has-text("{self.reset_button_text}")',
                'button:has-text("重置积分")',
                'button:has-text("重置")',
                'button:has-text("点击重置")'
            ]

            for selector in selectors:
                try:
                    button = page.locator(selector).first
                    if await button.is_visible(timeout=5000):
                        logger.info(f"Found button with selector: {selector}")
                        return button
                except:
                    continue

            return None

        except Exception as e:
            logger.error(f"Error finding reset button: {e}")
            return None

    async def _verify_reset_success(self, page):
        """Verify if reset was successful"""
        try:
            await asyncio.sleep(5)  # Wait for page update

            button = await self._find_reset_button(page)
            if button:
                button_text = await button.text_content()
                logger.info(f"Button text after reset: {button_text}")
                if "0/1" in button_text or "已使用" in button_text or "不可用" in button_text:
                    return True

            return False

        except:
            return False

def test_now():
    """Test immediately"""
    logger.info("🧪 Test mode with Chrome user data...")
    auto_reset = AICodeMirrorAutoReset()
    asyncio.run(auto_reset.reset_credits(test_mode=True))

def run_production():
    """Run in production mode"""
    logger.info("🔥 Production mode with Chrome user data...")
    auto_reset = AICodeMirrorAutoReset()
    asyncio.run(auto_reset.reset_credits(test_mode=False))

if __name__ == "__main__":
    import sys

    print("LaoWang's AICodeMirror Auto Reset - Chrome User Data Version")
    print("==========================================================")
    print("This version uses your existing Chrome profile and login data")
    print()

    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_now()
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        run_production()
    else:
        print("Usage:")
        print("  python aicodemirror_user_data.py test    # Test mode (won't click)")
        print("  python aicodemirror_user_data.py run     # Production mode (will click)")
        print()
        choice = input("Run test mode now? (y/n): ")
        if choice.lower() == 'y':
            test_now()