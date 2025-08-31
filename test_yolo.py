#!/usr/bin/env python3
"""
Test script for YOLO model loading and object detection
Run this to check if your system can load the YOLO model properly
"""

import cv2
import numpy as np
import time

def test_camera():
    """Test if camera can be accessed"""
    print("Testing camera access...")
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Camera not accessible")
            return False
        
        ret, frame = cap.read()
        if not ret:
            print("❌ Cannot read from camera")
            cap.release()
            return False
        
        print(f"✅ Camera working - Frame shape: {frame.shape}")
        cap.release()
        return True
    except Exception as e:
        print(f"❌ Camera error: {e}")
        return False

def test_yolo_ultralytics():
    """Test YOLO model loading using ultralytics"""
    print("\nTesting YOLO model loading (ultralytics)...")
    try:
        from ultralytics import YOLO
        print("✅ Ultralytics imported successfully")
        
        print("Loading YOLOv8n model...")
        model = YOLO('yolov8n.pt')
        print("✅ YOLOv8n model loaded successfully")
        
        # Test inference on a dummy image
        dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
        print("Testing inference on dummy image...")
        
        results = model.predict(dummy_image, conf=0.5, verbose=False)
        print(f"✅ Inference successful - Results: {len(results)}")
        
        return model
    except Exception as e:
        print(f"❌ Ultralytics YOLO error: {e}")
        return None

def test_yolo_torchhub():
    """Test YOLO model loading using torch.hub"""
    print("\nTesting YOLO model loading (torch.hub)...")
    try:
        import torch
        print("✅ PyTorch imported successfully")
        
        print("Loading YOLOv5s model...")
        model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True, trust_repo=True)
        print("✅ YOLOv5s model loaded successfully")
        
        # Test inference on a dummy image
        dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
        print("Testing inference on dummy image...")
        
        results = model(dummy_image)
        print(f"✅ Inference successful - Results shape: {results.xyxy[0].shape}")
        
        return model
    except Exception as e:
        print(f"❌ Torch.hub YOLO error: {e}")
        return None

def test_object_detection(model, model_type="ultralytics"):
    """Test object detection on camera feed"""
    print(f"\nTesting object detection with {model_type} model...")
    
    if model is None:
        print("❌ No model available for testing")
        return False
    
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Camera not accessible for testing")
            return False
        
        print("Starting camera feed for 5 seconds...")
        print("Show some objects to the camera!")
        
        start_time = time.time()
        frame_count = 0
        
        while time.time() - start_time < 5:
            ret, frame = cap.read()
            if not ret:
                continue
            
            frame_count += 1
            
            # Perform detection
            if model_type == "ultralytics":
                results = model.predict(frame, conf=0.5, verbose=False)
                detected_objects = []
                
                if len(results) > 0:
                    for result in results:
                        boxes = result.boxes
                        if boxes is not None:
                            for box in boxes:
                                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                                conf = float(box.conf[0])
                                cls = int(box.cls[0])
                                label = result.names[cls]
                                
                                detected_objects.append({
                                    'label': label,
                                    'confidence': conf,
                                    'bbox': [int(x1), int(y1), int(x2), int(y2)]
                                })
                                
                                # Draw bounding box
                                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                                cv2.putText(frame, f"{label} {conf:.2f}", (int(x1), int(y1)-10), 
                                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            else:
                results = model(frame)
                detected_objects = []
                
                if hasattr(results, 'xyxy') and len(results.xyxy) > 0:
                    for det in results.xyxy[0]:
                        x1, y1, x2, y2, conf, cls = det.tolist()
                        if conf > 0.5:
                            label = results.names[int(cls)]
                            detected_objects.append({
                                'label': label,
                                'confidence': conf,
                                'bbox': [int(x1), int(y1), int(x2), int(y2)]
                            })
                            
                            # Draw bounding box
                            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                            cv2.putText(frame, f"{label} {conf:.2f}", (int(x1), int(y1)-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Display frame
            cv2.imshow('YOLO Test', frame)
            
            # Print detection info every 30 frames
            if frame_count % 30 == 0 and detected_objects:
                print(f"Frame {frame_count}: Detected {len(detected_objects)} objects")
                for obj in detected_objects:
                    print(f"  - {obj['label']} (confidence: {obj['confidence']:.2f})")
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"✅ Object detection test completed - Processed {frame_count} frames")
        return True
        
    except Exception as e:
        print(f"❌ Object detection test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("=== YOLO Model and Object Detection Test ===")
    print("This script will test your system's ability to:")
    print("1. Access the camera")
    print("2. Load YOLO models")
    print("3. Perform object detection")
    print("=" * 50)
    
    # Test camera
    camera_ok = test_camera()
    
    # Test YOLO models
    ultralytics_model = test_yolo_ultralytics()
    torchhub_model = test_yolo_torchhub()
    
    # Choose the best available model
    if ultralytics_model:
        best_model = ultralytics_model
        model_type = "ultralytics"
        print("\n✅ Using ultralytics YOLO model")
    elif torchhub_model:
        best_model = torchhub_model
        model_type = "torchhub"
        print("\n✅ Using torch.hub YOLO model")
    else:
        best_model = None
        model_type = None
        print("\n❌ No YOLO models could be loaded")
    
    # Test object detection if we have a model and camera
    if best_model and camera_ok:
        test_object_detection(best_model, model_type)
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY:")
    print(f"Camera: {'✅ Working' if camera_ok else '❌ Failed'}")
    print(f"YOLO Model: {'✅ Loaded' if best_model else '❌ Failed'}")
    
    if best_model:
        print(f"Model Type: {model_type}")
        print("✅ Your system is ready for object detection!")
    else:
        print("❌ Please check the error messages above")
        print("Common issues:")
        print("- Internet connection required for first model download")
        print("- Sufficient disk space for model files")
        print("- Compatible Python packages")
    
    print("=" * 50)

if __name__ == "__main__":
    main()
