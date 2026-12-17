#include <Servo.h>
#include <SoftwareSerial.h>

// --- COMPONENTS & PINS ---
SoftwareSerial btSerial(2, 3); // RX, TX
Servo binServo;
Servo fireServo;

const int TRIG_PIN = 4;
const int ECHO_PIN = 5;
const int BIN_SERVO_PIN = 6;
const int FIRE_SERVO_PIN = 7;
const int PUMP_PIN = 8;
const int FLAME_PIN = 9;
const int LED_PIN = 10;

// --- SETTINGS ---
// Dustbin settings
long duration, distance;
unsigned long binTimer = 0;
bool isBinOpen = false;

// Fire settings
int fireState = HIGH; // HIGH = No Fire (usually)
unsigned long fireSweepTimer = 0;
int firePos = 90;
int fireDirection = 5; // Speed of sweep

void setup() {
  // Init Components
  binServo.attach(BIN_SERVO_PIN);
  fireServo.attach(FIRE_SERVO_PIN);
  btSerial.begin(9600); // Bluetooth Speed
  Serial.begin(9600);   // PC Monitor Speed

  // Init Pins
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(FLAME_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);

  // Initial States
  digitalWrite(PUMP_PIN, HIGH); // Pump OFF (assuming Low Trigger Relay)
  binServo.write(0);   // Close Bin
  fireServo.write(90); // Center Nozzle
}

void loop() {
  unsigned long currentMillis = millis();

  // =========================================
  // SYSTEM 1: SMART DUSTBIN (Ultrasonic)
  // =========================================
  // 1. Send Pulse
  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  
  // 2. Measure
  duration = pulseIn(ECHO_PIN, HIGH);
  distance = duration * 0.034 / 2;

  // 3. Logic
  if (distance < 20 && distance > 0) { // Hand detected (20cm)
    if (!isBinOpen) {
      binServo.write(90); // Open Lid
      isBinOpen = true;
      binTimer = currentMillis; // Start timer
    }
    binTimer = currentMillis; // Reset timer if hand stays
  }
  
  // 4. Close automatically after 3 seconds
  if (isBinOpen && (currentMillis - binTimer > 3000)) {
    binServo.write(0); // Close Lid
    isBinOpen = false;
  }

  // =========================================
  // SYSTEM 2: FIRE FIGHTER (Flame Sensor)
  // =========================================
  fireState = digitalRead(FLAME_PIN);

  if (fireState == LOW) { // Fire Detected!
    digitalWrite(PUMP_PIN, LOW); // Pump ON
    
    // Sweep the nozzle left and right automatically
    if (currentMillis - fireSweepTimer > 50) { // Move every 50ms
      firePos += fireDirection;
      if (firePos >= 135 || firePos <= 45) {
        fireDirection = -fireDirection; // Reverse direction
      }
      fireServo.write(firePos);
      fireSweepTimer = currentMillis;
    }
  } else {
    digitalWrite(PUMP_PIN, HIGH); // Pump OFF
  }

  // =========================================
  // SYSTEM 3: IoT BLUETOOTH CONTROL
  // =========================================
  if (btSerial.available()) {
    char data = btSerial.read();
    if (data == '1') {
      digitalWrite(LED_PIN, 255); // Turn LED ON
    } 
    else if (data == '0') {
      digitalWrite(LED_PIN, LOW);  // Turn LED OFF
    }
  }
}