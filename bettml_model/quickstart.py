"""Quick start guide for BetTML project."""

import os
import sys
from pathlib import Path

def print_banner():
    """Print project banner."""
    print("\n" + "=" * 70)
    print("  BetTML - Betting Pattern Detection Model (Educational Project)")
    print("=" * 70)

def check_setup():
    """Check if project is properly set up."""
    print("\n📋 Checking project setup...\n")
    
    # Check directories
    required_dirs = ['data/raw', 'models', 'src', 'notebooks']
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        status = "✓" if dir_path.exists() else "✗"
        print(f"{status} {dir_name}")
    
    # Check Python files
    required_files = ['src/config.py', 'src/train.py', 'src/predict.py', 'src/model.py']
    print()
    for file_name in required_files:
        file_path = Path(file_name)
        status = "✓" if file_path.exists() else "✗"
        print(f"{status} {file_name}")

def print_next_steps():
    """Print next steps."""
    print("\n" + "=" * 70)
    print("📚 NEXT STEPS:")
    print("=" * 70)
    
    print("""
1. SET UP PYTHON ENVIRONMENT:
   python -m venv venv
   venv\\Scripts\\activate  (Windows) or source venv/bin/activate (Mac/Linux)

2. INSTALL DEPENDENCIES:
   pip install -r requirements.txt

3. ORGANIZE YOUR DATA:
   Place screenshots in data/raw/ organized by class:
   - data/raw/sure_hit/
   - data/raw/likely_hit/
   - data/raw/no_pattern/
   
   Recommended: 2000+ images per class for good accuracy

4. TRAIN THE MODEL:
   python src/train.py

5. MAKE PREDICTIONS:
   python src/predict.py

6. EXPLORE WITH JUPYTER (Optional):
   jupyter notebook notebooks/exploration.ipynb

📖 For more details, see README.md

⚠️  IMPORTANT REMINDERS:
   ✓ This is an educational machine learning project
   ✓ Use for learning purposes only
   ✓ Do not rely solely on model predictions for important decisions
   ✓ No model prediction is 100% guaranteed

""")

if __name__ == "__main__":
    print_banner()
    check_setup()
    print_next_steps()
