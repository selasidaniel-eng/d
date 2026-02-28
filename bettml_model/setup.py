#!/usr/bin/env python
"""Setup script for betting bot - Configure credentials securely."""

import os
import sys
import argparse

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.credential_manager import CredentialManager


def setup_credentials():
    """Interactive setup for bot credentials."""
    print("\n" + "=" * 60)
    print("BETTING BOT - CREDENTIALS SETUP")
    print("=" * 60)
    print("""
This script will securely store your SportyBet credentials.

Your credentials will be:
✅ Encrypted using Fernet (military-grade encryption)
✅ Stored locally in ~/.bettml/.credentials.json
✅ Used automatically by the bot on future runs
✅ NOT sent to any external server

You can delete them anytime with --clear flag
    """)
    
    # Check if credentials already exist
    cred_manager = CredentialManager()
    
    if cred_manager.credentials_exist():
        print("\n⚠️  Credentials already saved!")
        response = input("Overwrite existing credentials? (yes/no): ").lower()
        if not response.startswith('y'):
            print("Cancelled")
            return False
    
    # Get credentials from user
    creds = CredentialManager.get_credentials_interactive()
    
    if not creds:
        print("✗ Setup cancelled")
        return False
    
    # Save credentials
    if cred_manager.save_credentials(creds['username'], creds['password']):
        print("\n" + "=" * 60)
        print("✅ CREDENTIALS SAVED SUCCESSFULLY")
        print("=" * 60)
        print(f"""
Location: ~/.bettml/.credentials.json (encrypted)

Your bot will now automatically use these credentials.

NEXT STEPS:

1. Try demo mode (no real bets):
   python src/automated_betting.py --mode demo

2. Use interactive mode (manual betting):
   python src/automated_betting.py --mode interactive

3. Use automated mode (real bets):
   python src/automated_betting.py --mode real

TO DELETE CREDENTIALS:
   python setup.py --clear
        """)
        return True
    else:
        print("\n✗ Failed to save credentials")
        return False


def clear_credentials():
    """Delete saved credentials."""
    print("\n" + "=" * 60)
    print("CLEAR SAVED CREDENTIALS")
    print("=" * 60)
    
    cred_manager = CredentialManager()
    
    if not cred_manager.credentials_exist():
        print("No credentials found")
        return True
    
    response = input("Delete saved credentials? (yes/no): ").lower()
    if not response.startswith('y'):
        print("Cancelled")
        return False
    
    if cred_manager.delete_credentials():
        print("✅ Credentials deleted")
        return True
    else:
        print("✗ Failed to delete credentials")
        return False


def verify_credentials():
    """Verify saved credentials are valid."""
    print("\n" + "=" * 60)
    print("VERIFY CREDENTIALS")
    print("=" * 60)
    
    cred_manager = CredentialManager()
    
    if not cred_manager.credentials_exist():
        print("No credentials found")
        return False
    
    creds = cred_manager.load_credentials()
    if creds:
        print(f"\n✅ Credentials loaded successfully")
        print(f"   Username: {creds['username']}")
        print(f"   Password: {'*' * len(creds['password'])}")
        return True
    else:
        print("\n✗ Failed to load credentials (key may be corrupted)")
        return False


def main():
    """Main setup menu."""
    parser = argparse.ArgumentParser(description='BetML Bot Setup')
    parser.add_argument('--clear', action='store_true', help='Clear saved credentials')
    parser.add_argument('--verify', action='store_true', help='Verify saved credentials')
    
    args = parser.parse_args()
    
    if args.clear:
        clear_credentials()
    elif args.verify:
        verify_credentials()
    else:
        setup_credentials()


if __name__ == "__main__":
    main()
