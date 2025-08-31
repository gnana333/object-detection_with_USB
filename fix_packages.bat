@echo off
echo ========================================
echo Fixing Missing Packages for YOLO
echo ========================================
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing required packages...
echo.

echo Installing ultralytics...
pip install ultralytics --upgrade

echo.
echo Installing PyTorch...
pip install torch torchvision --upgrade

echo.
echo Installing other dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo Package Installation Complete!
echo ========================================
echo.
echo Now you can run:
echo python app.py
echo.
echo The system should now be able to load YOLO models.
echo.
pause
