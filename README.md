# IoT Object Detection System

A real-time object detection system that combines ESP32 ultrasonic sensor data with YOLOv5 computer vision and voice feedback. The system automatically activates the camera when obstacles are detected within 50cm and provides real-time object detection with voice announcements.

## Features

- **ESP32 Integration**: Ultrasonic sensor data transmission via WiFi
- **Smart Camera Control**: Camera activates only when obstacles detected (< 50cm)
- **YOLOv5 Object Detection**: Real-time computer vision using pre-trained model
- **Voice Feedback**: Text-to-speech conversion for detected objects
- **Web Dashboard**: Modern responsive interface with Tailwind CSS
- **Real-time Updates**: Live camera feed and status monitoring

## System Architecture

```
ESP32 (Ultrasonic Sensor) → WiFi → Flask Server → YOLOv5 → Voice Output
                                    ↓
                              Web Dashboard
```

## Hardware Requirements

- **ESP32 Development Board**
- **HC-SR04 Ultrasonic Sensor**
- **USB Camera** (connected to laptop/computer)
- **WiFi Network** (for ESP32 communication)

## Software Requirements

- **Python 3.8+**
- **Arduino IDE** (for ESP32 programming)
- **Web Browser** (for dashboard access)

## Installation & Setup

### 1. Python Environment Setup

```bash
# Clone or download the project
cd object-detection

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. ESP32 Arduino Code

1. Open Arduino IDE
2. Install ESP32 board package if not already installed
3. Copy the provided Arduino code to a new sketch
4. Update WiFi credentials and server URL
5. Upload to ESP32

### 3. Hardware Connections

#### ESP32 Pin Connections:
- **Trig Pin**: GPIO 12
- **Echo Pin**: GPIO 14
- **VCC**: 5V
- **GND**: GND

### 4. Configuration

#### Update Arduino Code:
```cpp
// WiFi credentials
const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";

// Flask server URL (your computer's IP address)
const char* serverURL = "http://YOUR_COMPUTER_IP:5000/distance";
```

#### Find Your Computer's IP:
- **Windows**: Run `ipconfig` in Command Prompt
- **Mac/Linux**: Run `ifconfig` in Terminal
- Look for your local IP (usually starts with 192.168.x.x or 10.x.x.x)

## Usage

### 1. Start the Flask Server

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000`

### 2. Access the Dashboard

Open your web browser and navigate to:
```
http://localhost:5000
```

### 3. System Operation

1. **ESP32 continuously monitors distance** using ultrasonic sensor
2. **When distance < 50cm**: Camera activates automatically
3. **YOLOv5 processes camera feed** and detects objects
4. **Voice output announces** detected objects
5. **Dashboard displays** real-time status and camera feed

## Dashboard Features

### Main Sections:
- **Live Camera Feed**: Real-time video with object detection overlays
- **Distance Status**: Current ultrasonic sensor reading and obstacle status
- **Detected Objects**: List of objects with confidence scores
- **Voice Controls**: Manual and automatic voice output options
- **System Info**: Status of all system components

### Controls:
- **Speak Objects**: Manually trigger voice announcement
- **Auto-Speak**: Toggle automatic voice output
- **Test Voice**: Test the voice system

## API Endpoints

- `POST /distance` - Receive distance data from ESP32
- `GET /status` - Get current system status
- `POST /speak` - Trigger voice output
- `GET /video_feed` - Live camera stream
- `GET /` - Main dashboard

## Troubleshooting

### Common Issues:

1. **Camera not working**:
   - Ensure USB camera is connected
   - Check camera permissions
   - Try different camera index in `cv2.VideoCapture(0)`

2. **ESP32 not connecting**:
   - Verify WiFi credentials
   - Check server IP address
   - Ensure Flask server is running

3. **YOLOv5 model not loading**:
   - Check internet connection (first run downloads model)
   - Verify PyTorch installation
   - Check available memory

4. **Voice not working**:
   - Ensure audio output is configured
   - Check pygame installation
   - Verify gTTS internet access

### Debug Information:

Check the Flask server console for detailed error messages and system status updates.

## Performance Notes

- **YOLOv5 Model**: Uses `yolov5s` (smallest) for faster inference
- **Camera Resolution**: Optimized for real-time processing
- **Update Frequency**: Status updates every 1 second
- **Distance Threshold**: Configurable in Arduino code (currently 50cm)

## Customization

### Modify Distance Threshold:
```cpp
// In Arduino code, change this line:
if (dist < 50 && dist > 0) {  // Change 50 to desired threshold
```

### Change YOLOv5 Model:
```python
# In app.py, change model size:
model = torch.hub.load('ultralytics/yolov5', 'yolov5m', pretrained=True)  # Medium model
# Options: yolov5n (nano), yolov5s (small), yolov5m (medium), yolov5l (large), yolov5x (extra large)
```

### Adjust Confidence Threshold:
```python
# In app.py, modify confidence threshold:
if conf > 0.5:  # Change 0.5 to desired confidence level (0.0 to 1.0)
```

## Security Considerations

- **Network Security**: Ensure WiFi network is secure
- **Local Access**: Server runs on local network only
- **No Authentication**: Dashboard is accessible to anyone on local network
- **Production Use**: Add authentication and HTTPS for production deployment

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the system.

## Support

For technical support or questions, please check the troubleshooting section or create an issue in the project repository.

---

**Note**: This system is designed for educational and prototyping purposes. For production use, consider adding proper error handling, logging, and security measures.
