/*
 * Simple ESP32 Phase Controller
 * Receives phase balance results from Raspberry Pi
 * Responds with acknowledgment only
 */

#include <WiFi.h>

// WiFi Configuration
const char* ssid = "Sai Ram";
const char* password = "SaiJagannath";

// Device Configuration
String deviceID = "esp32_simple_controller";
#define SERIAL_BAUD 115200

// Hardware Pin Configuration
#define STATUS_LED_PIN 22    // GPIO22 - Status LED

// Status Variables
String lastResult = "UNKNOWN";
unsigned long lastResultTime = 0;

void setup() {
  Serial.begin(SERIAL_BAUD);
  
  // Initialize GPIO pins
  pinMode(STATUS_LED_PIN, OUTPUT);
  digitalWrite(STATUS_LED_PIN, LOW);
  
  // Connect to WiFi (optional - for debugging)
  connectToWiFi();
  
  Serial.println("ESP32 Simple Phase Controller Ready");
  Serial.println("Waiting for phase results from Raspberry Pi...");
}

void loop() {
  // Check for commands from Raspberry Pi via Serial
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    processCommand(command);
  }
  
  // Blink LED to show activity
  if (millis() % 2000 < 100) {
    digitalWrite(STATUS_LED_PIN, HIGH);
  } else {
    digitalWrite(STATUS_LED_PIN, LOW);
  }
  
  delay(100);
}

void connectToWiFi() {
  Serial.println("Connecting to WiFi...");
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("WiFi connected!");
    Serial.print("IP address: ");
    Serial.println(WiFi.localIP());
    digitalWrite(STATUS_LED_PIN, HIGH);
  } else {
    Serial.println("WiFi connection failed!");
  }
}

void processCommand(String command) {
  Serial.println("Received: " + command);
  
  if (command.startsWith("PHASE_RESULT:")) {
    String result = command.substring(13);
    lastResult = result;
    lastResultTime = millis();
    
    // Process the result
    handlePhaseResult(result);
    
    // Send acknowledgment
    Serial.println("ACK:" + result);
    
  } else if (command == "STATUS") {
    Serial.println("LAST_RESULT:" + lastResult);
    Serial.println("UPTIME:" + String(millis()));
    
  } else if (command == "PING") {
    Serial.println("PONG");
    
  } else {
    Serial.println("ERROR:Unknown command");
  }
}

void handlePhaseResult(String result) {
  // Handle the phase balance result
  if (result == "BALANCED") {
    // All phases are balanced
    Serial.println("INFO:Phases are balanced");
    // Could flash LED pattern to indicate balance
    flashLED(3, 200);  // 3 quick flashes
    
  } else if (result.startsWith("LOWEST=")) {
    String lowestPhase = result.substring(7);
    Serial.println("INFO:Lowest load phase is " + lowestPhase);
    
    // Handle different phases
    if (lowestPhase == "R") {
      Serial.println("ACTION:Switch to R phase recommended");
      flashLED(1, 500);  // 1 long flash
    } else if (lowestPhase == "Y") {
      Serial.println("ACTION:Switch to Y phase recommended");
      flashLED(2, 500);  // 2 long flashes
    } else if (lowestPhase == "B") {
      Serial.println("ACTION:Switch to B phase recommended");
      flashLED(4, 500);  // 4 long flashes
    }
    
  } else {
    Serial.println("WARNING:Unknown result format: " + result);
  }
}

void flashLED(int count, int duration) {
  // Flash LED to indicate different states
  for (int i = 0; i < count; i++) {
    digitalWrite(STATUS_LED_PIN, HIGH);
    delay(duration);
    digitalWrite(STATUS_LED_PIN, LOW);
    if (i < count - 1) {
      delay(duration / 2);
    }
  }
}

void printStatus() {
  Serial.println("=== ESP32 Status ===");
  Serial.println("Device ID: " + deviceID);
  Serial.println("Last Result: " + lastResult);
  Serial.println("Result Age: " + String((millis() - lastResultTime) / 1000) + " seconds");
  Serial.println("WiFi Status: " + String(WiFi.status() == WL_CONNECTED ? "Connected" : "Disconnected"));
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("IP Address: " + WiFi.localIP().toString());
  }
  Serial.println("Free Heap: " + String(ESP.getFreeHeap()) + " bytes");
  Serial.println("Uptime: " + String(millis() / 1000) + " seconds");
  Serial.println("==================");
}