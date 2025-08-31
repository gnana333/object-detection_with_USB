# Troubleshooting Guide - YOLO Object Detection Issues

## Problem: Camera Activates but No Objects Detected

If your camera is activating when obstacles are detected (distance < 50cm) but YOLO is not detecting any objects, follow these steps:

### 1. Run the Test Script First

```bash
# Make sure you're in your virtual environment
python test_yolo.py
```

This will help identify where the problem is occurring.

### 2. Common Issues and Solutions

#### Issue 1: Model Not Loading
**Symptoms:**
- Console shows "Model failed to load" or similar errors
- Dashboard shows "Model not loaded - No detection" on camera feed

**Solutions:**
```bash
# Check if ultralytics is installed
pip install ultralytics --upgrade

# Check if PyTorch is installed
pip install torch torchvision --upgrade

# Clear any cached models
rm -rf ~/.cache/ultralytics/
rm -rf ~/.cache/torch/
```

#### Issue 2: Internet Connection Required
**Symptoms:**
- Model loading fails with network errors
- First run takes a long time or fails

**Solutions:**
- Ensure stable internet connection for first model download
- Models are downloaded automatically on first use
- YOLOv8n is ~6MB, YOLOv5s is ~14MB

#### Issue 3: Camera Access Issues
**Symptoms:**
- Camera shows black screen or error
- "Camera not accessible" errors

**Solutions:**
```bash
# Test camera access
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera accessible:', cap.isOpened()); cap.release()"

# Try different camera indices
# In app.py, change: cv2.VideoCapture(0) to cv2.VideoCapture(1) or cv2.VideoCapture(2)
```

#### Issue 4: Memory Issues
**Symptoms:**
- Model loads but inference fails
- System becomes slow or crashes

**Solutions:**
```bash
# Use smaller model
# In app.py, change: YOLO('yolov8n.pt') to YOLO('yolov8n.pt')

# Reduce frame resolution
# In app.py, modify camera settings
```

### 3. Step-by-Step Debugging

#### Step 1: Check Console Output
When you run `python app.py`, look for:
```
=== IoT Object Detection System Starting ===
Loading YOLOv5 model... This may take a few minutes on first run...
✅ YOLOv5 model loaded successfully!
✓ System ready with full functionality!
```

If you see warnings or errors, note them down.

#### Step 2: Check Model Loading
Look for these messages in console:
- ✅ YOLOv5 model loaded successfully!
- ❌ Model failed to load
- WARNING: Model failed to load. Object detection will not work!

#### Step 3: Check Camera Initialization
Look for:
- ✅ Camera initialized successfully!
- ❌ Error: Could not open camera

#### Step 4: Test Individual Components
```bash
# Test 1: Camera only
python -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    ret, frame = cap.read()
    print(f'Camera OK: {frame.shape}')
    cap.release()
else:
    print('Camera failed')
"

# Test 2: YOLO model only
python -c "
try:
    from ultralytics import YOLO
    model = YOLO('yolov8n.pt')
    print('YOLO model loaded successfully')
except Exception as e:
    print(f'YOLO error: {e}')
"
```

### 4. Alternative Solutions

#### Solution 1: Use Different YOLO Model
If YOLOv8n doesn't work, try YOLOv5s:
```python
# In app.py, change this line:
model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True, trust_repo=True)
```

#### Solution 2: Manual Model Download
```bash
# Download model manually
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

# Or use curl
curl -L https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -o yolov8n.pt
```

#### Solution 3: Check Python Version
```bash
python --version
# Should be Python 3.8 or higher
```

### 5. Environment Issues

#### Virtual Environment Problems
```bash
# Recreate virtual environment
deactivate  # if active
rm -rf venv/
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate.bat  # Windows

# Reinstall packages
pip install -r requirements.txt
```

#### Package Conflicts
```bash
# Check for conflicts
pip check

# Install specific versions
pip install ultralytics==8.0.196
pip install torch==2.0.1 torchvision==0.15.2
```

### 6. System Requirements

#### Minimum Requirements
- **RAM**: 4GB (8GB recommended)
- **Storage**: 2GB free space for models
- **Python**: 3.8+
- **OS**: Windows 10+, macOS 10.14+, Ubuntu 18.04+

#### Recommended Requirements
- **RAM**: 8GB+
- **Storage**: 5GB+ free space
- **GPU**: NVIDIA GPU with CUDA support (optional but recommended)

### 7. Still Having Issues?

If none of the above solutions work:

1. **Check the console output** for specific error messages
2. **Run the test script** and share the output
3. **Check your system resources** (RAM, disk space)
4. **Verify internet connection** for model downloads
5. **Try a different camera** if available

### 8. Quick Fix Commands

```bash
# Complete reset and reinstall
deactivate
rm -rf venv/
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate.bat on Windows
pip install --upgrade pip
pip install -r requirements.txt

# Test the system
python test_yolo.py
python app.py
```

### 9. Contact Information

If you're still experiencing issues:
1. Check the console output for error messages
2. Run `python test_yolo.py` and note the results
3. Check your system meets the minimum requirements
4. Ensure stable internet connection for first run

Remember: The first run may take several minutes to download the YOLO model. Subsequent runs will be much faster.
