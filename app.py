from flask import Flask, render_template, request, jsonify, Response
import cv2
import torch
import numpy as np
import requests
import json
import time
import threading
from gtts import gTTS
import os
import base64
from io import BytesIO
import pygame
import queue

app = Flask(__name__)

# Global variables
camera_active = False
current_distance = 0
detected_objects = []
camera = None
model = None
object_queue = queue.Queue()
voice_queue = queue.Queue()
voice_busy = False

# Initialize pygame mixer for audio
pygame.mixer.init()

# Function to list all available cameras
def list_available_cameras():
    """List all available camera devices"""
    print("\n🔍 Scanning for available cameras...")
    available_cameras = []
    
    for i in range(10):  # Check first 10 indices
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    
                    camera_info = {
                        'index': i,
                        'width': width,
                        'height': height,
                        'fps': fps,
                        'frame_shape': frame.shape
                    }
                    available_cameras.append(camera_info)
                    
                    print(f"   Camera {i}: {width}x{height} @ {fps:.1f} FPS")
                    print(f"      Frame shape: {frame.shape}")
                cap.release()
            else:
                print(f"   Camera {i}: Not accessible")
        except Exception as e:
            print(f"   Camera {i}: Error - {e}")
    
    if available_cameras:
        print(f"\n✅ Found {len(available_cameras)} working camera(s)")
        return available_cameras
    else:
        print("\n❌ No cameras found!")
        return []

# Voice processing function
def process_voice_queue():
    global voice_busy, voice_queue
    while True:
        try:
            if not voice_queue.empty() and not voice_busy:
                voice_busy = True
                text = voice_queue.get()
                print(f"🎤 Speaking: {text}")
                text_to_speech(text)
                voice_busy = False
                voice_queue.task_done()
            time.sleep(0.1)
        except Exception as e:
            print(f"Error in voice queue processing: {e}")
            voice_busy = False
            time.sleep(0.1)

# Manual model download function
def download_model_manually():
    """Download YOLO model manually if automatic download fails"""
    try:
        import urllib.request
        import os
        
        model_url = "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt"
        model_path = "yolov8n.pt"
        
        if not os.path.exists(model_path):
            print("📥 Downloading YOLOv8n model manually...")
            print("This may take a few minutes depending on your internet speed...")
            
            urllib.request.urlretrieve(model_url, model_path)
            print("✅ Model downloaded successfully!")
            return True
        else:
            print("✅ Model file already exists locally")
            return True
    except Exception as e:
        print(f"❌ Manual download failed: {e}")
        return False

# Load YOLOv5 model
def load_yolo_model():
    global model
    
    # First, try to install ultralytics if not available
    try:
        import ultralytics
        print("✅ Ultralytics package found")
    except ImportError:
        print("⚠ Ultralytics package not found. Attempting to install...")
        try:
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "pip", "install", "ultralytics"])
            print("✅ Ultralytics installed successfully")
            import ultralytics
        except Exception as install_error:
            print(f"❌ Failed to install ultralytics: {install_error}")
            print("Please run: pip install ultralytics")
            return False
    
    try:
        print("Loading YOLOv5 model... This may take a few minutes on first run...")
        # Use ultralytics for better compatibility and easier loading
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')  # Use YOLOv8 nano model for faster inference
        print("✅ YOLOv8n model loaded successfully!")
        return True
    except Exception as e:
        print(f"Error loading YOLOv8n model: {e}")
        print("Trying alternative loading method...")
        try:
            model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True, trust_repo=True)
            print("✅ YOLOv5s model loaded successfully using torch.hub!")
            return True
        except Exception as e2:
            print(f"Alternative loading also failed: {e2}")
            print("Trying final fallback method...")
            try:
                # Try to use a pre-downloaded model if available
                import os
                if os.path.exists('yolov8n.pt'):
                    from ultralytics import YOLO
                    model = YOLO('yolov8n.pt')
                    print("✅ Model loaded from local file!")
                    return True
                else:
                    print("❌ No local model file found")
                    model = None
                    return False
            except Exception as e3:
                print(f"Final fallback also failed: {e3}")
                model = None
                return False

# Initialize camera
def init_camera():
    global camera
    try:
        # Try different camera indices to find USB camera
        camera_indices = [0, 1, 2, 3]  # Common USB camera indices
        
        for idx in camera_indices:
            print(f"Trying camera index {idx}...")
            temp_camera = cv2.VideoCapture(idx)
            
            if temp_camera.isOpened():
                # Try to read a frame to verify it's working
                ret, frame = temp_camera.read()
                if ret and frame is not None:
                    print(f"✅ USB Camera found at index {idx}")
                    print(f"   Frame size: {frame.shape}")
                    print(f"   Camera properties:")
                    print(f"   - Width: {temp_camera.get(cv2.CAP_PROP_FRAME_WIDTH)}")
                    print(f"   - Height: {temp_camera.get(cv2.CAP_PROP_FRAME_HEIGHT)}")
                    print(f"   - FPS: {temp_camera.get(cv2.CAP_PROP_FPS)}")
                    
                    # Set USB camera properties for better performance
                    temp_camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    temp_camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    temp_camera.set(cv2.CAP_PROP_FPS, 30)
                    temp_camera.set(cv2.CAP_PROP_AUTOFOCUS, 1)  # Enable autofocus if available
                    
                    camera = temp_camera
                    return True
                else:
                    print(f"   Camera {idx} opened but cannot read frames")
                    temp_camera.release()
            else:
                print(f"   Camera {idx} not accessible")
                temp_camera.release()
        
        print("❌ No working USB camera found!")
        print("Please check:")
        print("1. USB camera is properly connected")
        print("2. USB camera drivers are installed")
        print("3. No other application is using the camera")
        print("4. Try unplugging and reconnecting the USB camera")
        return False
        
    except Exception as e:
        print(f"Error initializing camera: {e}")
        return False

# Text-to-speech function
def text_to_speech(text, filename="output.mp3"):
    try:
        # Create a unique filename to avoid conflicts
        import uuid
        unique_filename = f"output_{uuid.uuid4().hex[:8]}.mp3"
        
        # Generate speech
        tts = gTTS(text=text, lang='en')
        tts.save(unique_filename)
        
        # Play audio using pygame
        pygame.mixer.music.load(unique_filename)
        pygame.mixer.music.play()
        
        # Wait for audio to finish
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
        # Clean up with error handling
        try:
            pygame.mixer.music.unload()  # Unload before removing
            os.remove(unique_filename)
        except Exception as cleanup_error:
            print(f"Warning: Could not clean up audio file {unique_filename}: {cleanup_error}")
            # Try to remove later
            try:
                import threading
                def delayed_cleanup():
                    import time
                    time.sleep(2)  # Wait 2 seconds
                    try:
                        if os.path.exists(unique_filename):
                            os.remove(unique_filename)
                    except:
                        pass
                threading.Thread(target=delayed_cleanup, daemon=True).start()
            except:
                pass
        
        return True
    except Exception as e:
        print(f"Error in text-to-speech: {e}")
        return False

# Object detection function
def detect_objects(frame):
    global model
    if model is None:
        print("Warning: Model not loaded, skipping object detection")
        return frame, []
    
    try:
        # Run YOLO inference
        if hasattr(model, 'predict'):  # Ultralytics YOLO
            results = model.predict(frame, conf=0.5, verbose=False)
            detected = []
            
            if len(results) > 0:
                for result in results:
                    boxes = result.boxes
                    if boxes is not None:
                        for box in boxes:
                            # Get box coordinates
                            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                            
                            # Get confidence and class
                            conf = float(box.conf[0])
                            cls = int(box.cls[0])
                            label = result.names[cls]
                            
                            detected.append({
                                'label': label,
                                'confidence': round(conf, 2),
                                'bbox': [x1, y1, x2, y2]
                            })
                            
                            # Draw bounding box
                            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                            cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            return frame, detected
            
        else:  # Traditional torch.hub YOLOv5
            results = model(frame)
            detected = []
            
            if hasattr(results, 'xyxy') and len(results.xyxy) > 0:
                for det in results.xyxy[0]:
                    x1, y1, x2, y2, conf, cls = det.tolist()
                    if conf > 0.5:  # Confidence threshold
                        label = results.names[int(cls)]
                        detected.append({
                            'label': label,
                            'confidence': round(conf, 2),
                            'bbox': [int(x1), int(y1), int(x2), int(y2)]
                        })
                        
                        # Draw bounding box
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(frame, f"{label} {conf:.2f}", (int(x1), int(y1)-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            return frame, detected
            
    except Exception as e:
        print(f"Error in object detection: {e}")
        import traceback
        traceback.print_exc()
        return frame, []

# Camera feed generator
def generate_frames():
    global camera, camera_active, detected_objects, model
    
    frame_count = 0
    while True:
        if camera_active and camera is not None:
            success, frame = camera.read()
            if not success:
                print("Error reading camera frame")
                break
            else:
                frame_count += 1
                
                # Perform object detection
                if model is not None:
                    processed_frame, objects = detect_objects(frame)
                    
                    # Check if new objects were detected
                    if objects != detected_objects:
                        detected_objects = objects
                        
                        # Auto-announce new detections
                        if objects and not voice_busy:
                            object_names = [obj['label'] for obj in objects]
                            unique_objects = list(set(object_names))
                            
                            if len(unique_objects) == 1:
                                speech_text = f"Detected {unique_objects[0]}"
                            else:
                                speech_text = f"Detected {', '.join(unique_objects[:-1])} and {unique_objects[-1]}"
                            
                            voice_queue.put(speech_text)
                            print(f"🔊 Auto-announcement: {speech_text}")
                    
                    # Debug: Print detection info every 30 frames
                    if frame_count % 30 == 0 and objects:
                        print(f"Frame {frame_count}: Detected {len(objects)} objects")
                        for obj in objects:
                            print(f"  - {obj['label']} (confidence: {obj['confidence']})")
                else:
                    processed_frame = frame
                    detected_objects = []
                    
                    # Add debug text to frame
                    cv2.putText(processed_frame, "Model not loaded - No detection", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                # Convert frame to JPEG
                ret, buffer = cv2.imencode('.jpg', processed_frame)
                if ret:
                    frame_bytes = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        else:
            # Send a placeholder frame when camera is inactive
            placeholder = np.zeros((480, 640, 3), dtype=np.uint8)
            if model is None:
                cv2.putText(placeholder, "Camera Inactive - Model Not Loaded", (50, 200), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                cv2.putText(placeholder, "Check console for model loading errors", (50, 250), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            else:
                cv2.putText(placeholder, "Camera Inactive - No Obstacle Detected", (50, 240), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            ret, buffer = cv2.imencode('.jpg', placeholder)
            if ret:
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.1)

# Route to receive distance data from ESP32
@app.route('/distance', methods=['POST'])
def receive_distance():
    global camera_active, current_distance
    
    try:
        distance = float(request.form.get('distance', 0))
        current_distance = distance
        
        # Update camera status based on distance
        if distance < 50 and distance > 0:
            if not camera_active:
                camera_active = True
                print("Obstacle detected! Activating camera...")
        else:
            if camera_active:
                camera_active = False
                print("Path clear. Deactivating camera...")
        
        return jsonify({'status': 'success', 'distance': distance, 'camera_active': camera_active})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

# Route to get current status
@app.route('/status')
def get_status():
    global camera_active, current_distance, detected_objects, voice_busy
    
    return jsonify({
        'camera_active': camera_active,
        'distance': current_distance,
        'detected_objects': detected_objects,
        'voice_busy': voice_busy,
        'voice_queue_size': voice_queue.qsize()
    })

# Route to trigger voice output
@app.route('/speak', methods=['POST'])
def speak_objects():
    global detected_objects, voice_queue, voice_busy
    
    try:
        if detected_objects:
            # Create speech text
            object_names = [obj['label'] for obj in detected_objects]
            unique_objects = list(set(object_names))
            
            if len(unique_objects) == 1:
                speech_text = f"Detected {unique_objects[0]}"
            else:
                speech_text = f"Detected {', '.join(unique_objects[:-1])} and {unique_objects[-1]}"
            
            # Add to voice queue instead of direct processing
            if not voice_busy:
                voice_queue.put(speech_text)
                print(f"📝 Added to voice queue: {speech_text}")
            else:
                print(f"⏳ Voice busy, skipping: {speech_text}")
            
            return jsonify({'status': 'success', 'speech_text': speech_text})
        else:
            return jsonify({'status': 'no_objects', 'message': 'No objects detected'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# Main dashboard route
@app.route('/')
def dashboard():
    return render_template('dashboard.html')

# Camera feed route
@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), 
                   mimetype='multipart/x-mixed-replace; boundary=frame')

# Route to send data to Arduino (if needed for feedback)
@app.route('/send_to_arduino', methods=['POST'])
def send_to_arduino():
    try:
        data = request.json
        # This would typically send data back to ESP32 if needed
        # For now, just log the data
        print(f"Data to send to Arduino: {data}")
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    print("=== IoT Object Detection System Starting ===")
    
    # First, scan for available cameras
    available_cameras = list_available_cameras()
    
    # Load YOLOv5 model
    model_loaded = load_yolo_model()
    if not model_loaded:
        print("⚠ Model failed to load automatically. Trying manual download...")
        if download_model_manually():
            print("🔄 Retrying model loading after manual download...")
            model_loaded = load_yolo_model()
        
        if not model_loaded:
            print("❌ WARNING: Model failed to load. Object detection will not work!")
            print("Please check your internet connection and try again.")
            print("You can still test the camera and ESP32 communication.")
            print("\nTroubleshooting steps:")
            print("1. Run: pip install ultralytics")
            print("2. Run: pip install torch torchvision")
            print("3. Check internet connection")
            print("4. Ensure sufficient disk space")
    
    # Initialize camera
    if available_cameras:
        if len(available_cameras) > 1:
            print(f"\n📹 Multiple cameras found. Using the first working one (index {available_cameras[0]['index']})")
            print("If you want to use a different camera, modify the camera index in the code.")
        
        camera_loaded = init_camera()
        if not camera_loaded:
            print("❌ WARNING: Camera failed to initialize!")
            print("Please check your USB camera connection.")
    else:
        print("❌ WARNING: No cameras detected!")
        print("Please check your USB camera connection and drivers.")
        camera_loaded = False
    
    print("\nStarting Flask server...")
    print("Make sure your ESP32 is configured with the correct server URL")
    print("Server will be available at http://localhost:5000")
    print("Dashboard will be available at http://localhost:5000")
    
    if model_loaded and camera_loaded:
        print("✅ System ready with full functionality!")
    elif model_loaded:
        print("⚠ System ready but camera not available")
    elif camera_loaded:
        print("⚠ System ready but object detection not available")
    else:
        print("⚠ System starting with limited functionality")
    
    print("=============================================")
    
    # Start voice processing thread
    print("🎤 Starting voice processing thread...")
    voice_thread = threading.Thread(target=process_voice_queue, daemon=True)
    voice_thread.start()
    print("✅ Voice processing thread started")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
