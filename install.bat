@echo off
echo ========================================
echo IoT Object Detection System Setup
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found! Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To start the system:
echo 1. Activate virtual environment: venv\Scripts\activate.bat
echo 2. Run: python app.py
echo 3. Open browser to: http://localhost:5000
echo.
echo Make sure to:
echo - Update WiFi credentials in esp32_arduino_code.ino
echo - Update server URL with your computer's IP address
echo - Connect USB camera to your computer
echo - Upload Arduino code to ESP32
echo.
pause
