#!/bin/bash

echo "========================================"
echo "IoT Object Detection System Setup"
echo "========================================"
echo

echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python 3.8+ using your package manager"
    exit 1
fi

echo "Python found! Creating virtual environment..."
python3 -m venv venv

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo
echo "To start the system:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Run: python app.py"
echo "3. Open browser to: http://localhost:5000"
echo
echo "Make sure to:"
echo "- Update WiFi credentials in esp32_arduino_code.ino"
echo "- Update server URL with your computer's IP address"
echo "- Connect USB camera to your computer"
echo "- Upload Arduino code to ESP32"
echo

# Make the script executable
chmod +x install.sh
