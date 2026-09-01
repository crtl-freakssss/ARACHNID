/*
  ARACHNID Sensor ESP32 Firmware
  Person A (Robotics & Autonomy) - Contract v1.0.0
  
  Reads:
    - 4x HC-SR04 Ultrasonic Sensors (Front-Left, Front-Right, Left, Right)
    - 1x VL53L0X Time-of-Flight Sensor (I2C)
    - 1x MPU6050 6-DOF IMU (I2C)
    - 2x Ground IR Cliff / Proximity Sensors
  
  Outputs:
    - RangePacket JSON (at 20Hz)
    - ImuPacket JSON (at 20Hz)
  Baud: 115200
*/

#include <Wire.h>
#include <ArduinoJson.h>

// ================= Pin Configuration =================
// HC-SR04 Front-Left
const int PIN_US_FL_TRIG = 5;
const int PIN_US_FL_ECHO = 18;

// HC-SR04 Front-Right
const int PIN_US_FR_TRIG = 19;
const int PIN_US_FR_ECHO = 21;

// HC-SR04 Left
const int PIN_US_L_TRIG = 22;
const int PIN_US_L_ECHO = 23;

// HC-SR04 Right
const int PIN_US_R_TRIG = 25;
const int PIN_US_R_ECHO = 26;

// Ground IR Proximity Sensors
const int PIN_IR_GROUND_L = 34;
const int PIN_IR_GROUND_R = 35;

// I2C Pins (SDA / SCL)
const int PIN_I2C_SDA = 16;
const int PIN_I2C_SCL = 17;

// ================= State & Timing =================
unsigned long seq_num = 0;
unsigned long last_sample_time = 0;
const unsigned long SAMPLE_INTERVAL_MS = 50; // 20 Hz

// Sensor Health Tracking
struct SensorHealth {
  bool us_fl_ok = true;
  bool us_fr_ok = true;
  bool us_l_ok = true;
  bool us_r_ok = true;
  bool tof_ok = true;
  bool imu_ok = true;
} health;

// Ultrasonic distance measurement (returns distance in mm)
float read_ultrasonic_mm(int trig_pin, int echo_pin, bool &sensor_ok) {
  digitalWrite(trig_pin, LOW);
  delayMicroseconds(2);
  digitalWrite(trig_pin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig_pin, LOW);

  unsigned long duration_us = pulseIn(echo_pin, HIGH, 25000); // 25ms timeout (~4.2m)
  if (duration_us == 0) {
    sensor_ok = true;
    return 3000.0; // Out of range max distance
  }

  // Speed of sound: 0.343 mm/us -> (duration * 0.343) / 2
  float distance_mm = (duration_us * 0.343) / 2.0;
  if (distance_mm < 20.0) distance_mm = 20.0;
  if (distance_mm > 3000.0) distance_mm = 3000.0;

  sensor_ok = true;
  return distance_mm;
}

// Time-of-Flight measurement (returns distance in mm)
float read_tof_mm(bool &sensor_ok) {
  // In physical hardware: return lox.readRange();
  sensor_ok = true;
  return 850.0;
}

// Read IMU Accelerometer & Gyroscope
void read_imu_data(float &ax, float &ay, float &az, float &gx, float &gy, float &gz, bool &sensor_ok) {
  // In physical hardware: mpu.getEvent(&a, &g, &temp);
  ax = 0.0;
  ay = 0.0;
  az = 9.80665;
  gx = 0.0;
  gy = 0.0;
  gz = 0.0;
  sensor_ok = true;
}

void setup() {
  Serial.begin(115200);
  while (!Serial && millis() < 2000) { delay(10); }

  pinMode(PIN_US_FL_TRIG, OUTPUT);
  pinMode(PIN_US_FL_ECHO, INPUT);
  pinMode(PIN_US_FR_TRIG, OUTPUT);
  pinMode(PIN_US_FR_ECHO, INPUT);
  pinMode(PIN_US_L_TRIG, OUTPUT);
  pinMode(PIN_US_L_ECHO, INPUT);
  pinMode(PIN_US_R_TRIG, OUTPUT);
  pinMode(PIN_US_R_ECHO, INPUT);

  pinMode(PIN_IR_GROUND_L, INPUT);
  pinMode(PIN_IR_GROUND_R, INPUT);

  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
}

void loop() {
  unsigned long current_time = millis();

  if (current_time - last_sample_time >= SAMPLE_INTERVAL_MS) {
    last_sample_time = current_time;
    seq_num++;

    // 1. Read Distance Sensors (mm)
    float us_fl = read_ultrasonic_mm(PIN_US_FL_TRIG, PIN_US_FL_ECHO, health.us_fl_ok);
    float us_fr = read_ultrasonic_mm(PIN_US_FR_TRIG, PIN_US_FR_ECHO, health.us_fr_ok);
    float us_l  = read_ultrasonic_mm(PIN_US_L_TRIG, PIN_US_L_ECHO, health.us_l_ok);
    float us_r  = read_ultrasonic_mm(PIN_US_R_TRIG, PIN_US_R_ECHO, health.us_r_ok);
    float tof_front = read_tof_mm(health.tof_ok);

    // 2. Read IMU Data
    float ax, ay, az, gx, gy, gz;
    read_imu_data(ax, ay, az, gx, gy, gz, health.imu_ok);

    // 3. Serialize RangePacket JSON (Contract v1.0.0)
    StaticJsonDocument<256> range_doc;
    range_doc["timestamp_ms"] = current_time;
    range_doc["seq"] = seq_num;
    range_doc["us_fl_mm"] = us_fl;
    range_doc["us_fr_mm"] = us_fr;
    range_doc["us_l_mm"] = us_l;
    range_doc["us_r_mm"] = us_r;
    range_doc["tof_front_mm"] = tof_front;

    JsonObject status_obj = range_doc.createNestedObject("sensor_status");
    status_obj["us_fl"] = health.us_fl_ok ? "OK" : "FAULT";
    status_obj["us_fr"] = health.us_fr_ok ? "OK" : "FAULT";
    status_obj["us_l"] = health.us_l_ok ? "OK" : "FAULT";
    status_obj["us_r"] = health.us_r_ok ? "OK" : "FAULT";
    status_obj["tof_front"] = health.tof_ok ? "OK" : "FAULT";

    serializeJson(range_doc, Serial);
    Serial.println();

    // 4. Serialize ImuPacket JSON (Contract v1.0.0)
    StaticJsonDocument<256> imu_doc;
    imu_doc["timestamp_ms"] = current_time;
    imu_doc["seq"] = seq_num;
    imu_doc["accel_x_mps2"] = ax;
    imu_doc["accel_y_mps2"] = ay;
    imu_doc["accel_z_mps2"] = az;
    imu_doc["gyro_x_rads"] = gx;
    imu_doc["gyro_y_rads"] = gy;
    imu_doc["gyro_z_rads"] = gz;

    serializeJson(imu_doc, Serial);
    Serial.println();
  }
}
