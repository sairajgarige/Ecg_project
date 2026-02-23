@echo off
REM ============================================================================
REM ECG Heart Disease Classifier - Installation Script for Windows
REM ============================================================================
REM This script automates the setup process for the ECG classifier project
REM ============================================================================

echo.
echo ============================================================================
echo   ECG Heart Disease Classifier - Setup Script
echo ============================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python is installed

REM Check if pip is available
pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] pip is not available
    pause
    exit /b 1
)

echo [OK] pip is available

REM Check if MySQL is installed
mysql --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] MySQL might not be installed or not in PATH
    echo Please install MySQL from https://dev.mysql.com/downloads/mysql/
    echo.
)

REM Create virtual environment
echo.
echo [STEP 1] Creating virtual environment...
if exist env (
    echo Virtual environment already exists. Skipping creation.
) else (
    python -m venv env
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

REM Activate virtual environment
echo.
echo [STEP 2] Activating virtual environment...
call env\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Upgrade pip
echo.
echo [STEP 3] Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo [WARNING] Failed to upgrade pip, continuing anyway...
)

REM Install requirements
echo.
echo [STEP 4] Installing Python packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install requirements
    echo Try running: pip install -r requirements.txt
    pause
    exit /b 1
)
echo [OK] All packages installed

REM Create .env file if it doesn't exist
echo.
echo [STEP 5] Setting up configuration...
if exist .env (
    echo .env file already exists
) else (
    echo Creating .env from template...
    copy .env.example .env
    echo [OK] .env file created (update with your MySQL credentials)
)

REM Summary
echo.
echo ============================================================================
echo   Setup Complete!
echo ============================================================================
echo.
echo Next steps:
echo.
echo 1. Configure Database:
echo    - Update credentials in .env file if needed
echo    - Run: mysql -u root -p ^< database.sql
echo.
echo 2. Download Dataset:
echo    - Get from: https://www.kaggle.com/datasets/shayanfazeli/heartbeat
echo    - Extract mitbih_train.csv to project root
echo.
echo 3. Train Model:
echo    - Activate virtual environment: .\env\Scripts\activate
echo    - Run: python model/train_model.py
echo.
echo 4. Start Server:
echo    - Run: python app.py
echo    - Open: http://localhost:5000
echo.
echo ============================================================================
echo.
pause
