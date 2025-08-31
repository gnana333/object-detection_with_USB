#!/usr/bin/env python3
"""
Simple USB Camera Test Script
Run this to test if your USB camera is working properly
"""

import cv2
import time

def test_camera():
    print("🔍 USB Camera Test Script")
    print("=" * 40)
    
    # List all available cameras
    print("\n📹 Scanning for available cameras...")
    available_cameras = []
    
    for i in range(10):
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
                    
                    print(f"✅ Camera {i}: {width}x{height} @ {fps:.1f} FPS")
                    print(f"   Frame shape: {frame.shape}")
                else:
                    print(f"❌ Camera {i}: Opened but cannot read frames")
                cap.release()
            else:
                print(f"❌ Camera {i}: Not accessible")
        except Exception as e:
            print(f"❌ Camera {i}: Error - {e}")
    
    if not available_cameras:
        print("\n❌ No cameras found!")
        print("\nTroubleshooting:")
        print("1. Check if USB camera is properly connected")
        print("2. Install USB camera drivers")
        print("3. Try different USB ports")
        print("4. Restart your computer")
        return False
    
    print(f"\n✅ Found {len(available_cameras)} working camera(s)")
    
    # Test the first available camera
    if available_cameras:
        test_camera_index = available_cameras[0]['index']
        print(f"\n🎥 Testing camera {test_camera_index}...")
        
        cap = cv2.VideoCapture(test_camera_index)
        
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        if not cap.isOpened():
            print("❌ Failed to open camera for testing")
            return False
        
        print("📸 Camera opened successfully! Showing live feed for 10 seconds...")
        print("Press 'q' to quit early or wait for 10 seconds")
        
        start_time = time.time()
        frame_count = 0
        
        while time.time() - start_time < 10:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
            
            frame_count += 1
            
            # Add frame info to the image
            cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Time: {int(time.time() - start_time)}s", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Camera: {test_camera_index}", (10, 110), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            cv2.imshow('USB Camera Test', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        print(f"\n✅ Camera test completed!")
        print(f"   Processed {frame_count} frames")
        print(f"   Average FPS: {frame_count / (time.time() - start_time):.1f}")
        
        return True
    
    return False

if __name__ == "__main__":
    try:
        success = test_camera()
        if success:
            print("\n🎉 USB Camera is working properly!")
            print("You can now run the main application: python app.py")
        else:
            print("\n❌ USB Camera test failed!")
            print("Please fix the camera issues before running the main application.")
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
