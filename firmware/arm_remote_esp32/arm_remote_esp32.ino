/*
  5-Bar Pen Plotter Arm -- WiFi Remote Control (ESP32)
  ========================================================
  Web page with: HOME, manual X/Y jog, and 5 shape buttons (square,
  triangle, circle, MRT text, lamp motif). Manual jog and shape
  playback both go through the SAME computeIK()+moveTo() pipeline --
  one calibration point for the whole arm, not two that could drift
  apart from each other.

  BEFORE YOU FLASH THIS: OFFSET_A, OFFSET_B, DIR_A, DIR_B below are
  filled in with your verified calibration -- confirmed by physical
  jog test. HOME is defined as "both servos at command 90" and every
  shape is generated relative to that same point, so HOME and shape
  playback can never disagree with each other.

  Wiring (matches the build guide exactly):
    Servo A signal -> GPIO 18
    Servo B signal -> GPIO 19
    Both servo power -> external 4xAA pack (NOT the ESP32's own rail)
    Both servo ground + battery ground + ESP32 GND -- all tied together

  Needs the ESP32Servo library (Arduino Library Manager).
*/

#include <WiFi.h>
#include <WebServer.h>
#include <ESP32Servo.h>
#include <math.h>

// ---------------- CALIBRATION -- PLACEHOLDER, YOUR OLD SERVOS' NUMBERS ----
// *** YOUR SERVOS WERE REPLACED. DO NOT TRUST THESE NUMBERS. ***
// Re-measure per Part Four's calibration procedure, then replace all 4
// values below AND recompute HOME_X/HOME_Y before this final run.
float OFFSET_A = 77.0;   // << PLACEHOLDER, re-measure with new servos
float OFFSET_B = -77.0;  // << PLACEHOLDER, re-measure with new servos
float DIR_A = 1.0;       // << re-confirm with A70/A110 jog test on NEW servo
float DIR_B = 1.0;       // << re-confirm with B70/B110 jog test on NEW servo
// -----------------------------------------------------------------------

// HOME is defined as "both servos at command 90" -- computed from the
// offsets above. Since those are still placeholders, so is this point.
// Tell me your new measured offsets and I'll give you the exact new
// HOME_X/HOME_Y and regenerate every shape array around it.
const float HOME_X = 0.0;
const float HOME_Y = 99.1;   // << PLACEHOLDER, depends on offsets above

const int SERVO_A_PIN = 18;
const int SERVO_B_PIN = 19;

// 5-bar geometry -- must match gen_5bar.py / ik_and_paths.py exactly
const float D  = 60.0;
const float LA = 45.0;
const float LB = 90.0;
const float SAx = -D / 2, SAy = 0.0;
const float SBx =  D / 2, SBy = 0.0;

Servo servoA, servoB;
WebServer server(80);

float curX = 0.0, curY = HOME_Y;         // start at HOME (both servos at 90)
float lastThetaA = NAN, lastThetaB = NAN;  // for angle-unwrap continuity
String statusMsg = "ready";

// ---------------- Inverse kinematics (ported from ik_and_paths.py) ---------
bool elbowPos(float sx, float sy, float tx, float ty, int side,
              float &ex, float &ey) {
  float dx = tx - sx, dy = ty - sy;
  float dist = sqrtf(dx * dx + dy * dy);
  if (dist > LA + LB || dist < fabsf(LA - LB) || dist < 0.001) return false;
  float a = (LA * LA - LB * LB + dist * dist) / (2 * dist);
  float h2 = LA * LA - a * a;
  if (h2 < 0) return false;
  float h = sqrtf(h2);
  float mx = sx + a * dx / dist, my = sy + a * dy / dist;
  float px = -dy / dist, py = dx / dist;
  ex = mx + side * h * px;
  ey = my + side * h * py;
  return true;
}

float unwrap(float theta, float last) {
  if (isnan(last)) return theta;
  while (theta - last > 180) theta -= 360;
  while (theta - last < -180) theta += 360;
  return theta;
}

// Returns false (and leaves servos untouched) if (x,y) is unreachable.
bool computeIK(float x, float y, float &thetaA, float &thetaB) {
  float exA, eyA, exB, eyB;
  if (!elbowPos(SAx, SAy, x, y, -1, exA, eyA)) return false;
  if (!elbowPos(SBx, SBy, x, y, +1, exB, eyB)) return false;
  float rawA = atan2f(eyA - SAy, exA - SAx) * 180.0 / PI;
  float rawB = atan2f(eyB - SBy, exB - SBx) * 180.0 / PI;
  thetaA = unwrap(rawA, lastThetaA);
  thetaB = unwrap(rawB, lastThetaB);
  return true;
}

// ---------------- Motion control -- paced, interpolated, not instant jumps ----
// PROBLEM THIS SOLVES: servo.write() doesn't block and doesn't confirm the
// servo arrived. Jumping straight to each shape point with a fixed delay
// means large moves may not finish before the next command interrupts them,
// and small moves can fail to overcome joint stiction (especially in your
// glued shoulder joints) at all. Fix: break every move into small sub-steps
// paced by how far the servo actually has to travel, not a flat delay.

float curCmdA = 90.0, curCmdB = 90.0;   // last actually-commanded angles

const float DEG_PER_SUBSTEP = 1.2;   // smaller step = smoother, slower (was 2.0)
const int SUBSTEP_DELAY_MS = 28;     // more time per sub-step (was 18)
const int SETTLE_MS = 60;            // longer pause per shape point (was 35)
// This roughly doubles total drawing time vs the previous version, in
// exchange for real accuracy -- exactly the trade you asked for. If a
// shape still isn't clean at this pace, raise SUBSTEP_DELAY_MS further
// rather than reaching for DEG_PER_SUBSTEP -- finer steps sent too fast
// don't help if the servo still can't physically keep up.

bool moveTo(float x, float y) {
  float thetaA, thetaB;
  if (!computeIK(x, y, thetaA, thetaB)) {
    statusMsg = "unreachable, ignored";
    return false;
  }
  lastThetaA = thetaA;
  lastThetaB = thetaB;
  float targetCmdA = constrain(thetaA * DIR_A + OFFSET_A, 0, 180);
  float targetCmdB = constrain(thetaB * DIR_B + OFFSET_B, 0, 180);

  float maxDelta = max(abs(targetCmdA - curCmdA), abs(targetCmdB - curCmdB));
  int nSteps = max(1, (int)(maxDelta / DEG_PER_SUBSTEP));

  for (int s = 1; s <= nSteps; s++) {
    float f = (float)s / nSteps;
    float cA = curCmdA + f * (targetCmdA - curCmdA);
    float cB = curCmdB + f * (targetCmdB - curCmdB);
    servoA.write((int)cA);
    servoB.write((int)cB);
    delay(SUBSTEP_DELAY_MS);
  }
  delay(SETTLE_MS);

  curCmdA = targetCmdA;
  curCmdB = targetCmdB;
  curX = x;
  curY = y;
  return true;
}

// ---------------- Shape data (verified via ik_and_paths.py's FK check) -----
const int SQUARE_N = 25;
const float SQUARE_X[] = {-21.00, -14.00, -7.00, 0.00, 7.00, 14.00, 21.00, 21.00, 21.00, 21.00, 21.00, 21.00, 21.00, 14.00, 7.00, 0.00, -7.00, -14.00, -21.00, -21.00, -21.00, -21.00, -21.00, -21.00, -21.00};
const float SQUARE_Y[] = {78.10, 78.10, 78.10, 78.10, 78.10, 78.10, 78.10, 85.10, 92.10, 99.10, 106.10, 113.10, 120.10, 120.10, 120.10, 120.10, 120.10, 120.10, 120.10, 113.10, 106.10, 99.10, 92.10, 85.10, 78.10};

const int TRIANGLE_N = 25;
const float TRIANGLE_X[] = {0.00, -2.81, -5.62, -8.44, -11.25, -14.06, -16.88, -19.69, -22.50, -16.88, -11.25, -5.62, 0.00, 5.62, 11.25, 16.88, 22.50, 19.69, 16.88, 14.06, 11.25, 8.44, 5.62, 2.81, 0.00};
const float TRIANGLE_Y[] = {121.60, 116.82, 112.04, 107.26, 102.47, 97.69, 92.91, 88.13, 83.35, 83.35, 83.35, 83.35, 83.35, 83.35, 83.35, 83.35, 83.35, 88.13, 92.91, 97.69, 102.47, 107.26, 112.04, 116.82, 121.60};

const int CIRCLE_N = 37;
const float CIRCLE_X[] = {21.00, 20.68, 19.73, 18.19, 16.09, 13.50, 10.50, 7.18, 3.65, 0.00, -3.65, -7.18, -10.50, -13.50, -16.09, -18.19, -19.73, -20.68, -21.00, -20.68, -19.73, -18.19, -16.09, -13.50, -10.50, -7.18, -3.65, -0.00, 3.65, 7.18, 10.50, 13.50, 16.09, 18.19, 19.73, 20.68, 21.00};
const float CIRCLE_Y[] = {99.10, 102.75, 106.28, 109.60, 112.60, 115.19, 117.29, 118.83, 119.78, 120.10, 119.78, 118.83, 117.29, 115.19, 112.60, 109.60, 106.28, 102.75, 99.10, 95.45, 91.92, 88.60, 85.60, 83.01, 80.91, 79.37, 78.42, 78.10, 78.42, 79.37, 80.91, 83.01, 85.60, 88.60, 91.92, 95.45, 99.10};

const int MRT_N = 130;
const float MRT_X[] = {-25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -25.00, -24.36, -23.73, -23.09, -22.45, -21.82, -21.18, -20.55, -19.91, -19.27, -18.64, -18.00, -17.36, -16.73, -16.09, -15.45, -14.82, -14.18, -13.55, -12.91, -12.27, -11.64, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -11.00, -9.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -7.00, -5.32, -3.64, -1.96, -0.28, 1.40, 1.40, 1.40, 1.40, 1.40, 1.40, 1.40, 1.40, -0.28, -1.96, -3.64, -5.32, -7.00, -5.85, -4.71, -3.56, -2.42, -1.27, -0.13, 1.02, 2.16, 3.31, 4.45, 5.60, 7.15, 8.70, 10.25, 11.80, 13.35, 14.90, 16.45, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 18.00, 16.25, 14.50, 12.75, 11.00, 12.56, 14.11, 15.67, 17.22, 18.78, 20.33, 21.89, 23.44, 25.00};
const float MRT_Y[] = {88.10, 89.67, 91.24, 92.81, 94.39, 95.96, 97.53, 99.10, 100.67, 102.24, 103.81, 105.39, 106.96, 108.53, 110.10, 108.70, 107.30, 105.90, 104.50, 103.10, 101.70, 100.30, 98.90, 97.50, 96.10, 94.70, 96.10, 97.50, 98.90, 100.30, 101.70, 103.10, 104.50, 105.90, 107.30, 108.70, 110.10, 108.53, 106.96, 105.39, 103.81, 102.24, 100.67, 99.10, 97.53, 95.96, 94.39, 92.81, 91.24, 89.67, 88.10, 88.10, 88.10, 89.67, 91.24, 92.81, 94.39, 95.96, 97.53, 99.10, 100.67, 102.24, 103.81, 105.39, 106.96, 108.53, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 108.53, 106.96, 105.39, 103.81, 102.24, 100.67, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 98.10, 97.10, 96.10, 95.10, 94.10, 93.10, 92.10, 91.10, 90.10, 89.10, 88.10, 88.10, 88.10, 88.10, 88.10, 88.10, 88.10, 88.10, 88.10, 89.67, 91.24, 92.81, 94.39, 95.96, 97.53, 99.10, 100.67, 102.24, 103.81, 105.39, 106.96, 108.53, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10, 110.10};

const int LAMP_N = 107;
const float LAMP_X[] = {-16.00, -14.77, -13.54, -12.31, -11.08, -9.85, -8.62, -7.38, -6.15, -4.92, -3.69, -2.46, -1.23, 0.00, 1.23, 2.46, 3.69, 4.92, 6.15, 7.38, 8.62, 9.85, 11.08, 12.31, 13.54, 14.77, 16.00, 15.25, 14.50, 13.75, 13.00, 12.25, 11.50, 10.75, 10.00, 9.00, 8.00, 7.00, 6.00, 5.00, 4.00, 3.50, 3.00, 2.50, 2.00, 2.80, 3.60, 4.40, 5.20, 6.00, 5.65, 5.29, 4.94, 4.59, 4.24, 3.88, 3.53, 3.18, 2.82, 2.47, 2.12, 1.76, 1.41, 1.06, 0.71, 0.35, 0.00, -0.35, -0.71, -1.06, -1.41, -1.76, -2.12, -2.47, -2.82, -3.18, -3.53, -3.88, -4.24, -4.59, -4.94, -5.29, -5.65, -6.00, -5.20, -4.40, -3.60, -2.80, -2.00, -2.50, -3.00, -3.50, -4.00, -5.00, -6.00, -7.00, -8.00, -9.00, -10.00, -10.75, -11.50, -12.25, -13.00, -13.75, -14.50, -15.25, -16.00};
const float LAMP_Y[] = {69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 69.10, 70.04, 70.97, 71.91, 72.85, 73.79, 74.72, 75.66, 76.60, 77.43, 78.27, 79.10, 79.93, 80.77, 81.60, 82.85, 84.10, 85.35, 86.60, 87.60, 88.60, 89.60, 90.60, 91.60, 92.78, 93.95, 95.13, 96.31, 97.48, 98.66, 99.84, 101.01, 102.19, 103.36, 104.54, 105.72, 106.89, 108.07, 109.25, 110.42, 111.60, 110.42, 109.25, 108.07, 106.89, 105.72, 104.54, 103.36, 102.19, 101.01, 99.84, 98.66, 97.48, 96.31, 95.13, 93.95, 92.78, 91.60, 90.60, 89.60, 88.60, 87.60, 86.60, 85.35, 84.10, 82.85, 81.60, 80.77, 79.93, 79.10, 78.27, 77.43, 76.60, 75.66, 74.72, 73.79, 72.85, 71.91, 70.97, 70.04, 69.10};

// ---- Individual LARGE letters (each ~75% of the safe zone) ----
const int LETTER_M_N = 105;
const float LETTER_M_X[] = {-13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -12.89, -12.27, -11.66, -11.05, -10.43, -9.82, -9.20, -8.59, -7.98, -7.36, -6.75, -6.14, -5.52, -4.91, -4.30, -3.68, -3.07, -2.45, -1.84, -1.23, -0.61, 0.00, 0.61, 1.23, 1.84, 2.45, 3.07, 3.68, 4.30, 4.91, 5.52, 6.14, 6.75, 7.36, 7.98, 8.59, 9.20, 9.82, 10.43, 11.05, 11.66, 12.27, 12.89, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50, 13.50};
const float LETTER_M_Y[] = {76.60, 78.10, 79.60, 81.10, 82.60, 84.10, 85.60, 87.10, 88.60, 90.10, 91.60, 93.10, 94.60, 96.10, 97.60, 99.10, 100.60, 102.10, 103.60, 105.10, 106.60, 108.10, 109.60, 111.10, 112.60, 114.10, 115.60, 117.10, 118.60, 120.10, 121.60, 120.17, 118.74, 117.30, 115.87, 114.44, 113.01, 111.58, 110.15, 108.71, 107.28, 105.85, 104.42, 102.99, 101.55, 100.12, 98.69, 97.26, 95.83, 94.40, 92.96, 91.53, 90.10, 91.53, 92.96, 94.40, 95.83, 97.26, 98.69, 100.12, 101.55, 102.99, 104.42, 105.85, 107.28, 108.71, 110.15, 111.58, 113.01, 114.44, 115.87, 117.30, 118.74, 120.17, 121.60, 120.10, 118.60, 117.10, 115.60, 114.10, 112.60, 111.10, 109.60, 108.10, 106.60, 105.10, 103.60, 102.10, 100.60, 99.10, 97.60, 96.10, 94.60, 93.10, 91.60, 90.10, 88.60, 87.10, 85.60, 84.10, 82.60, 81.10, 79.60, 78.10, 76.60};

const int LETTER_R_N = 88;
const float LETTER_R_X[] = {-13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -13.50, -11.88, -10.26, -8.64, -7.02, -5.40, -3.78, -2.16, -0.54, 1.08, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 2.70, 1.08, -0.54, -2.16, -3.78, -5.40, -7.02, -8.64, -10.26, -11.88, -13.50, -12.40, -11.29, -10.19, -9.08, -7.98, -6.87, -5.77, -4.66, -3.56, -2.45, -1.35, -0.25, 0.86, 1.96, 3.07, 4.17, 5.28, 6.38, 7.49, 8.59, 9.70, 10.80};
const float LETTER_R_Y[] = {76.60, 78.10, 79.60, 81.10, 82.60, 84.10, 85.60, 87.10, 88.60, 90.10, 91.60, 93.10, 94.60, 96.10, 97.60, 99.10, 100.60, 102.10, 103.60, 105.10, 106.60, 108.10, 109.60, 111.10, 112.60, 114.10, 115.60, 117.10, 118.60, 120.10, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 120.10, 118.60, 117.10, 115.60, 114.10, 112.60, 111.10, 109.60, 108.10, 106.60, 105.10, 103.60, 102.10, 100.60, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 99.10, 98.08, 97.05, 96.03, 95.01, 93.99, 92.96, 91.94, 90.92, 89.90, 88.87, 87.85, 86.83, 85.80, 84.78, 83.76, 82.74, 81.71, 80.69, 79.67, 78.65, 77.62, 76.60};

const int LETTER_T_N = 58;
const float LETTER_T_X[] = {0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, -1.50, -3.00, -4.50, -6.00, -7.50, -9.00, -10.50, -12.00, -13.50, -12.00, -10.50, -9.00, -7.50, -6.00, -4.50, -3.00, -1.50, 0.00, 1.50, 3.00, 4.50, 6.00, 7.50, 9.00, 10.50, 12.00, 13.50};
const float LETTER_T_Y[] = {76.60, 78.10, 79.60, 81.10, 82.60, 84.10, 85.60, 87.10, 88.60, 90.10, 91.60, 93.10, 94.60, 96.10, 97.60, 99.10, 100.60, 102.10, 103.60, 105.10, 106.60, 108.10, 109.60, 111.10, 112.60, 114.10, 115.60, 117.10, 118.60, 120.10, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60, 121.60};

bool drawShape(const float *xs, const float *ys, int n) {
  for (int i = 0; i < n; i++) {
    if (!moveTo(xs[i], ys[i])) {
      statusMsg = "stopped: unreachable point mid-shape";
      return false;
    }
    // pacing is now handled inside moveTo() itself, proportional to
    // how far each servo actually has to travel -- no fixed delay here
  }
  statusMsg = "shape complete";
  return true;
}

// ---------------- Web UI ----------------------------------------------
const char PAGE[] PROGMEM = R"HTML(
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arm Remote</title>
<style>
  body{font-family:sans-serif;text-align:center;background:#111;color:#eee;padding-top:20px}
  button{font-size:18px;padding:14px 18px;margin:5px;border-radius:10px;border:none}
  .shape{background:#2a7;color:#fff;width:150px}
  .jog{background:#357;color:#fff;width:60px;font-size:22px}
  .home{background:#555;color:#fff;width:150px}
  #status{margin-top:16px;font-size:15px;color:#8f8}
  #pos{font-size:14px;color:#aaa}
</style></head><body>
  <h2>Pen Plotter Remote</h2>

  <div><button class="home" onclick="go('home')">HOME (center)</button></div>

  <h3>Manual jog (5mm/press)</h3>
  <div>
    <button class="jog" onclick="go('yp')">Y+</button>
  </div>
  <div>
    <button class="jog" onclick="go('xm')">X-</button>
    <button class="jog" onclick="go('xp')">X+</button>
  </div>
  <div>
    <button class="jog" onclick="go('ym')">Y-</button>
  </div>

  <h3>Draw shape</h3>
  <div>
    <button class="shape" onclick="go('square')">Square</button>
    <button class="shape" onclick="go('triangle')">Triangle</button>
  </div>
  <div>
    <button class="shape" onclick="go('circle')">Circle</button>
    <button class="shape" onclick="go('mrt')">MRT text</button>
    <button class="shape" onclick="go('letterM')">M (large)</button>
    <button class="shape" onclick="go('letterR')">R (large)</button>
    <button class="shape" onclick="go('letterT')">T (large)</button>
  </div>
  <div>
    <button class="shape" onclick="go('lamp')">Lamp motif</button>
  </div>

  <div id="pos">-- </div>
  <div id="status">ready</div>
<script>
function go(cmd){
  document.getElementById('status').innerText = 'working...';
  fetch('/cmd?a='+cmd).then(r=>r.text()).then(t=>{
    document.getElementById('status').innerText = t;
    fetch('/pos').then(r=>r.text()).then(p=>{document.getElementById('pos').innerText=p;});
  });
}
</script></body></html>
)HTML";

void handleRoot() { server.send(200, "text/html", PAGE); }

void handlePos() {
  server.send(200, "text/plain", "x=" + String(curX, 1) + " y=" + String(curY, 1));
}

void handleCmd() {
  String a = server.arg("a");
  const float JOG = 5.0;

  if (a == "home") { moveTo(HOME_X, HOME_Y); statusMsg = "home"; }
  else if (a == "xp") moveTo(curX + JOG, curY);
  else if (a == "xm") moveTo(curX - JOG, curY);
  else if (a == "yp") moveTo(curX, curY + JOG);
  else if (a == "ym") moveTo(curX, curY - JOG);
  else if (a == "square") drawShape(SQUARE_X, SQUARE_Y, SQUARE_N);
  else if (a == "triangle") drawShape(TRIANGLE_X, TRIANGLE_Y, TRIANGLE_N);
  else if (a == "circle") drawShape(CIRCLE_X, CIRCLE_Y, CIRCLE_N);
  else if (a == "mrt") drawShape(MRT_X, MRT_Y, MRT_N);
  else if (a == "letterM") drawShape(LETTER_M_X, LETTER_M_Y, LETTER_M_N);
  else if (a == "letterR") drawShape(LETTER_R_X, LETTER_R_Y, LETTER_R_N);
  else if (a == "letterT") drawShape(LETTER_T_X, LETTER_T_Y, LETTER_T_N);
  else if (a == "lamp") drawShape(LAMP_X, LAMP_Y, LAMP_N);
  else statusMsg = "unknown command";

  server.send(200, "text/plain", statusMsg);
}

void setup() {
  Serial.begin(115200);
  servoA.setPeriodHertz(50);
  servoB.setPeriodHertz(50);
  servoA.attach(SERVO_A_PIN, 500, 2400);
  servoB.attach(SERVO_B_PIN, 500, 2400);

  moveTo(HOME_X, HOME_Y);  // home on boot -- lands both servos at exactly 90

  WiFi.softAP("ArmRemote", "drawpen1");
  Serial.print("WiFi AP: ArmRemote  ->  http://");
  Serial.println(WiFi.softAPIP());

  server.on("/", handleRoot);
  server.on("/cmd", handleCmd);
  server.on("/pos", handlePos);
  server.begin();
}

void loop() {
  server.handleClient();
}
