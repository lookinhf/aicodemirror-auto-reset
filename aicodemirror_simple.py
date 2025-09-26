#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AICodeMirror Auto Reset Script - Simple Version
Just open browser and let you handle login manually

Author: LaoWang (Grumpy Tech Flow)
"""

import asyncio
import logging
from datetime import datetime, timedelta
from pathlib import Path
from playwright.async_api import async_playwright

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

    async def reset_credits(self, test_mode=True, manual_login_time=30):
        """
        Reset credits with manual login option

        Args:
            test_mode (bool): Test mode, won't actually click button when True
            manual_login_time (int): Seconds to wait for manual login
        """
        logger.info("Starting credit reset task...")
        logger.info(f"Manual login time: {manual_login_time} seconds")

        # Clean up old screenshots first
        self.cleanup_old_screenshots(keep_days=3)

        async with async_playwright() as p:
            try:
                # Launch fresh browser
                logger.info("Launching new Chrome browser...")
                browser = await p.chromium.launch(
                    headless=False,  # Show browser for manual login
                    args=[
                        '--no-sandbox',
                        '--disable-web-security'
                    ]
                )

                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )

                page = await context.new_page()
                logger.info(f"Opening website: {self.url}")

                # Visit dashboard page
                await page.goto(self.url, wait_until='networkidle', timeout=30000)
                await asyncio.sleep(3)

                # Take initial screenshot
                initial_screenshot = self.screenshots_dir / f'initial_page_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(initial_screenshot))
                logger.info(f"Initial screenshot saved: {initial_screenshot}")

                # Check if login is needed
                current_url = page.url
                page_title = await page.title()

                if "login" in current_url.lower() or "登录" in page_title.lower():
                    logger.info("🔑 Login page detected!")
                    logger.info(f"Current URL: {current_url}")
                    logger.info(f"Page title: {page_title}")
                    logger.info(f"Please login manually in the browser window within {manual_login_time} seconds...")

                    # Wait for manual login
                    for i in range(manual_login_time):
                        await asyncio.sleep(1)
                        current_url = page.url
                        if "dashboard" in current_url.lower() or "aicodemirror.com" in current_url.lower():
                            if "login" not in current_url.lower():
                                logger.info("✅ Login successful! Continuing...")
                                break
                        if i % 10 == 0:  # Log every 10 seconds
                            logger.info(f"Still waiting for login... {manual_login_time - i} seconds left")

                    # Check if login was successful
                    final_url = page.url
                    if "login" in final_url.lower():
                        logger.error("❌ Login timeout or failed")
                        return False
                    else:
                        logger.info("✅ Successfully logged in!")

                # Now we should be on dashboard, wait a bit more
                await asyncio.sleep(5)

                # Handle popup dialogs
                await self._handle_popup_dialogs(page)

                # Take screenshot after login
                logged_in_screenshot = self.screenshots_dir / f'after_login_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                await page.screenshot(path=str(logged_in_screenshot))
                logger.info(f"After login screenshot: {logged_in_screenshot}")

                # Find reset button
                reset_button = await self._find_reset_button(page)

                if not reset_button:
                    logger.error("Cannot find reset credits button!")
                    logger.info("Possible reasons:")
                    logger.info("1. Today's reset quota has been used")
                    logger.info("2. Still not logged in properly")
                    logger.info("3. Page structure has changed")

                    # Take debugging screenshot
                    debug_screenshot = self.screenshots_dir / f'debug_no_button_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(debug_screenshot))
                    logger.info(f"Debug screenshot: {debug_screenshot}")

                    # Wait so user can check manually
                    logger.info("Browser will stay open for 10 seconds for manual inspection...")
                    await asyncio.sleep(10)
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
                    test_screenshot = self.screenshots_dir / f'test_button_found_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(test_screenshot))
                    logger.info(f"Test screenshot: {test_screenshot}")

                    # Wait so user can see the result
                    logger.info("Browser will stay open for 10 seconds for manual inspection...")
                    await asyncio.sleep(10)

                else:
                    # Production mode: actually click the button
                    logger.info("🔥 PRODUCTION MODE: Clicking reset button...")

                    # Confirm with user one more time
                    logger.info("About to click the reset button in 5 seconds...")
                    logger.info("Press Ctrl+C to cancel if you change your mind!")
                    await asyncio.sleep(5)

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
                    result_screenshot = self.screenshots_dir / screenshot_name
                    await page.screenshot(path=str(result_screenshot))
                    logger.info(f"Result screenshot: {result_screenshot}")

                    # Wait so user can see the result
                    logger.info("Browser will stay open for 10 seconds so you can verify the result...")
                    await asyncio.sleep(10)

                return True

            except Exception as e:
                logger.error(f"Error during execution: {str(e)}")
                try:
                    error_screenshot = self.screenshots_dir / f'error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    await page.screenshot(path=str(error_screenshot))
                    logger.info(f"Error screenshot: {error_screenshot}")
                except:
                    pass
                return False

            finally:
                try:
                    logger.info("Closing browser...")
                    await browser.close()
                except:
                    pass

    async def _handle_popup_dialogs(self, page):
        """Handle popup dialogs that may appear"""
        try:
            await asyncio.sleep(2)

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
                'button:has-text("点击重置")',
                'button:has-text("今日可用完")',
                'button:has-text("可用完")',
                # Also try generic selectors for the credit reset area
                '.credit-reset-button',
                '[data-testid="reset-button"]',
                'button[class*="reset"]'
            ]

            for selector in selectors:
                try:
                    button = page.locator(selector).first
                    if await button.is_visible(timeout=5000):
                        logger.info(f"Found reset button with selector: {selector}")
                        return button
                except:
                    continue

            # Try to find any buttons on the page for debugging
            all_buttons = await page.locator('button').all()
            logger.info(f"Found {len(all_buttons)} buttons on page:")
            for i, btn in enumerate(all_buttons[:10]):  # Only show first 10
                try:
                    btn_text = await btn.text_content()
                    logger.info(f"  Button {i+1}: '{btn_text}'")
                except:
                    logger.info(f"  Button {i+1}: <unable to get text>")

            return None

        except Exception as e:
            logger.error(f"Error finding reset button: {e}")
            return None

    async def _verify_reset_success(self, page):
        """Verify if reset was successful"""
        try:
            await asyncio.sleep(5)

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
    """Test with manual login"""
    logger.info("🧪 Test mode with manual login...")
    auto_reset = AICodeMirrorAutoReset()
    asyncio.run(auto_reset.reset_credits(test_mode=True, manual_login_time=60))

def run_production():
    """Run in production mode with manual login"""
    logger.info("🔥 Production mode with manual login...")
    auto_reset = AICodeMirrorAutoReset()
    asyncio.run(auto_reset.reset_credits(test_mode=False, manual_login_time=60))

if __name__ == "__main__":
    import sys

    print("LaoWang's AICodeMirror Auto Reset - Simple Manual Login Version")
    print("==============================================================")
    print("This version opens a fresh browser and gives you time to login manually")
    print()

    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_now()
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        run_production()
    else:
        print("Usage:")
        print("  python aicodemirror_simple.py test    # Test mode (won't click)")
        print("  python aicodemirror_simple.py run     # Production mode (will click)")
        print()
        choice = input("Run test mode now? (y/n): ")
        if choice.lower() == 'y':
            test_now()