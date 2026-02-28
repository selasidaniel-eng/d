"""Automated betting bot for SportyBet instant virtuals."""

import time
import os
from datetime import datetime
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging

from config import DATA_RAW_DIR
from credential_manager import CredentialManager, SessionManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('betting_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class BettingBot:
    """Automated bot for placing bets and capturing results."""
    
    def __init__(self, username=None, password=None, chrome_driver_path=None, headless=False):
        """
        Initialize betting bot.
        
        Args:
            username: SportyBet username (optional - will prompt if not provided)
            password: SportyBet password (optional - will prompt if not provided)
            chrome_driver_path: Path to chrome driver (auto-download if None)
            headless: Run browser in headless mode (no visible window)
        """
        # Initialize credential and session managers
        self.cred_manager = CredentialManager()
        self.session_manager = SessionManager()
        
        # Get credentials
        if not username or not password:
            # Try environment variables first
            env_creds = CredentialManager.get_from_environment()
            if env_creds:
                username = env_creds['username']
                password = env_creds['password']
            # Then try saved encrypted credentials
            elif self.cred_manager.credentials_exist():
                saved_creds = self.cred_manager.load_credentials()
                if saved_creds:
                    username = saved_creds['username']
                    password = saved_creds['password']
                else:
                    # If decryption fails, prompt user
                    creds = CredentialManager.get_credentials_interactive()
                    username = creds['username']
                    password = creds['password']
            else:
                # Prompt user interactively
                creds = CredentialManager.get_credentials_interactive()
                username = creds['username']
                password = creds['password']
                
                # Ask if user wants to save credentials
                save = input("\nSave credentials for future use? (yes/no): ").lower()
                if save.startswith('y'):
                    self.cred_manager.save_credentials(username, password)
        
        self.username = username
        self.password = password
        self.headless = headless
        self.driver = None
        self.driver_path = chrome_driver_path
        self.screenshots_dir = os.path.join(DATA_RAW_DIR, 'bot_captures')
        self.results_dir = os.path.join(self.screenshots_dir, 'results')
        
        # Create directories
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.results_dir, exist_ok=True)
        
        logger.info(f"BettingBot initialized. Screenshots will be saved to {self.screenshots_dir}")
    
    def start_driver(self):
        """Start Selenium WebDriver."""
        try:
            options = webdriver.ChromeOptions()
            
            if self.headless:
                options.add_argument('--headless')
            
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
            
            if self.driver_path:
                service = Service(self.driver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
            else:
                self.driver = webdriver.Chrome(options=options)
            
            self.driver.set_page_load_timeout(15)
            logger.info("WebDriver started successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to start WebDriver: {e}")
            return False
    
    def stop_driver(self):
        """Stop Selenium WebDriver."""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {e}")
    
    def login(self):
        """Login to SportyBet account."""
        try:
            logger.info("Starting login process...")
            self.driver.get("https://sportybet.com")
            
            # Try to restore session from saved cookies first
            if self.session_manager.session_exists():
                logger.info("Attempting to restore session from saved cookies...")
                time.sleep(1)
                
                cookies_loaded = self.session_manager.load_cookies(self.driver)
                if cookies_loaded > 0:
                    self.driver.get("https://sportybet.com")
                    time.sleep(3)
                    
                    # Check if already logged in
                    try:
                        self.driver.find_element(By.XPATH, "//span[contains(text(), 'Balance')] | //button[contains(text(), 'Withdraw')]")
                        logger.info("Session restored successfully")
                        return True
                    except NoSuchElementException:
                        logger.warning("Session expired, need fresh login")
            
            # Fresh login required
            logger.info("Performing fresh login...")
            time.sleep(3)
            
            # Find and click sign in button
            try:
                sign_in_btn = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//button[contains(text(), 'Sign In') or contains(text(), 'LOGIN')]"))
                )
                sign_in_btn.click()
                time.sleep(2)
            except TimeoutException:
                logger.warning("Sign in button not found, may already be logged in")
                return True
            
            # Enter username
            try:
                username_field = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "username"))
                )
                username_field.send_keys(self.username)
                logger.info("Username entered")
            except TimeoutException:
                # Try alternative selectors
                try:
                    username_field = self.driver.find_element(By.XPATH, "//input[@type='text']")
                    username_field.send_keys(self.username)
                except Exception as e:
                    logger.error(f"Could not find username field: {e}")
                    return False
            
            # Enter password
            try:
                password_field = self.driver.find_element(By.NAME, "password")
                password_field.send_keys(self.password)
                logger.info("Password entered")
            except NoSuchElementException:
                try:
                    password_field = self.driver.find_element(By.XPATH, "//input[@type='password']")
                    password_field.send_keys(self.password)
                except Exception as e:
                    logger.error(f"Could not find password field: {e}")
                    return False
            
            # Click login button
            try:
                login_submit = self.driver.find_element(By.XPATH, "//button[@type='submit']")
                login_submit.click()
                logger.info("Login submitted")
            except NoSuchElementException:
                try:
                    login_submit = self.driver.find_element(By.XPATH, "//button[contains(text(), 'LOGIN')]")
                    login_submit.click()
                except Exception as e:
                    logger.error(f"Could not find submit button: {e}")
                    return False
            
            # Wait for dashboard to load
            time.sleep(5)
            
            # Verify login success
            try:
                self.driver.find_element(By.XPATH, "//span[contains(text(), 'Balance')] | //button[contains(text(), 'Withdraw')]")
                logger.info("Login successful - dashboard found")
                
                # Save session cookies for future use
                self.session_manager.save_cookies(self.driver)
                return True
            except NoSuchElementException:
                logger.error("Login may have failed - dashboard elements not found")
                return False
                
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False
    
    def navigate_to_instant_virtuals(self):
        """Navigate to instant virtuals section."""
        try:
            logger.info("Navigating to instant virtuals...")
            
            # Wait for page to load
            time.sleep(2)
            
            # Look for sports menu or instant virtuals link
            virtuals_link = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//a[contains(text(), 'Virtual')] | //span[contains(text(), 'Virtual')]"))
            )
            virtuals_link.click()
            
            time.sleep(3)
            logger.info("Navigated to instant virtuals")
            return True
        except TimeoutException:
            logger.warning("Could not find instant virtuals link - may be already on page")
            return True
        except Exception as e:
            logger.error(f"Error navigating to virtuals: {e}")
            return False
    
    def place_bet(self, odds, amount, bet_type="1X2"):
        """
        Place a bet on instant virtual match.
        
        Args:
            odds: Odds to bet on (e.g., 1.50, 2.00)
            amount: Bet amount (in local currency)
            bet_type: Type of bet (1X2, Over/Under, etc.)
            
        Returns:
            bool: True if bet placed successfully
        """
        try:
            logger.info(f"Placing bet: {amount} @{odds}")
            
            # Find and click odds button
            odds_buttons = self.driver.find_elements(By.XPATH, f"//button[contains(text(), '{odds}')]")
            if odds_buttons:
                odds_buttons[0].click()
                time.sleep(1)
            else:
                logger.warning(f"Odds {odds} not found")
                return False
            
            # Enter stake amount
            stake_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder='Enter stake']"))
            )
            stake_input.clear()
            stake_input.send_keys(str(amount))
            time.sleep(1)
            
            # Take screenshot of bet slip
            self.take_screenshot(f"bet_slip_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
            
            # Click place bet button
            place_bet_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Place Bet')]")
            place_bet_btn.click()
            
            time.sleep(3)
            logger.info("Bet placed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error placing bet: {e}")
            return False
    
    def monitor_result(self, match_id, timeout=300):
        """
        Monitor match result and capture when ready.
        
        Args:
            match_id: ID of match to monitor
            timeout: Max seconds to wait for result
            
        Returns:
            dict: Result information
        """
        start_time = time.time()
        
        try:
            logger.info(f"Monitoring match {match_id}...")
            
            while time.time() - start_time < timeout:
                try:
                    # Check for result element
                    result_element = self.driver.find_element(
                        By.XPATH, 
                        f"//div[contains(@class, 'result') or contains(@class, 'final')]"
                    )
                    
                    # Result found - capture it
                    result_text = result_element.text
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    filename = f"result_{match_id}_{timestamp}.png"
                    
                    self.take_screenshot(filename)
                    
                    logger.info(f"Result captured: {result_text}")
                    return {
                        'match_id': match_id,
                        'result': result_text,
                        'screenshot': filename,
                        'timestamp': timestamp
                    }
                    
                except NoSuchElementException:
                    # Result not ready yet
                    time.sleep(5)
                    continue
            
            logger.warning(f"Timeout waiting for result of match {match_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error monitoring result: {e}")
            return None
    
    def take_screenshot(self, filename):
        """
        Take screenshot and save to results folder.
        
        Args:
            filename: Name of screenshot file
            
        Returns:
            str: Full path to saved screenshot
        """
        try:
            filepath = os.path.join(self.results_dir, filename)
            self.driver.save_screenshot(filepath)
            logger.info(f"Screenshot saved: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return None
    
    def organize_results(self, result, won=True):
        """
        Organize captured results into sure_hit or not_sure_hit folders.
        
        Args:
            result: Result dict from monitor_result()
            won: True if bet won (sure_hit), False if lost (not_sure_hit)
        """
        try:
            source_path = os.path.join(self.results_dir, result['screenshot'])
            
            if won:
                target_dir = os.path.join(DATA_RAW_DIR, 'sure_hit')
            else:
                target_dir = os.path.join(DATA_RAW_DIR, 'not_sure_hit')
            
            os.makedirs(target_dir, exist_ok=True)
            
            # Copy file
            import shutil
            target_path = os.path.join(target_dir, result['screenshot'])
            shutil.copy2(source_path, target_path)
            
            logger.info(f"Result organized to {target_dir}")
            return target_path
            
        except Exception as e:
            logger.error(f"Error organizing result: {e}")
            return None
    
    def run_betting_cycle(self, num_bets=5, bet_amount=100, auto_label=False):
        """
        Run complete betting cycle: place bets, monitor, capture, organize.
        
        Args:
            num_bets: Number of bets to place
            bet_amount: Amount per bet
            auto_label: Auto-label results based on win/loss (requires integration with prediction)
        """
        try:
            logger.info(f"Starting betting cycle: {num_bets} bets of {bet_amount}")
            
            if not self.start_driver():
                return
            
            if not self.login():
                self.stop_driver()
                return
            
            if not self.navigate_to_instant_virtuals():
                self.stop_driver()
                return
            
            results = []
            
            for i in range(num_bets):
                logger.info(f"Bet {i+1}/{num_bets}")
                
                # Find available match
                # Note: This is simplified - real implementation would analyze fixtures
                
                # Place bet
                if self.place_bet(odds=2.0, amount=bet_amount, bet_type="1X2"):
                    # Wait for result (virtual matches are quick, usually < 5 minutes)
                    result = self.monitor_result(match_id=f"match_{i}", timeout=300)
                    
                    if result:
                        results.append(result)
                        
                        # Auto-label if requested
                        if auto_label:
                            # Placeholder: In real scenario, check if bet won
                            # For now, ask user to manually label
                            logger.info(f"Result {result['screenshot']} ready for manual labeling")
                
                time.sleep(2)  # Delay between bets
            
            logger.info(f"Betting cycle complete. {len(results)} results captured.")
            return results
            
        except Exception as e:
            logger.error(f"Error in betting cycle: {e}")
        finally:
            self.stop_driver()
    
    def get_captured_results(self):
        """Get list of all captured results."""
        try:
            results = {
                'total': 0,
                'sure_hit': 0,
                'not_sure_hit': 0,
                'pending_review': 0,
                'files': []
            }
            
            # Count in results folder (pending)
            if os.path.exists(self.results_dir):
                pending = os.listdir(self.results_dir)
                results['pending_review'] = len(pending)
                results['files'].extend(pending)
            
            # Count in sure_hit folder
            sure_hit_dir = os.path.join(DATA_RAW_DIR, 'sure_hit')
            if os.path.exists(sure_hit_dir):
                results['sure_hit'] = len(os.listdir(sure_hit_dir))
            
            # Count in not_sure_hit folder
            not_sure_dir = os.path.join(DATA_RAW_DIR, 'not_sure_hit')
            if os.path.exists(not_sure_dir):
                results['not_sure_hit'] = len(os.listdir(not_sure_dir))
            
            results['total'] = results['sure_hit'] + results['not_sure_hit'] + results['pending_review']
            
            return results
            
        except Exception as e:
            logger.error(f"Error getting results: {e}")
            return {}
    
    def clear_saved_session(self):
        """Clear saved session cookies."""
        return self.session_manager.delete_session()
    
    def clear_saved_credentials(self):
        """Clear saved credentials (encrypted file)."""
        return self.cred_manager.delete_credentials()



if __name__ == "__main__":
    # Example usage (DO NOT USE WITH REAL CREDENTIALS)
    # This requires SportyBet account and proper authorization
    
    print("=" * 60)
    print("BETTING BOT - SETUP INSTRUCTIONS")
    print("=" * 60)
    print("""
IMPORTANT DISCLAIMER - READ CAREFULLY:

This bot automates betting on real accounts. Before use:

1. ✅ Verify you have LEGAL AUTHORIZATION
2. ✅ Check local laws regarding automated betting
3. ✅ Ensure compliance with SportyBet Terms of Service
4. ✅ Start with small amounts for testing
5. ✅ Monitor bot activity regularly
6. ✅ Be prepared for account suspension/restriction

This is for EDUCATIONAL PURPOSES ONLY.

---

SETUP OPTIONS:

1. ENVIRONMENT VARIABLES (Most Secure)
   Set in system environment or .env file:
   
   SPORTYBET_USERNAME=your_username
   SPORTYBET_PASSWORD=your_password

2. ENCRYPTED CONFIG FILE (Recommended)
   Bot will prompt you on first run and save encrypted:
   
   python src/automated_betting.py --save-credentials
   
   Then just run bot normally:
   
   python src/automated_betting.py

3. INTERACTIVE PROMPT (Least Secure)
   Bot will ask for username/password each run:
   
   python src/automated_betting.py

---

SETUP DEMO (Safe - No Real Bets):
    """)
    print("=" * 60)
    
    from credential_manager import CredentialManager
    
    print("\nExample 1: Save Credentials Securely")
    print("-" * 40)
    print("""
# Run this once to save credentials encrypted
cred_manager = CredentialManager()
cred_manager.save_credentials(
    username="your_username",
    password="your_password"
)

# Credentials are now encrypted in ~/.bettml/.credentials.json
# Bot will use these automatically on future runs
    """)
    
    print("\nExample 2: Load Saved Credentials")
    print("-" * 40)
    print("""
cred_manager = CredentialManager()
creds = cred_manager.load_credentials()
if creds:
    print(f"Loaded credentials for user: {creds['username']}")
    """)
    
    print("\nExample 3: Create Bot with Auto-Login")
    print("-" * 40)
    print("""
# Option A: Bot will find saved credentials automatically
bot = BettingBot()  # Prompts if not found
bot.start_driver()
bot.login()

# Option B: Provide credentials directly
bot = BettingBot(username="user", password="pass")
bot.start_driver()
bot.login()

# Option C: From environment variables
bot = BettingBot()  # Uses SPORTYBET_USERNAME/PASSWORD if set
bot.start_driver()
bot.login()
    """)
    
    print("\nExample 4: Clear Saved Data (if needed)")
    print("-" * 40)
    print("""
bot = BettingBot()
bot.clear_saved_credentials()  # Delete encrypted credentials
bot.clear_saved_session()      # Delete session cookies
    """)
    
    print("\nNOTE: For actual use, see automated_betting.py")

