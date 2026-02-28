"""Training script for the betting prediction model."""

import os
import pickle
import numpy as np
from pathlib import Path

import tensorflow as tf
from tensorflow import keras

from config import (
    DATA_RAW_DIR,
    EPOCHS,
    LEARNING_RATE,
    BATCH_SIZE,
    VALIDATION_SPLIT,
    MODEL_PATH,
    HISTORY_PATH,
    FEATURE_SIZE,
    PREDICTION_CLASSES,
    RANDOM_SEED,
)
from model import build_betting_model, compile_model
from ocr_extractor import FixtureExtractor
from feature_extractor import FeatureExtractor


def load_training_data():
    """
    Load training data from labeled screenshots.
    
    Directory structure:
    data/raw/
        sure_hit/           (optional - can be empty)
            screenshot1.jpg
            screenshot2.jpg
        not_sure_hit/
            screenshot3.jpg
    
    Labels: 1 = sure_hit fixture, 0 = not sure hit
    """
    print("Loading training screenshots...")
    
    extractor = FixtureExtractor()
    feature_extractor = FeatureExtractor()
    
    X_features = []
    y_labels = []
    
    # Process sure_hit folder (optional)
    sure_hit_dir = DATA_RAW_DIR / "sure_hit"
    sure_hit_count = 0
    
    if sure_hit_dir.exists():
        sure_hit_files = [f for f in os.listdir(sure_hit_dir) 
                         if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if sure_hit_files:
            print(f"Processing {len(sure_hit_files)} sure-hit screenshots...")
            
            for filename in sure_hit_files:
                filepath = sure_hit_dir / filename
                try:
                    fixtures = extractor.extract_from_screenshot(str(filepath))
                    
                    for fixture in fixtures:
                        features = feature_extractor.extract_features(fixture)
                        X_features.append(features)
                        
                        # Multi-label target: each position represents a prediction type
                        # For sure_hit, we mark all as positive (user labeled as sure)
                        label = np.ones(len(PREDICTION_CLASSES), dtype=np.float32)
                        y_labels.append(label)
                        sure_hit_count += 1
                except Exception as e:
                    print(f"  Error processing {filename}: {e}")
            
            print(f"  Extracted {sure_hit_count} fixtures from sure_hit")
        else:
            print(f"⚠️  sure_hit folder is empty - proceeding with not_sure_hit only")
    else:
        print(f"⚠️  sure_hit folder not found - proceeding with not_sure_hit only")
    
    # Process not_sure_hit folder (required)
    not_sure_dir = DATA_RAW_DIR / "not_sure_hit"
    not_sure_count = 0
    
    if not_sure_dir.exists():
        not_sure_files = [f for f in os.listdir(not_sure_dir)
                         if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not_sure_files:
            print(f"Processing {len(not_sure_files)} not-sure-hit screenshots...")
            
            for filename in not_sure_files:
                filepath = not_sure_dir / filename
                try:
                    fixtures = extractor.extract_from_screenshot(str(filepath))
                    
                    for fixture in fixtures:
                        features = feature_extractor.extract_features(fixture)
                        X_features.append(features)
                        
                        # For not_sure_hit, mark as low confidence (zeros)
                        label = np.zeros(len(PREDICTION_CLASSES), dtype=np.float32)
                        y_labels.append(label)
                        not_sure_count += 1
                except Exception as e:
                    print(f"  Error processing {filename}: {e}")
            
            print(f"  Extracted {not_sure_count} fixtures from not_sure_hit")
        else:
            print("ERROR: not_sure_hit folder is empty!")
            return None, None
    else:
        print("ERROR: not_sure_hit folder not found!")
        return None, None
    
    if not X_features:
        print("ERROR: No training data found!")
        print(f"Expected folders in {DATA_RAW_DIR}:")
        print("  - not_sure_hit/  (required)")
        print("  - sure_hit/      (optional)")
        return None, None
    
    X = np.array(X_features, dtype=np.float32)
    y = np.array(y_labels, dtype=np.float32)
    
    print(f"\nLoaded {len(X)} training samples")
    print(f"  Sure hit samples: {sure_hit_count}")
    print(f"  Not sure hit samples: {not_sure_count}")
    print(f"Feature shape: {X.shape}")
    print(f"Label shape: {y.shape}")
    
    # Warning if imbalanced
    if sure_hit_count == 0:
        print("\n⚠️  WARNING: No sure_hit samples - model will learn only negative examples!")
        print("   For better results, add screenshots to sure_hit/ folder.\n")
    elif sure_hit_count < not_sure_count * 0.2:
        print("\n⚠️  WARNING: Data is highly imbalanced!")
        print(f"   Sure hit: {sure_hit_count}, Not sure hit: {not_sure_count}")
        print("   Consider collecting more positive examples.\n")
    
    return X, y


def train_model():
    """Main training function."""
    print("=" * 70)
    print("BetTML - Betting Prediction Model Training")
    print("=" * 70)
    
    # Set random seed
    tf.random.set_seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)
    
    # Load training data
    X, y = load_training_data()
    
    if X is None or len(X) == 0:
        print("Cannot train without data. Exiting.")
        return
    
    # Check if we have positive examples
    has_positive = np.sum(y) > 0
    if not has_positive:
        print("\n⚠️  WARNING: All training samples are negative examples!")
        print("The model will learn to identify non-sure-hit fixtures only.")
        print("For better predictions, add screenshots to sure_hit/ folder.")
        response = input("\nContinue with training? (y/n): ").strip().lower()
        if response != 'y':
            print("Training cancelled.")
            return
    
    # Split data
    from sklearn.model_selection import train_test_split
    
    X_train, X_val, y_train, y_val = train_test_split(
        X, y,
        test_size=VALIDATION_SPLIT,
        random_state=RANDOM_SEED
    )
    
    print(f"\nTraining set: {len(X_train)} fixtures")
    print(f"Validation set: {len(X_val)} fixtures")
    
    # Build model
    print("\nBuilding model...")
    model = build_betting_model(feature_size=FEATURE_SIZE, num_outputs=len(PREDICTION_CLASSES))
    model = compile_model(model, learning_rate=LEARNING_RATE)
    
    print(model.summary())
    
    # Define callbacks
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=15,
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-6,
            verbose=1
        ),
        keras.callbacks.ModelCheckpoint(
            str(MODEL_PATH),
            monitor='val_auc',
            save_best_only=True,
            verbose=1
        ),
    ]
    
    # Train
    print("\nTraining model...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        callbacks=callbacks,
        verbose=1,
    )
    
    # Save history
    with open(HISTORY_PATH, 'wb') as f:
        pickle.dump(history.history, f)
    
    print("\n" + "=" * 70)
    print("✓ Training completed!")
    print(f"Model saved to: {MODEL_PATH}")
    print(f"Training history saved to: {HISTORY_PATH}")
    print("=" * 70)
    
    # Evaluate
    print("\nEvaluating on validation set...")
    val_loss, val_acc, val_prec, val_rec, val_auc = model.evaluate(X_val, y_val)
    print(f"Validation Loss: {val_loss:.4f}")
    print(f"Validation Accuracy: {val_acc:.4f}")
    print(f"Validation Precision: {val_prec:.4f}")
    print(f"Validation Recall: {val_rec:.4f}")
    print(f"Validation AUC: {val_auc:.4f}")


if __name__ == "__main__":
    train_model()
