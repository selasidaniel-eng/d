"""Configuration file for BetTML betting prediction model."""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Create directories if they don't exist
DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# Image preprocessing for OCR
IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720

# Training configuration
BATCH_SIZE = 16
EPOCHS = 100
LEARNING_RATE = 0.001
VALIDATION_SPLIT = 0.2
TEST_SPLIT = 0.15

# Prediction classes
PREDICTION_CLASSES = {
    'over_1_5': 'Over 1.5 Goals',
    'under_1_5': 'Under 1.5 Goals',
    'team1_win': 'Team 1 Win',
    'team2_win': 'Team 2 Win',
    'draw': 'Draw',
    'btts_yes': 'Both Teams Score',
    'btts_no': 'No BTTS'
}

NUM_CLASSES = len(PREDICTION_CLASSES)

# OCR settings
USE_PYTESSERACT = True
CONFIDENCE_THRESHOLD = 0.7

# Model settings
MODEL_NAME = "betting_model.h5"
MODEL_PATH = MODELS_DIR / MODEL_NAME
HISTORY_PATH = MODELS_DIR / "training_history.pkl"
FEATURE_SIZE = 10  # Input feature vector size

# Random seed for reproducibility
RANDOM_SEED = 42
