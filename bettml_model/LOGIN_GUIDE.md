# Bot Login & Credentials Guide

## Overview

The betting bot requires SportyBet login credentials. The system provides multiple secure ways to manage and store credentials, each with different security/convenience tradeoffs.

## Credential Storage Options

### 1. Environment Variables (Most Secure)

Store credentials in system environment or `.env` file.

**Advantages:**
- ✅ Default method for most applications
- ✅ Not stored on disk permanently
- ✅ Works with CI/CD systems
- ✅ Cannot be accidentally committed to git

**Setup:**

**Windows (System Environment):**
```powershell
# Set permanently
[Environment]::SetEnvironmentVariable("SPORTYBET_USERNAME", "your_username", "User")
[Environment]::SetEnvironmentVariable("SPORTYBET_PASSWORD", "your_password", "User")

# Or set for current session only
$env:SPORTYBET_USERNAME = "your_username"
$env:SPORTYBET_PASSWORD = "your_password"
```

**Mac/Linux (Bash):**
```bash
# Add to ~/.bashrc or ~/.zshrc
export SPORTYBET_USERNAME="your_username"
export SPORTYBET_PASSWORD="your_password"

# Or create .env file (use with python-dotenv)
echo "SPORTYBET_USERNAME=your_username" > .env
echo "SPORTYBET_PASSWORD=your_password" >> .env
```

**Python (Local):**
```python
import os
os.environ['SPORTYBET_USERNAME'] = 'your_username'
os.environ['SPORTYBET_PASSWORD'] = 'your_password'
```

**Usage:**
```python
from src.betting_bot import BettingBot

# Bot will automatically use environment variables
bot = BettingBot()
bot.start_driver()
bot.login()
```

---

### 2. Encrypted Config File (Recommended for Local Use)

Bot encrypts credentials and saves them locally for automatic retrieval.

**Advantages:**
- ✅ Very convenient - bot finds credentials automatically
- ✅ Military-grade encryption (Fernet)
- ✅ Secure file permissions (600)
- ✅ Can be cleared anytime

**Disadvantages:**
- ⚠️ Encryption key stored next to credentials
- ⚠️ If someone has file system access, both can be stolen

**Setup:**

**Method 1: Run setup script**
```bash
python setup.py
# Follow interactive prompts
```

**Method 2: Programmatic**
```python
from src.credential_manager import CredentialManager

cred_manager = CredentialManager()
cred_manager.save_credentials(
    username="your_username",
    password="your_password"
)
```

**Where credentials are stored:**
```
~/.bettml/
├── .credentials.json    # Encrypted credentials
└── .key                 # Encryption key
```

**Usage:**
```python
from src.betting_bot import BettingBot

# Bot will automatically load encrypted credentials
bot = BettingBot()
bot.start_driver()
bot.login()
```

**Clear credentials:**
```bash
python setup.py --clear
```

---

### 3. Interactive Prompt (Least Secure)

Bot prompts you for credentials each time it runs.

**Advantages:**
- ✅ No credentials stored on disk
- ✅ No permanent file system vulnerability
- ✅ Explicit control each time

**Disadvantages:**
- ⚠️ Password visible on screen (if not using getpass)
- ⚠️ Slow - requires manual entry each time
- ⚠️ Cannot automate fully

**Usage:**
```python
from src.betting_bot import BettingBot

# Bot will prompt for credentials if neither env vars nor saved credentials exist
bot = BettingBot()
# Will prompt: "Enter username: " and "Enter password: "
bot.start_driver()
bot.login()
```

---

### 4. Direct Credentials (Least Recommended)

Pass credentials directly to bot constructor.

**Advantages:**
- ✅ Most explicit
- ✅ Good for testing

**Disadvantages:**
- ⚠️ Hardcoding credentials in code is INSECURE
- ⚠️ Risk of accidentally committing to git
- ⚠️ Violates security best practices

**NOT RECOMMENDED**
```python
# DO NOT DO THIS IN PRODUCTION
bot = BettingBot(
    username="your_username",
    password="your_password"
)
```

---

## Credential Priority (Auto-Detection)

When you create a `BettingBot()` without credentials, it tries in this order:

1. **Environment Variables** - Check `SPORTYBET_USERNAME` and `SPORTYBET_PASSWORD`
2. **Encrypted Config** - Check `~/.bettml/.credentials.json`
3. **Interactive Prompt** - Ask user to enter manually

First match wins!

---

## Session Management

After successful login, bot saves session cookies for faster future logins.

**What happens:**
1. First login: Username/password auth → full wait time (~5 sec)
2. Subsequent logins: Cookie restoration → faster (~2-3 sec)
3. If cookies expire: Auto-fallback to full login

**Saved sessions location:**
```
~/.bettml/session_cookies.json
```

**Clear session:**
```python
bot = BettingBot()
bot.clear_saved_session()
```

---

## Login Flow Diagram

```
Request to login
    ↓
Try load session cookies
    ├─→ Cookies valid? → Login successful ✓
    └─→ Cookies expired? → Continue
    ↓
Try environment variables
    ├─→ SPORTYBET_USERNAME + SPORTYBET_PASSWORD found? → Login ✓
    └─→ Not found? → Continue
    ↓
Try encrypted config file
    ├─→ ~/.bettml/.credentials.json exists? → Decrypt & Login ✓
    └─→ Not found? → Continue
    ↓
Prompt user interactively
    ├─→ User enters username + password → Login ✓
    └─→ User cancels → Error
```

---

## Best Practices

### Security Ranking (Best to Worst)

1. **Environment Variables** (Best)
   - Not stored permanently
   - Standard practice
   - Works with automation

2. **Encrypted Config** (Good)
   - Encrypted on disk
   - Automatic retrieval
   - Convenient

3. **Interactive Prompt** (Acceptable)
   - No disk storage
   - Manual each time
   - Not automated

4. **Hardcoded** (Worst - Never do this!)
   - Risk of git commits
   - Visible in code
   - Not production-ready

### Usage Guidelines

**For Development:**
```bash
# Use environment variables or encrypted config
export SPORTYBET_USERNAME="test_user"
export SPORTYBET_PASSWORD="test_pass"

python src/automated_betting.py --mode demo
```

**For Testing:**
```bash
# Use interactive prompt
python src/automated_betting.py --mode interactive
# Bot will prompt for credentials
```

**For Production/Automation:**
```bash
# Use environment variables ONLY
# Set in CI/CD, systemd, etc.
python src/automated_betting.py --mode real
```

**For Multiple Users:**
```bash
# Each user runs setup.py separately
python setup.py  # User A
# vs
python setup.py  # User B

# Each saves own encrypted credentials to ~/.bettml/
```

---

## Troubleshooting

### "Login Failed"

**Check if:**
1. Username/password are correct
2. Account is active on SportyBet
3. Internet connection is working
4. SportyBet website isn't down
5. Account has 2FA enabled (not currently supported)

### "Credentials Not Found"

**Try:**
1. Set environment variables: `SPORTYBET_USERNAME` + `SPORTYBET_PASSWORD`
2. Run `python setup.py` to save encrypted credentials
3. Pass credentials directly: `BettingBot("user", "pass")`

### "Decryption Failed"

**Possible causes:**
- Encryption key corrupted
- Credentials file corrupted
- Wrong user/file system

**Solution:**
```bash
# Clear and reconfigure
python setup.py --clear
python setup.py  # Run setup again
```

### "Session Expired"

Normal behavior. Bot automatically falls back to full login:
```python
bot.clear_saved_session()  # Manual clear if needed
bot.login()  # Next login will be fresh auth
```

---

## Advanced Usage

### Save Credentials Programmatically

```python
from src.credential_manager import CredentialManager

cred_mgr = CredentialManager()

# Save
cred_mgr.save_credentials("username", "password")

# Load
creds = cred_mgr.load_credentials()
print(f"Loaded user: {creds['username']}")

# Clear
cred_mgr.delete_credentials()
```

### Custom Credential Manager

```python
from src.credential_manager import CredentialManager

# Use custom config directory
cred_mgr = CredentialManager(config_dir="/custom/path")
cred_mgr.save_credentials("user", "pass")
```

### Check Credentials Exist

```python
from src.credential_manager import CredentialManager

cred_mgr = CredentialManager()
if cred_mgr.credentials_exist():
    print("Credentials are saved")
else:
    print("Need to set up credentials")
```

---

## Security Notes

⚠️ **Important Reminders:**

1. **Never commit `.env` or credential files to git**
   ```bash
   # Add to .gitignore
   echo ".env" >> .gitignore
   echo ".env.local" >> .gitignore
   echo "~/.bettml/" >> .gitignore
   ```

2. **Environment variables are readable by other apps**
   - Be careful on shared systems
   - Use encrypted config for personal computers

3. **Encryption key must stay secret**
   - `~/.bettml/.key` is as important as password
   - Don't share this directory

4. **Use strong SportyBet password**
   - Same password strength rules apply
   - Consider account-specific password if possible

5. **Monitor account activity**
   - Check SportyBet account for unauthorized betting
   - Set spending limits on account

---

## Summary Table

| Method | Security | Convenience | Automation | Setup Time |
|--------|----------|-------------|-----------|-----------|
| Environment Variables | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 2 min |
| Encrypted Config | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | 1 min |
| Interactive Prompt | ⭐⭐⭐ | ⭐⭐ | ⭐ | 0 min |
| Hardcoded | ⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 30 sec |

**Recommendation:** Use environment variables for CI/CD, encrypted config for personal use.
