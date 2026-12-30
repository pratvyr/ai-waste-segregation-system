/*
 * ESP32 sorting controller for the AI-Based Waste Segregation System.
 *
 * Serial protocol (115200 baud, newline terminated):
 *   SORT:<angle>   Move the flap to <angle>, wait, then return home.
 *   PING           Reply with PONG.
 *
 * Requires the ESP32Servo library (install via the Arduino Library Manager).
 */

#include <ESP32Servo.h>

namespace {

constexpr int kServoPin = 13;
constexpr int kTrigPin = 5;
constexpr int kEchoPin = 18;
constexpr int kBuzzerPin = 21;
constexpr int kHomeAngle = 90;
constexpr unsigned long kDropWaitMs = 900;

Servo sortingServo;

long readDistanceCm() {
  digitalWrite(kTrigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(kTrigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(kTrigPin, LOW);

  const long durationUs = pulseIn(kEchoPin, HIGH, 30000);
  if (durationUs == 0) {
    return -1;  // No echo received.
  }
  return durationUs / 58;
}

void beep(int durationMs) {
  digitalWrite(kBuzzerPin, HIGH);
  delay(durationMs);
  digitalWrite(kBuzzerPin, LOW);
}

void sortToAngle(int angle) {
  angle = constrain(angle, 0, 180);
  sortingServo.write(angle);
  delay(kDropWaitMs);
  sortingServo.write(kHomeAngle);
  beep(80);
  Serial.print("DONE:");
  Serial.println(angle);
}

void handleCommand(String command) {
  command.trim();
  if (command == "PING") {
    Serial.println("PONG");
  } else if (command.startsWith("SORT:")) {
    sortToAngle(command.substring(5).toInt());
  } else if (command == "DISTANCE") {
    Serial.print("DISTANCE_CM:");
    Serial.println(readDistanceCm());
  } else if (command.length() > 0) {
    Serial.print("ERROR:unknown command ");
    Serial.println(command);
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);

  pinMode(kTrigPin, OUTPUT);
  pinMode(kEchoPin, INPUT);
  pinMode(kBuzzerPin, OUTPUT);

  sortingServo.setPeriodHertz(50);
  sortingServo.attach(kServoPin, 500, 2400);
  sortingServo.write(kHomeAngle);

  Serial.println("READY");
}

void loop() {
  if (Serial.available() > 0) {
    handleCommand(Serial.readStringUntil('\n'));
  }
  delay(10);
}
