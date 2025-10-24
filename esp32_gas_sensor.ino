/*
 * ESP32 Gas Sensor with LED Control
 * Reads gas sensor data and controls RED/GREEN LEDs based on threshold
 * Sends data via Serial to Python script
 */

// Pin definitions
const int GAS_SENSOR_PIN = A0;  // Analog pin for gas sensor
const int RED_LED_PIN = 2;      // Digital pin for RED LED
const int GREEN_LED_PIN = 4;    // Digital pin for GREEN LED

// Gas sensor threshold values
const int GAS_THRESHOLD_LOW = 300;   // Below this = fresh food
const int GAS_THRESHOLD_HIGH = 600;  // Above this = spoiled food

// Variables
int gasValue = 0;
String foodStatus = "UNKNOWN";
unsigned long lastReading = 0;
const unsigned long READING_INTERVAL = 1000; // Read every 1 second

void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  
  // Initialize pins
  pinMode(RED_LED_PIN, OUTPUT);
  pinMode(GREEN_LED_PIN, OUTPUT);
  
  // Turn off LEDs initially
  digitalWrite(RED_LED_PIN, LOW);
  digitalWrite(GREEN_LED_PIN, LOW);
  
  Serial.println("ESP32 Gas Sensor System Started");
  Serial.println("Format: GAS_VALUE,FOOD_STATUS");
}

void loop() {
  // Read gas sensor value
  gasValue = analogRead(GAS_SENSOR_PIN);
  
  // Determine food status based on gas reading
  if (gasValue < GAS_THRESHOLD_LOW) {
    foodStatus = "FRESH";
    digitalWrite(GREEN_LED_PIN, HIGH);
    digitalWrite(RED_LED_PIN, LOW);
  } else if (gasValue > GAS_THRESHOLD_HIGH) {
    foodStatus = "SPOILED";
    digitalWrite(RED_LED_PIN, HIGH);
    digitalWrite(GREEN_LED_PIN, LOW);
  } else {
    foodStatus = "UNCERTAIN";
    digitalWrite(RED_LED_PIN, LOW);
    digitalWrite(GREEN_LED_PIN, LOW);
  }
  
  // Send data to Python script
  Serial.print(gasValue);
  Serial.print(",");
  Serial.println(foodStatus);
  
  // Wait before next reading
  delay(READING_INTERVAL);
}

// Function to manually control LEDs (can be called from Python)
void controlLEDs(String command) {
  if (command == "RED_ON") {
    digitalWrite(RED_LED_PIN, HIGH);
    digitalWrite(GREEN_LED_PIN, LOW);
  } else if (command == "GREEN_ON") {
    digitalWrite(GREEN_LED_PIN, HIGH);
    digitalWrite(RED_LED_PIN, LOW);
  } else if (command == "LEDS_OFF") {
    digitalWrite(RED_LED_PIN, LOW);
    digitalWrite(GREEN_LED_PIN, LOW);
  }
}
