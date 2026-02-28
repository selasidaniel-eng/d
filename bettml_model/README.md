# BetTML - Betting Fixture Prediction Model

An educational machine learning project that analyzes virtual sports betting screenshots to predict match outcomes based on team matchups and odds.

## How It Works

```
Screenshot → OCR Extract → Parse Fixtures & Odds → Neural Network → Predictions
```

The model:
1. **Reads** betting screenshots using OCR (Tesseract)
2. **Extracts** team names, odds, and match information
3. **Predicts** 7 outcome types with confidence scores:
   - Over 1.5 Goals
   - Under 1.5 Goals  
   - Team 1 Win
   - Team 2 Win
   - Draw
   - Both Teams Score (BTTS)
   - No BTTS

4. **Returns** only high-confidence predictions as "sure hits"

## Project Structure

```
bettml_model/
├── data/
│   ├── raw/                 # Your labeled screenshots
│   │   ├── sure_hit/
│   │   ├── not_sure_hit/
│   │   └── bot_captures/    # Screenshots from automated bot
│   └── processed/
├── models/                  # Trained models saved here
├── notebooks/               # Jupyter notebooks
├── src/
│   ├── config.py            # Configuration
│   ├── ocr_extractor.py     # Extract text from screenshots
│   ├── feature_extractor.py # Convert data to ML features
│   ├── model.py             # Neural network architecture
│   ├── train.py             # Training script
│   ├── predict.py           # Prediction script
│   ├── betting_bot.py       # Automated betting bot
│   ├── bot_manager.py       # Bot management and integration
│   ├── automated_betting.py # Main automated betting system
│   └── utils.py             # Utility functions
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## Setup Instructions

### 1. Python Virtual Environment

```bash
# Navigate to project
cd bettml_model

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Or Mac/Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Bot Credentials (Optional - Only if using bot)

If you plan to use the automated betting bot, configure your SportyBet login credentials securely.

**Option A: Environment Variables (Recommended)**
```bash
# Set environment variables
export SPORTYBET_USERNAME="your_username"
export SPORTYBET_PASSWORD="your_password"
```

**Option B: Encrypted Config (Convenient)**
```bash
# Interactive setup (saves encrypted credentials)
python setup.py

# Follow prompts to save your credentials securely
```

**Option C: Verify Setup**
```bash
# Check saved credentials
python setup.py --verify

# Clear credentials if needed
python setup.py --clear
```

For detailed login options and security recommendations, see [LOGIN_GUIDE.md](LOGIN_GUIDE.md).

### 4. Install Tesseract OCR

**Windows:**
- Download installer: https://github.com/UB-Mannheim/tesseract/wiki
- Run installer (default path: `C:\Program Files\Tesseract-OCR`)

**Mac:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

### 5. Organize Training Data

Create folders in `data/raw/`:

```
data/raw/
├── sure_hit/              (OPTIONAL - can be empty initially)
│   ├── screenshot1.jpg    # Fixtures you identified as sure hits
│   └── screenshot2.jpg
└── not_sure_hit/         (REQUIRED)
    ├── screenshot3.jpg    # Everything else (unclear, misses, etc)
    └── screenshot4.jpg
```

**Important:**
- ✅ `not_sure_hit/` folder is **required**
- ✅ `sure_hit/` folder is **optional** and can start empty
- Add screenshots to `sure_hit/` later for better accuracy
- If `sure_hit/` is empty, model learns from negative examples only

**Recommended Sample Sizes:**
- **Minimum**: 50 screenshots in not_sure_hit/
- **Good**: 200+ screenshots in not_sure_hit/ + 50+ in sure_hit/
- **Excellent**: 500+ screenshots in both folders

### 6. Train the Model

```bash
python src/train.py
```

This will:
- Extract fixtures from all screenshots
- Convert to numeric features
- Train a neural network
- Save best model to `models/betting_model.h5`

### 7. Make Predictions

```bash
python src/predict.py
```

**Interactive mode:**
- Predict on single screenshot
- Batch predict on folder
- View confidence scores for each prediction

#### Programmatic Usage:

```python
from src.predict import load_trained_model, predict_on_screenshot

model = load_trained_model()
result = predict_on_screenshot(model, "screenshot.jpg")

print(f"Total fixtures: {result['total_fixtures']}")
print(f"Sure hits: {result['sure_hits']}")

for fixture in result['fixtures']:
    print(f"{fixture['team1']} vs {fixture['team2']}")
    for pred, confidence in fixture['predictions'].items():
        print(f"  {pred}: {confidence:.2%}")
```

## Automated Betting Bot

The system includes an automated betting bot that integrates with your SportyBet account to:
- Place bets automatically
- Monitor match results
- Capture screenshots of outcomes
- Organize results for model retraining

### ⚠️ IMPORTANT DISCLAIMER

**This feature places REAL bets with REAL MONEY.** Before using:

1. ✅ Verify legal authority to automate betting in your jurisdiction
2. ✅ Check SportyBet Terms of Service compliance
3. ✅ Start with small test amounts
4. ✅ Monitor bot activity regularly
5. ✅ Be prepared for account restrictions/suspension

**This is for EDUCATIONAL PURPOSES ONLY.** Automated betting may violate platform ToS or local laws.

### Bot Setup

#### Prerequisites
- Google Chrome installed
- ChromeDriver (auto-downloaded by webdriver-manager)
- SportyBet account with funds
- Environment variables set:
  ```bash
  export SPORTYBET_USERNAME="your_username"
  export SPORTYBET_PASSWORD="your_password"
  ```

#### Run Demo Mode (No Real Bets)

```bash
python src/automated_betting.py --mode demo
```

This shows how the system works without placing real bets.

#### Run Interactive Mode

```bash
python src/automated_betting.py --mode interactive
```

Manual control with bot support:
- Place bets with bot assistance
- Monitor results live
- Review and label captured screenshots
- View statistics

#### Run Real Betting (USE WITH CAUTION)

```bash
python src/automated_betting.py --mode real --min-confidence 0.70
```

**System will:**
1. Log into your SportyBet account
2. Navigate to instant virtuals
3. Monitor available fixtures
4. Place bets on predictions > 70% confidence
5. Capture results as screenshots
6. Organize for retraining

### Bot Usage Examples

**Direct bot control:**
```python
from src.betting_bot import BettingBot

bot = BettingBot(
    username="your_username",
    password="your_password",
    headless=True  # Run without visible browser
)

# Start browser
bot.start_driver()

# Login to SportyBet
bot.login()

# Navigate to instant virtuals
bot.navigate_to_instant_virtuals()

# Place a bet
bot.place_bet(odds=2.0, amount=100)

# Monitor result (waits until match completes)
result = bot.monitor_result(match_id="match_1", timeout=300)

# Take screenshot of result
screenshot_path = bot.take_screenshot("result.png")

# Organize result into training data folder
bot.organize_results(result, won=True)  # won=True for sure_hit

# Stop bot
bot.stop_driver()
```

**Bot manager (higher level):**
```python
from src.bot_manager import BotManager

manager = BotManager(username="user", password="pass")
manager.start_bot(headless=False)

# Get statistics
stats = manager.get_statistics()
print(f"Win rate: {stats['win_rate']:.1%}")
print(f"Training samples ready: {stats['training_data_ready']}")

# Get pending results for manual labeling
pending = manager.get_pending_results()
for result in pending:
    print(f"Review: {result['filename']}")

manager.stop_bot()
```

### Automated Workflow

```
Bot Logs In
    ↓
Monitor Instant Virtual Fixtures  
    ↓
For Each Fixture:
    → Get OCR Screenshot
    → Extract teams/odds
    → Run prediction model
    → If confidence > threshold:
        → Place bet
        → Monitor for result (~5 min)
        → Capture screenshot
        → Prompt user to label (or auto-label)
        → Organize to training folder
    ↓
Repeat cycle
    ↓
Retrain model with new data
    ↓
Improved predictions on next cycle
```

### Result Organization

Captured results are organized into:
- **sure_hit/** - Correct predictions (bot won)
- **not_sure_hit/** - Incorrect predictions (bot lost)
- **bot_captures/results/** - Pending manual review

### Best Practices

1. **Start small**: Test with 5-10 bets before scaling
2. **Monitor closely**: Watch bot activity for first session
3. **Label carefully**: Accurate labeling improves model accuracy
4. **Adjust threshold**: Raise threshold if losing too much
5. **Regular retraining**: Retrain model after 50+ new results
6. **Diversify**: Use different fixture types and odds
7. **Stop loss**: Set limits to prevent unlimited losses

### Troubleshooting

**Bot won't login:**
- Verify username/password in environment variables
- Check internet connection
- SportyBet website may have changed (inspect element selectors)

**Screenshots not captured:**
- Verify Chrome/ChromeDriver compatibility
- Check file permissions in data/raw/ directory
- Disable browser plugins that might interfere

**Slow result monitoring:**
- Increase --timeout parameter
- Virtual matches should complete within 5-10 minutes
- Check if match is actually running on platform

**Inaccurate predictions:**
- Model may need more training data
- Rerun training after 100+ new results
- Review and correct mislabeled training data
- Adjust confidence threshold higher/lower



## Configuration

Edit `src/config.py` to customize:

```python
EPOCHS = 100                    # Training epochs
LEARNING_RATE = 0.001         # Learning rate
BATCH_SIZE = 16               # Batch size
CONFIDENCE_THRESHOLD = 0.7    # Prediction confidence threshold
FEATURE_SIZE = 10             # Input feature vector size
```

## Model Architecture

**Input:** 10 numeric features
- Team IDs (2 features)
- Odds values (5 features)
- Odds statistics (3 features)

**Hidden Layers:**
- Dense(128) → BatchNorm → Dropout(0.3)
- Dense(64) → BatchNorm → Dropout(0.3)
- Dense(32) → BatchNorm → Dropout(0.2)
- Dense(16)

**Output:** 7 predictions (sigmoid activation)
- Each output is independent binary probability
- Multi-label classification
- Returns only predictions above confidence threshold

## Data Flow

```
Screenshot (JPG/PNG)
    ↓
[OCR Process]
    → Extract text using Tesseract
    ↓
[Parse Teams & Odds]
    → Regex patterns for team matchups
    → Extract decimal odds
    ↓
[Feature Engineering]
    → Team ID encoding
    → Odds normalization (sigmoid)
    → Odds statistics
    ↓
[10-D Feature Vector]
    ↓
[Neural Network]
    → Dense layers
    → Batch normalization
    → Dropout regularization
    ↓
[7 Output Scores]
    (0-1 probability for each prediction type)
    ↓
[Filter High Confidence]
    → Return predictions > threshold
```

## Tips for Best Results

1. **Screenshot Quality**: Clear, well-lit images work best
2. **Image Diversity**: Include various fixture types and odds
3. **Balanced Data**: Similar number of sure_hit and not_sure_hit examples
4. **OCR Accuracy**: Ensure team names and odds are clearly visible
5. **Threshold Tuning**: Adjust confidence threshold based on your needs
6. **Validation**: Always validate predictions manually at first

## Prediction Confidence Levels

- **0.95+**: Very strict (high accuracy, fewer predictions)
- **0.85-0.95**: Balanced (good mix of accuracy and coverage)
- **0.70-0.85**: Permissive (more predictions, risk of false positives)
- **<0.70**: Too loose (not recommended)

## Important Disclaimers

⚠️ **Educational Use Only**
- This is a learning project for ML concepts
- Betting outcomes depend on many unpredictable factors
- Models can have biases based on training data
- Use predictions as reference only, not guaranteed outcomes
- Always exercise caution with financial decisions

## Troubleshooting

**Model not found:**
```
Train the model first: python src/train.py
```

**OCR extraction errors:**
- Check Tesseract installation
- Verify image paths are correct
- Ensure screenshots are readable

**Poor predictions:**
- Add more training data
- Check data quality and labeling
- Adjust model hyperparameters
- Review confidence threshold

**Memory issues:**
- Reduce `BATCH_SIZE` in config.py
- Process fewer screenshots at once

## Future Enhancements

- [ ] Real-time screenshot monitoring
- [ ] Web interface for predictions
- [ ] Historical accuracy tracking
- [ ] Ensemble models for better accuracy
- [ ] Fine-grained prediction categories
- [ ] API endpoint for integrations
- [ ] Model explainability (saliency maps)

## License

Educational use only.

---

**Note**: This project is for learning machine learning concepts. Always use caution when making real-world financial decisions based on predictive models.
