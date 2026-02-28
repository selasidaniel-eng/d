"""Prediction script for identifying sure-hit fixtures in new screenshots."""

import os
import numpy as np
from pathlib import Path
import tensorflow as tf
from tensorflow import keras

from config import MODEL_PATH, PREDICTION_CLASSES, CONFIDENCE_THRESHOLD
from ocr_extractor import FixtureExtractor
from feature_extractor import FeatureExtractor


def load_trained_model(model_path=MODEL_PATH):
    """Load the trained model."""
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model not found at {model_path}")
    model = keras.models.load_model(model_path)
    return model


def predict_on_screenshot(model, image_path, confidence_threshold=CONFIDENCE_THRESHOLD):
    """
    Make predictions on a betting screenshot.
    
    Pipeline: Screenshot → OCR → Extract Fixtures → Features → Predictions
    
    Args:
        model: Trained Keras model
        image_path: Path to betting screenshot
        confidence_threshold: Minimum confidence for predictions
        
    Returns:
        Dictionary with fixture predictions
    """
    try:
        # Step 1: Extract fixtures from screenshot
        extractor = FixtureExtractor()
        fixtures = extractor.extract_from_screenshot(image_path)
        
        if not fixtures:
            return {
                "error": "No fixtures found in screenshot",
                "image": image_path,
                "fixtures": []
            }
        
        # Step 2: Convert to features
        feature_extractor = FeatureExtractor()
        feature_batch = feature_extractor.batch_extract(fixtures)
        
        # Step 3: Make predictions
        predictions = model.predict(feature_batch, verbose=0)
        
        # Step 4: Format results
        class_names = list(PREDICTION_CLASSES.values())
        results = []
        
        for i, fixture in enumerate(fixtures):
            fixture_predictions = predictions[i]
            high_conf_preds = {}
            
            # Only include predictions above threshold
            for class_idx, class_name in enumerate(class_names):
                if fixture_predictions[class_idx] > confidence_threshold:
                    high_conf_preds[class_name] = float(fixture_predictions[class_idx])
            
            # Only add fixtures with high-confidence predictions
            if high_conf_preds:
                result = {
                    'fixture_id': fixture.get('id'),
                    'team1': fixture.get('team1'),
                    'team2': fixture.get('team2'),
                    'odds': fixture.get('odds', []),
                    'predictions': high_conf_preds,
                    'all_scores': {
                        class_names[j]: float(fixture_predictions[j]) 
                        for j in range(len(class_names))
                    }
                }
                results.append(result)
        
        return {
            "image": image_path,
            "total_fixtures": len(fixtures),
            "sure_hits": len(results),
            "fixtures": results,
            "error": None
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "image": image_path,
            "fixtures": []
        }


def predict_on_folder(model, folder_path, confidence_threshold=CONFIDENCE_THRESHOLD):
    """
    Make predictions on all screenshots in a folder.
    
    Args:
        model: Trained Keras model
        folder_path: Path to folder containing screenshots
        confidence_threshold: Minimum confidence for predictions
        
    Returns:
        Summary of all predictions
    """
    screenshot_files = [f for f in os.listdir(folder_path)
                       if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    print(f"Processing {len(screenshot_files)} screenshots from {folder_path}\\n")
    
    all_fixtures = []
    total_processed = 0
    
    for filename in screenshot_files:
        filepath = os.path.join(folder_path, filename)
        result = predict_on_screenshot(model, filepath, confidence_threshold)
        
        if result['error']:
            print(f"✗ {filename}: {result['error']}")
        else:
            sure_hits = result['sure_hits']
            total_processed += result['total_fixtures']
            
            if sure_hits > 0:
                print(f"✓ {filename}: {sure_hits} sure hit fixture(s) found!")
                for fixture in result['fixtures']:
                    all_fixtures.append(fixture)
            else:
                print(f"  {filename}: No high-confidence predictions")
    
    return {
        'total_screenshots': len(screenshot_files),
        'total_fixtures_analyzed': total_processed,
        'sure_hit_fixtures': len(all_fixtures),
        'fixtures': all_fixtures
    }


def interactive_predict():
    """Interactive prediction mode."""
    print("=" * 70)
    print("BetTML - Betting Prediction Mode")
    print("=" * 70)
    
    # Load model
    try:
        model = load_trained_model()
        print("✓ Model loaded successfully!\\n")
    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        print("Please train the model first using: python train.py")
        return
    
    while True:
        print("\\nOptions:")
        print("1. Predict on single screenshot")
        print("2. Predict on folder")
        print("3. Exit")
        
        choice = input("\\nEnter choice (1-3): ").strip()
        
        if choice == "1":
            image_path = input("Enter screenshot path: ").strip()
            if os.path.exists(image_path):
                result = predict_on_screenshot(model, image_path)
                
                if result['error']:
                    print(f"\\nError: {result['error']}")
                else:
                    print(f"\\n{'='*70}")
                    print(f"Screenshot: {result['image']}")
                    print(f"Total fixtures found: {result['total_fixtures']}")
                    print(f"Sure hit fixtures: {result['sure_hits']}")
                    
                    if result['fixtures']:
                        print("\\n🎯 SURE HIT FIXTURES:")
                        for fixture in result['fixtures']:
                            print(f"\\n  {fixture['team1']} vs {fixture['team2']}")
                            print(f"  Odds: {fixture['odds']}")
                            for pred_name, confidence in fixture['predictions'].items():
                                print(f"    ✓ {pred_name}: {confidence:.2%}")
                    
                    print(f"\\n{'='*70}")
            else:
                print("✗ File not found!")
        
        elif choice == "2":
            folder_path = input("Enter folder path: ").strip()
            if os.path.isdir(folder_path):
                threshold = input("Enter confidence threshold (default 0.7): ").strip()
                threshold = float(threshold) if threshold else CONFIDENCE_THRESHOLD
                
                summary = predict_on_folder(model, folder_path, threshold)
                
                print(f"\\n{'='*70}")
                print("PREDICTION SUMMARY:")
                print(f"  Screenshots processed: {summary['total_screenshots']}")
                print(f"  Total fixtures analyzed: {summary['total_fixtures_analyzed']}")
                print(f"  Sure hit fixtures: {summary['sure_hit_fixtures']}")
                
                if summary['fixtures']:
                    print(f"\\n{'='*70}")
                    print("🎯 ALL SURE HIT FIXTURES:")
                    for fixture in summary['fixtures']:
                        print(f"\\n  {fixture['team1']} vs {fixture['team2']}")
                        print(f"  Odds: {fixture['odds']}")
                        for pred_name, confidence in fixture['predictions'].items():
                            print(f"    ✓ {pred_name}: {confidence:.2%}")
                
                print(f"\\n{'='*70}")
            else:
                print("✗ Folder not found!")
        
        elif choice == "3":
            print("Exiting...")
            break
        
        else:
            print("Invalid choice!")


if __name__ == "__main__":
    interactive_predict()
