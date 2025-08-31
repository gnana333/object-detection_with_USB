# Configuration file for IoT Object Detection System

# ESP32 Configuration
ESP32_CONFIG = {
    'distance_threshold': 50,  # Distance in cm to trigger camera activation
    'update_interval': 500,    # Update interval in milliseconds
    'wifi_timeout': 10000,     # WiFi connection timeout in milliseconds
}

# YOLOv5 Configuration
YOLO_CONFIG = {
    'model_size': 'yolov5s',           # Model size: yolov5n, yolov5s, yolov5m, yolov5l, yolov5x
    'confidence_threshold': 0.5,        # Minimum confidence for object detection (0.0 to 1.0)
    'iou_threshold': 0.45,             # Non-maximum suppression IoU threshold
    'max_detections': 100,             # Maximum number of detections per image
}

# Camera Configuration
CAMERA_CONFIG = {
    'camera_index': 0,                 # Camera device index (0 for default camera)
    'frame_width': 640,                # Frame width for processing
    'frame_height': 480,               # Frame height for processing
    'fps': 30,                         # Target frames per second
    'auto_focus': True,                # Enable auto-focus if available
}

# Voice Configuration
VOICE_CONFIG = {
    'language': 'en',                   # Language for text-to-speech
    'speak_rate': 1.0,                 # Speech rate multiplier
    'auto_speak': True,                # Enable automatic voice output
    'speak_interval': 3,               # Minimum seconds between voice outputs
}

# Flask Server Configuration
SERVER_CONFIG = {
    'host': '0.0.0.0',                 # Server host (0.0.0.0 for all interfaces)
    'port': 5000,                      # Server port
    'debug': True,                      # Enable debug mode
    'threaded': True,                   # Enable threading for multiple requests
    'secret_key': 'your-secret-key-here',  # Secret key for Flask sessions
}

# Dashboard Configuration
DASHBOARD_CONFIG = {
    'update_interval': 1000,           # Dashboard update interval in milliseconds
    'max_objects_display': 10,         # Maximum objects to display in dashboard
    'enable_audio_visualization': True, # Enable audio waveform visualization
    'theme': 'light',                  # Dashboard theme: 'light' or 'dark'
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',                    # Logging level: DEBUG, INFO, WARNING, ERROR
    'file': 'system.log',               # Log file name
    'max_size': 10485760,              # Maximum log file size in bytes (10MB)
    'backup_count': 5,                 # Number of backup log files
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    'enable_gpu': True,                 # Enable GPU acceleration if available
    'batch_size': 1,                   # Batch size for YOLOv5 inference
    'enable_tensorrt': False,          # Enable TensorRT optimization
    'memory_fraction': 0.8,            # GPU memory fraction to use
}

# Security Configuration
SECURITY_CONFIG = {
    'enable_cors': True,                # Enable Cross-Origin Resource Sharing
    'allowed_origins': ['*'],           # Allowed origins for CORS
    'rate_limit': 100,                  # Rate limit per minute per IP
    'enable_https': False,              # Enable HTTPS (requires SSL certificates)
}

# Notification Configuration
NOTIFICATION_CONFIG = {
    'enable_email': False,              # Enable email notifications
    'enable_sms': False,                # Enable SMS notifications
    'enable_push': False,               # Enable push notifications
    'notification_threshold': 0.8,      # Confidence threshold for notifications
}

# Data Storage Configuration
STORAGE_CONFIG = {
    'save_detections': True,            # Save detection results to file
    'save_images': False,               # Save detected object images
    'database_enabled': False,          # Enable database storage
    'backup_interval': 3600,           # Backup interval in seconds
}

# Network Configuration
NETWORK_CONFIG = {
    'timeout': 30,                      # Network timeout in seconds
    'retry_attempts': 3,                # Number of retry attempts for failed requests
    'enable_proxy': False,              # Enable proxy support
    'proxy_url': None,                  # Proxy URL if enabled
}

# Development Configuration
DEV_CONFIG = {
    'enable_hot_reload': True,          # Enable hot reload for development
    'enable_profiling': False,          # Enable performance profiling
    'enable_mock_data': False,          # Enable mock data for testing
    'enable_debug_endpoints': True,     # Enable debug API endpoints
}

# Export all configurations
def get_all_configs():
    """Return all configuration dictionaries"""
    return {
        'ESP32_CONFIG': ESP32_CONFIG,
        'YOLO_CONFIG': YOLO_CONFIG,
        'CAMERA_CONFIG': CAMERA_CONFIG,
        'VOICE_CONFIG': VOICE_CONFIG,
        'SERVER_CONFIG': SERVER_CONFIG,
        'DASHBOARD_CONFIG': DASHBOARD_CONFIG,
        'LOGGING_CONFIG': LOGGING_CONFIG,
        'PERFORMANCE_CONFIG': PERFORMANCE_CONFIG,
        'SECURITY_CONFIG': SECURITY_CONFIG,
        'NOTIFICATION_CONFIG': NOTIFICATION_CONFIG,
        'STORAGE_CONFIG': STORAGE_CONFIG,
        'NETWORK_CONFIG': NETWORK_CONFIG,
        'DEV_CONFIG': DEV_CONFIG,
    }

# Configuration validation
def validate_configs():
    """Validate all configuration values"""
    errors = []
    
    # Validate ESP32 config
    if ESP32_CONFIG['distance_threshold'] <= 0:
        errors.append("Distance threshold must be positive")
    
    # Validate YOLO config
    if not 0 <= YOLO_CONFIG['confidence_threshold'] <= 1:
        errors.append("Confidence threshold must be between 0 and 1")
    
    # Validate camera config
    if CAMERA_CONFIG['frame_width'] <= 0 or CAMERA_CONFIG['frame_height'] <= 0:
        errors.append("Frame dimensions must be positive")
    
    # Validate server config
    if not 1 <= SERVER_CONFIG['port'] <= 65535:
        errors.append("Port must be between 1 and 65535")
    
    return errors

# Print configuration summary
def print_config_summary():
    """Print a summary of current configuration"""
    print("=== IoT Object Detection System Configuration ===")
    print(f"Distance Threshold: {ESP32_CONFIG['distance_threshold']} cm")
    print(f"YOLOv5 Model: {YOLO_CONFIG['model_size']}")
    print(f"Confidence Threshold: {YOLO_CONFIG['confidence_threshold']}")
    print(f"Server: {SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}")
    print(f"Camera: {CAMERA_CONFIG['frame_width']}x{CAMERA_CONFIG['frame_height']} @ {CAMERA_CONFIG['fps']}fps")
    print(f"Auto-speak: {VOICE_CONFIG['auto_speak']}")
    print("================================================")

if __name__ == "__main__":
    # Print configuration summary when run directly
    print_config_summary()
    
    # Validate configurations
    errors = validate_configs()
    if errors:
        print("\nConfiguration Errors:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\nAll configurations are valid!")
