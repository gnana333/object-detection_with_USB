#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// WiFi credentials - UPDATE THESE WITH YOUR ACTUAL VALUES
const char* ssid = "gnana";  // Replace with your WiFi name
const char* password = "123456789";  // Replace with your WiFi password

// Flask server details - UPDATE THIS WITH YOUR LAPTOP'S IP
const char* serverURL = "http://10.71.220.195:5000/distance";  // Your laptop's IP from Flask logs

// Ultrasonic sensor pins
const int trigPin = 12;
const int echoPin = 14;

// Variables for distance calculation
long duration;
float distance;

// Timing variables
unsigned long previousMillis = 0;
const long interval = 500; // Send data every 500ms

// Status variables
bool obstacleDetected = false;
bool cameraActive = false;
String lastDetectedObjects = "";

// JSON document for data transmission
DynamicJsonDocument jsonDoc(1024);

void setup() {
  Serial.begin(115200);
  
  // Initialize ultrasonic sensor pins
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  
  // Connect to WiFi
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println();
  Serial.println("WiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
  Serial.println("ESP32 Obstacle Detection System Ready");
  Serial.println("=====================================");
}

void loop() {
  unsigned long currentMillis = millis();
  
  // Read distance every interval
  if (currentMillis - previousMillis >= interval) {
    previousMillis = currentMillis;
    
    // Measure distance
    distance = measureDistance();
    
    // Print to serial for debugging
    Serial.print("Distance: ");
    Serial.print(distance);
    Serial.println(" cm");
    
    // Check obstacle status
    bool newObstacleStatus = (distance < 50 && distance > 0);
    
    // Update status if changed
    if (newObstacleStatus != obstacleDetected) {
      obstacleDetected = newObstacleStatus;
      if (obstacleDetected) {
        Serial.println("*** OBSTACLE DETECTED - Camera should be active ***");
        Serial.println("*** Starting object detection system ***");
      } else {
        Serial.println("Path clear - Camera deactivated");
        Serial.println("Object detection system stopped");
      }
    }
    
    // Send data to Flask server
    if (WiFi.status() == WL_CONNECTED) {
      sendDistanceData(distance);
    } else {
      Serial.println("WiFi disconnected, attempting to reconnect...");
      WiFi.begin(ssid, password);
    }
    
    // Print system status
    printSystemStatus();
  }
}

float measureDistance() {
  // Clear the trigPin
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  
  // Set the trigPin HIGH for 10 microseconds
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  
  // Read the echoPin, returns the sound wave travel time in microseconds
  duration = pulseIn(echoPin, HIGH);
  
  // Calculate distance in cm (speed of sound = 343 m/s)
  float dist = duration * 0.034 / 2;
  
  // Filter out invalid readings
  if (dist > 400 || dist < 2) {
    return -1; // Invalid reading
  }
  
  return dist;
}

void sendDistanceData(float dist) {
  HTTPClient http;
  http.begin(serverURL);
  http.addHeader("Content-Type", "application/x-www-form-urlencoded");
  
  // Prepare POST data
  String postData = "distance=" + String(dist);
  
  // Send POST request
  int httpResponseCode = http.POST(postData);
  
  if (httpResponseCode > 0) {
    String response = http.getString();
    Serial.print("HTTP Response: ");
    Serial.println(httpResponseCode);
    
    // Parse response if it contains JSON data
    if (response.length() > 0) {
      parseServerResponse(response);
    }
  } else {
    Serial.print("Error sending data: ");
    Serial.println(httpResponseCode);
  }
  
  http.end();
}

void parseServerResponse(String response) {
  // Try to parse JSON response
  jsonDoc.clear();
  DeserializationError error = deserializeJson(jsonDoc, response);
  
  if (!error) {
    // Extract camera status and detected objects
    if (jsonDoc.containsKey("camera_active")) {
      bool newCameraStatus = jsonDoc["camera_active"];
      if (newCameraStatus != cameraActive) {
        cameraActive = newCameraStatus;
        if (cameraActive) {
          Serial.println("*** Camera activated by server ***");
        } else {
          Serial.println("*** Camera deactivated by server ***");
        }
      }
    }
    
    // Extract detected objects if available
    if (jsonDoc.containsKey("detected_objects")) {
      JsonArray objects = jsonDoc["detected_objects"];
      if (objects.size() > 0) {
        String currentObjects = "";
        for (JsonObject obj : objects) {
          String label = obj["label"];
          float confidence = obj["confidence"];
          currentObjects += label + "(" + String(confidence, 2) + ") ";
        }
        
        if (currentObjects != lastDetectedObjects) {
          lastDetectedObjects = currentObjects;
          Serial.print("*** Objects detected: ");
          Serial.print(currentObjects);
          Serial.println(" ***");
        }
      } else {
        if (lastDetectedObjects != "") {
          Serial.println("*** No objects currently detected ***");
          lastDetectedObjects = "";
        }
      }
    }
  }
}

void printSystemStatus() {
  static unsigned long lastStatusPrint = 0;
  if (millis() - lastStatusPrint > 5000) { // Print status every 5 seconds
    lastStatusPrint = millis();
    
    Serial.println("=== System Status ===");
    Serial.print("WiFi Status: ");
    Serial.println(WiFi.status() == WL_CONNECTED ? "Connected" : "Disconnected");
    Serial.print("Distance: ");
    Serial.print(distance);
    Serial.println(" cm");
    Serial.print("Obstacle Detected: ");
    Serial.println(obstacleDetected ? "YES" : "NO");
    Serial.print("Camera Active: ");
    Serial.println(cameraActive ? "YES" : "NO");
    Serial.print("Server URL: ");
    Serial.println(serverURL);
    Serial.println("===================");
  }
}

// Function to send data back to server (if needed)
void sendToServer(String endpoint, String data) {
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    String fullURL = String(serverURL).substring(0, String(serverURL).lastIndexOf('/')) + "/" + endpoint;
    http.begin(fullURL);
    http.addHeader("Content-Type", "application/json");
    
    int httpResponseCode = http.POST(data);
    if (httpResponseCode > 0) {
      Serial.print("Data sent to server: ");
      Serial.println(data);
    } else {
      Serial.print("Error sending data to server: ");
      Serial.println(httpResponseCode);
    }
    
    http.end();
  }
}

// Function to handle different types of server responses
void handleServerCommand(String command) {
  if (command == "ACTIVATE_CAMERA") {
    Serial.println("*** Camera activation command received ***");
    // Additional camera control logic can be added here
  } else if (command == "DEACTIVATE_CAMERA") {
    Serial.println("*** Camera deactivation command received ***");
    // Additional camera control logic can be added here
  } else if (command.startsWith("OBJECTS:")) {
    String objects = command.substring(8); // Remove "OBJECTS:" prefix
    Serial.print("*** Objects update received: ");
    Serial.print(objects);
    Serial.println(" ***");
  }
}

// Enhanced error handling
void handleError(String errorType, String errorMessage) {
  Serial.print("ERROR [");
  Serial.print(errorType);
  Serial.print("]: ");
  Serial.println(errorMessage);
  
  // Send error to server if possible
  if (WiFi.status() == WL_CONNECTED) {
    String errorData = "{\"error_type\":\"" + errorType + "\",\"error_message\":\"" + errorMessage + "\"}";
    sendToServer("error", errorData);
  }
}

// WiFi reconnection function
void reconnectWiFi() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi connection lost. Reconnecting...");
    WiFi.disconnect();
    WiFi.begin(ssid, password);
    
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
      delay(500);
      Serial.print(".");
      attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
      Serial.println("\nWiFi reconnected successfully!");
      Serial.print("New IP address: ");
      Serial.println(WiFi.localIP());
    } else {
      Serial.println("\nWiFi reconnection failed!");
    }
  }
}
