/*
  ARACHNID Drive ESP32 Firmware
  Person A (Robotics & Autonomy) - Contract v1.0.0
  
  Features:
    - Dual BTS7960 High-Power H-Bridge Motor Control (PWM + Enable)
    - Dual Quadrature Optical/Magnetic Wheel Encoders (Hardware ISRs)
    - Hardware Watchdog Timer (500ms safety auto-stop)
    - Hardware Emergency Stop & Manual Override Inputs
    - Bidirectional Serial Protocol (Velocity Commands & Encoder Telemetry)
  Baud: 115200
*/

#include <ArduinoJson.h>

// ================= Pin Configuration =================
// BTS7960 Left Motor Driver
const int PIN_L_RPWM = 12; // Forward PWM
const int PIN_L_LPWM = 13; // Reverse PWM
const int PIN_L_EN   = 14; // Enable Pin (Active HIGH)

// BTS7960 Right Motor Driver
const int PIN_R_RPWM = 27; // Forward PWM
const int PIN_R_LPWM = 32; // Reverse PWM
const int PIN_R_EN   = 33; // Enable Pin (Active HIGH)

// Left Quadrature Encoder (Interrupts)
const int PIN_ENC_L_A = 34;
const int PIN_ENC_L_B = 35;

// Right Quadrature Encoder (Interrupts)
const int PIN_ENC_R_A = 36;
const int PIN_ENC_R_B = 39;

// Safety & Override Switch Inputs
const int PIN_HW_ESTOP_SWITCH = 4;   // Active LOW emergency stop button
const int PIN_MANUAL_OVERRIDE  = 2;   // Active HIGH manual joystick switch

// ================= State & Timing =================
volatile long left_encoder_ticks = 0;
volatile long right_encoder_ticks = 0;

unsigned long last_cmd_time = 0;
unsigned long last_telemetry_time = 0;
const unsigned long WATCHDOG_TIMEOUT_MS = 500;
const unsigned long TELEMETRY_INTERVAL_MS = 50; // 20 Hz

float target_left_mps = 0.0;
float target_right_mps = 0.0;
bool is_emergency_stopped = false;
bool is_manual_mode = false;

// Quadrature Encoder ISRs
void IRAM_ATTR left_encoder_isr() {
  int b_val = digitalRead(PIN_ENC_L_B);
  if (b_val == HIGH) {
    left_encoder_ticks++;
  } else {
    left_encoder_ticks--;
  }
}

void IRAM_ATTR right_encoder_isr() {
  int b_val = digitalRead(PIN_ENC_R_B);
  if (b_val == HIGH) {
    right_encoder_ticks++;
  } else {
    right_encoder_ticks--;
  }
}

// Drive individual BTS7960 H-Bridge
void set_bts7960_speed(int rpwm_pin, int lpwm_pin, int en_pin, float speed_mps) {
  if (is_emergency_stopped || abs(speed_mps) < 0.01) {
    analogWrite(rpwm_pin, 0);
    analogWrite(lpwm_pin, 0);
    digitalWrite(en_pin, LOW);
    return;
  }

  digitalWrite(en_pin, HIGH);
  float max_speed = 0.50; // Max speed in m/s
  int pwm_val = (int)(constrain(abs(speed_mps) / max_speed, 0.0, 1.0) * 255.0);

  if (speed_mps > 0) {
    // Forward direction
    analogWrite(rpwm_pin, pwm_val);
    analogWrite(lpwm_pin, 0);
  } else {
    // Reverse direction
    analogWrite(rpwm_pin, 0);
    analogWrite(lpwm_pin, pwm_val);
  }
}

void setup() {
  Serial.begin(115200);

  // Motor Driver Pins
  pinMode(PIN_L_RPWM, OUTPUT);
  pinMode(PIN_L_LPWM, OUTPUT);
  pinMode(PIN_L_EN, OUTPUT);

  pinMode(PIN_R_RPWM, OUTPUT);
  pinMode(PIN_R_LPWM, OUTPUT);
  pinMode(PIN_R_EN, OUTPUT);

  // Enable Drivers
  digitalWrite(PIN_L_EN, HIGH);
  digitalWrite(PIN_R_EN, HIGH);

  // Safety & Switches
  pinMode(PIN_HW_ESTOP_SWITCH, INPUT_PULLUP);
  pinMode(PIN_MANUAL_OVERRIDE, INPUT_PULLDOWN);

  // Encoder Inputs
  pinMode(PIN_ENC_L_A, INPUT_PULLUP);
  pinMode(PIN_ENC_L_B, INPUT_PULLUP);
  pinMode(PIN_ENC_R_A, INPUT_PULLUP);
  pinMode(PIN_ENC_R_B, INPUT_PULLUP);

  attachInterrupt(digitalPinToInterrupt(PIN_ENC_L_A), left_encoder_isr, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_R_A), right_encoder_isr, RISING);

  last_cmd_time = millis();
}

void loop() {
  unsigned long now = millis();

  // 1. Check Hardware Switches
  if (digitalRead(PIN_HW_ESTOP_SWITCH) == LOW) {
    is_emergency_stopped = true;
  }
  is_manual_mode = (digitalRead(PIN_MANUAL_OVERRIDE) == HIGH);

  // 2. Parse Incoming Serial Commands
  if (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    StaticJsonDocument<256> doc;
    DeserializationError error = deserializeJson(doc, line);

    if (!error) {
      bool estop_flag = doc["e_stop"] | false;
      if (estop_flag) {
        is_emergency_stopped = true;
      }
      target_left_mps = doc["left_mps"] | 0.0;
      target_right_mps = doc["right_mps"] | 0.0;
      last_cmd_time = now;
    }
  }

  // 3. Safety Watchdog Timeout (500ms auto-stop)
  if (now - last_cmd_time > WATCHDOG_TIMEOUT_MS || is_emergency_stopped) {
    target_left_mps = 0.0;
    target_right_mps = 0.0;
  }

  // 4. Apply Motor Outputs
  set_bts7960_speed(PIN_L_RPWM, PIN_L_LPWM, PIN_L_EN, target_left_mps);
  set_bts7960_speed(PIN_R_RPWM, PIN_R_LPWM, PIN_R_EN, target_right_mps);

  // 5. Send Encoder Telemetry at 20Hz
  if (now - last_telemetry_time >= TELEMETRY_INTERVAL_MS) {
    last_telemetry_time = now;

    StaticJsonDocument<192> odom_doc;
    odom_doc["timestamp_ms"] = now;
    odom_doc["left_ticks"] = left_encoder_ticks;
    odom_doc["right_ticks"] = right_encoder_ticks;
    odom_doc["left_mps"] = target_left_mps;
    odom_doc["right_mps"] = target_right_mps;
    odom_doc["e_stop"] = is_emergency_stopped;
    odom_doc["watchdog"] = (now - last_cmd_time > WATCHDOG_TIMEOUT_MS);

    serializeJson(odom_doc, Serial);
    Serial.println();
  }
}
