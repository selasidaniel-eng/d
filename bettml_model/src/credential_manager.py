"""Secure credential management for betting bot."""

import os
import json
from pathlib import Path
from cryptography.fernet import Fernet
import logging

logger = logging.getLogger(__name__)


class CredentialManager:
    """Manage and encrypt SportyBet credentials."""
    
    def __init__(self, config_dir=None):
        """
        Initialize credential manager.
        
        Args:
            config_dir: Directory for storing encrypted credentials
        """
        if config_dir is None:
            config_dir = os.path.expanduser("~/.bettml")
        
        self.config_dir = config_dir
        self.credentials_file = os.path.join(config_dir, ".credentials.json")
        self.key_file = os.path.join(config_dir, ".key")
        
        os.makedirs(config_dir, exist_ok=True)
        self._ensure_key_exists()
    
    def _ensure_key_exists(self):
        """Create or load encryption key."""
        if os.path.exists(self.key_file):
            with open(self.key_file, 'rb') as f:
                self.cipher_key = f.read()
        else:
            # Generate new key
            self.cipher_key = Fernet.generate_key()
            
            # Save key securely (permissions: owner read/write only)
            with open(self.key_file, 'wb') as f:
                f.write(self.cipher_key)
            
            # Set restrictive permissions (Windows/Unix compatible)
            try:
                os.chmod(self.key_file, 0o600)
            except Exception as e:
                logger.warning(f"Could not set file permissions: {e}")
        
        self.cipher = Fernet(self.cipher_key)
    
    def save_credentials(self, username, password):
        """
        Encrypt and save SportyBet credentials.
        
        Args:
            username: SportyBet username
            password: SportyBet password
            
        Returns:
            bool: True if saved successfully
        """
        try:
            data = {
                'username': username,
                'password': password
            }
            
            # Encrypt the data
            json_str = json.dumps(data)
            encrypted = self.cipher.encrypt(json_str.encode())
            
            # Save to file
            with open(self.credentials_file, 'wb') as f:
                f.write(encrypted)
            
            # Set restrictive permissions
            try:
                os.chmod(self.credentials_file, 0o600)
            except Exception as e:
                logger.warning(f"Could not set file permissions: {e}")
            
            logger.info("Credentials saved successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error saving credentials: {e}")
            return False
    
    def load_credentials(self):
        """
        Load and decrypt SportyBet credentials.
        
        Returns:
            dict: {'username': ..., 'password': ...} or None if not found
        """
        try:
            if not os.path.exists(self.credentials_file):
                logger.warning("Credentials file not found")
                return None
            
            # Load encrypted data
            with open(self.credentials_file, 'rb') as f:
                encrypted = f.read()
            
            # Decrypt
            decrypted = self.cipher.decrypt(encrypted)
            data = json.loads(decrypted.decode())
            
            return data
        
        except Exception as e:
            logger.error(f"Error loading credentials: {e}")
            return None
    
    def delete_credentials(self):
        """Delete stored credentials."""
        try:
            if os.path.exists(self.credentials_file):
                os.remove(self.credentials_file)
                logger.info("Credentials deleted")
                return True
        except Exception as e:
            logger.error(f"Error deleting credentials: {e}")
            return False
    
    def credentials_exist(self):
        """Check if credentials are stored."""
        return os.path.exists(self.credentials_file)
    
    @staticmethod
    def get_credentials_interactive():
        """
        Prompt user for credentials interactively.
        
        Returns:
            dict: {'username': ..., 'password': ...}
        """
        import getpass
        
        print("\n" + "="*50)
        print("SPORTYBET CREDENTIALS")
        print("="*50)
        print("Enter your SportyBet login details.")
        print("(Your password will NOT be displayed as you type)")
        
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        
        if not username or not password:
            print("Error: Username and password required")
            return None
        
        return {
            'username': username,
            'password': password
        }
    
    @staticmethod
    def get_from_environment():
        """
        Get credentials from environment variables.
        
        Returns:
            dict: {'username': ..., 'password': ...} or None
        """
        username = os.getenv('SPORTYBET_USERNAME')
        password = os.getenv('SPORTYBET_PASSWORD')
        
        if username and password:
            return {
                'username': username,
                'password': password
            }
        
        return None


class SessionManager:
    """Manage bot browser sessions and cookies."""
    
    def __init__(self, config_dir=None):
        """
        Initialize session manager.
        
        Args:
            config_dir: Directory for storing session cookies
        """
        if config_dir is None:
            config_dir = os.path.expanduser("~/.bettml")
        
        self.config_dir = config_dir
        self.cookies_file = os.path.join(config_dir, "session_cookies.json")
        
        os.makedirs(config_dir, exist_ok=True)
    
    def save_cookies(self, driver):
        """
        Save browser cookies from Selenium driver.
        
        Args:
            driver: Selenium WebDriver instance
            
        Returns:
            bool: True if saved successfully
        """
        try:
            cookies = driver.get_cookies()
            
            with open(self.cookies_file, 'w') as f:
                json.dump(cookies, f, indent=2)
            
            logger.info(f"Saved {len(cookies)} cookies")
            return True
        
        except Exception as e:
            logger.error(f"Error saving cookies: {e}")
            return False
    
    def load_cookies(self, driver):
        """
        Load cookies into browser from file.
        
        Args:
            driver: Selenium WebDriver instance
            
        Returns:
            int: Number of cookies loaded
        """
        try:
            if not os.path.exists(self.cookies_file):
                return 0
            
            # First navigate to domain
            driver.get("https://sportybet.com")
            
            # Load cookies
            with open(self.cookies_file, 'r') as f:
                cookies = json.load(f)
            
            for cookie in cookies:
                try:
                    # Handle edge cases with cookie attributes
                    if 'expiry' in cookie:
                        cookie['expiry'] = int(cookie['expiry'])
                    
                    driver.add_cookie(cookie)
                except Exception as e:
                    # Skip problematic cookies
                    logger.debug(f"Skipped cookie: {e}")
                    continue
            
            logger.info(f"Loaded {len(cookies)} cookies")
            return len(cookies)
        
        except Exception as e:
            logger.error(f"Error loading cookies: {e}")
            return 0
    
    def delete_session(self):
        """Delete saved session cookies."""
        try:
            if os.path.exists(self.cookies_file):
                os.remove(self.cookies_file)
                logger.info("Session deleted")
                return True
        except Exception as e:
            logger.error(f"Error deleting session: {e}")
            return False
    
    def session_exists(self):
        """Check if saved session exists."""
        return os.path.exists(self.cookies_file) and os.path.getsize(self.cookies_file) > 10
