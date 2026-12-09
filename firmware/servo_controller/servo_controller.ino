#include <Servo.h>

Servo servo1;  // Base rotation (joint1)
Servo servo2;  // Shoulder joint (joint2)

const int SERVO1_PIN = 9;
const int SERVO2_PIN = 10;

void setup() {
  Serial.begin(115200);
  servo1.attach(SERVO1_PIN);
  servo2.attach(SERVO2_PIN);

  // Start at center position (90 deg = 0.0 rad)
  servo1.write(90);
  servo2.write(90);
}

void loop() {
  if (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    line.trim();

    int commaIndex = line.indexOf(',');
    if (commaIndex > 0) {
      int deg1 = line.substring(0, commaIndex).toInt();
      int deg2 = line.substring(commaIndex + 1).toInt();

      deg1 = constrain(deg1, 0, 180);
      deg2 = constrain(deg2, 0, 180);

      servo1.write(deg1);
      servo2.write(deg2);
    }
  }
}
