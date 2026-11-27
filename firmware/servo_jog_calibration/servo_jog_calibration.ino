/*
  5-Bar Pen Plotter -- Servo Jog / Calibration Tool
  ---------------------------------------------------
  Lets you drive Servo A and Servo B to any angle over Serial, so you
  can physically find each servo's calibration offset (see the arm
  guide, Step 9) before trusting ik_and_paths.py's output.

  Works on ESP32 (ESP32Servo) or plain Arduino/Pico-with-Servo-lib --
  swap the include/attach lines marked below if you're not on ESP32.

  SERIAL COMMANDS (type into Serial Monitor, 115200 baud, newline-terminated):
    A90       -> move Servo A to 90 degrees
    B45       -> move Servo B to 45 degrees
    Z         -> both servos to 0 (a sane starting reference)
    C         -> both servos to 90 (a sane "centered" reference)

  WIRING:
    Servo A signal -> GPIO 18   (edit SERVO_A_PIN if different)
    Servo B signal -> GPIO 19   (edit SERVO_B_PIN if different)
    Both servo V+  -> external 5V supply (not the board's USB rail --
                      two servos can brown-out a small onboard regulator)
    Both servo GND -> common ground with the board
*/

#include <ESP32Servo.h>   // Arduino/Pico: use <Servo.h> instead

const int SERVO_A_PIN = 18;
const int SERVO_B_PIN = 19;

Servo servoA;
Servo servoB;

String inputBuffer = "";

void setup() {
  Serial.begin(115200);
  servoA.setPeriodHertz(50);      // remove this line + change .attach() below
  servoB.setPeriodHertz(50);      // if using plain <Servo.h> instead of ESP32Servo
  servoA.attach(SERVO_A_PIN, 500, 2400);
  servoB.attach(SERVO_B_PIN, 500, 2400);
  servoA.write(0);
  servoB.write(0);
  Serial.println("Ready. Commands: A<deg>  B<deg>  Z (zero)  C (center 90)");
}

void handleCommand(String cmd) {
  cmd.trim();
  if (cmd.length() == 0) return;

  if (cmd == "Z") {
    servoA.write(0); servoB.write(0);
    Serial.println("Both servos -> 0");
    return;
  }
  if (cmd == "C") {
    servoA.write(90); servoB.write(90);
    Serial.println("Both servos -> 90");
    return;
  }

  char which = cmd.charAt(0);
  int deg = cmd.substring(1).toInt();
  deg = constrain(deg, 0, 180);

  if (which == 'A' || which == 'a') {
    servoA.write(deg);
    Serial.print("Servo A -> "); Serial.println(deg);
  } else if (which == 'B' || which == 'b') {
    servoB.write(deg);
    Serial.print("Servo B -> "); Serial.println(deg);
  } else {
    Serial.println("Unrecognized. Use A<deg>, B<deg>, Z, or C.");
  }
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      handleCommand(inputBuffer);
      inputBuffer = "";
    } else {
      inputBuffer += c;
    }
  }
}
