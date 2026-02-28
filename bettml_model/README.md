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
│   │   └── not_sure_hit/
│   └── processed/
├── models/                  # Trained models saved here
├── notebooks/               # Jupyter notebooks
├── src/
│   ├── config.py           # Configuration
│   ├── ocr_extractor.py    # Extract text from screenshots
│   ├── feature_extractor.py # Convert data to ML features
│   ├── model.py            # Neural network architecture
│   ├── train.py            # Training script
│   ├── predict.py          # Prediction script
│   └── utils.py            # Utility functions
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

### 3. Install Tesseract OCR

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

### 4. Organize Training Data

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

### 5. Train the Model

```bash
python src/train.py
```

This will:
- Extract fixtures from all screenshots
- Convert to numeric features
- Train a neural network
- Save best model to `models/betting_model.h5`

### 6. Make Predictions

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
