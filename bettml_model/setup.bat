@echo off
REM BetTML Quick Setup Script for Windows

echo ========================================================
echo BetTML - Betting Pattern Detection Model
echo ========================================================
echo.

REM Check if venv exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements if needed
echo Installing/updating dependencies...
pip install -r requirements.txt > nul 2>&1

echo.
echo ========================================================
echo ✓ Setup complete! Virtual environment activated.
echo ========================================================
echo.
echo Next steps:
echo   1. Organize your screenshots in data/raw/
echo   2. Run: python src/train.py
echo   3. Run: python src/predict.py
echo.
cmd /k
