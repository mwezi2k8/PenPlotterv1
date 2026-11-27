# 5-Bar Pen Plotter

By Mwezi

![Assembled pen plotter mounted on the bot](images/cover.jpg)

A two-servo parallel linkage that draws with a pen and takes commands over Wi-Fi.

## Motion demo

![The servos moving the pen plotter linkage on the bench](media/first-motion-test.gif)

[Watch the full motion test](media/first-motion-test.mp4)

![top view](images/arm-top-view.jpg)

Both servos sit on the base and drive two acrylic chains that meet at the pen, so only light links move. That means less wobble than a normal 2-link arm with a servo at the elbow. The full build log is in [JOURNAL.md](JOURNAL.md).

## Specs

| Feature | Details |
| --- | --- |
| Linkage | symmetric 5-bar, 60mm between the servos, 45mm proximal links, 90mm distal links |
| Draw zone | 60 x 60mm safe zone, centered about 99mm in front of the servos |
| Material | one 300 x 200mm sheet of 5mm cast acrylic |
| Servos | 2x SG90, servo B raised so the two chains don't collide |
| Controller | ESP32, servo A on GPIO 18, servo B on GPIO 19 |
| Control | WiFi hotspot `ArmRemote` with a web page for HOME, X/Y jog and shapes |
| Shapes | square, triangle, circle, individual letters, lamp design |

## How it works

For every point, the code works out where the elbow has to be. The proximal link can only reach a circle around its servo, and the elbow also has to be one distal length from the pen, which is a second circle around the target. The elbow is where the two circles cross, and the servo angle is the direction from the servo to that elbow. This runs once per servo for every point.

![two circles](images/ik-two-circles.jpg)

![workspace](images/workspace.png)

![shapes](images/shapes-check.png)

`ik_and_paths.py` checks every point with forward kinematics before it goes anywhere near the servos. The firmware breaks each move into small steps so the servos have time to get there, because they don't report their position back.

## Laser cut parts

![dxf preview](images/dxf-preview.png)

| Part | Qty | What it does |
| --- | --- | --- |
| [Base](images/parts/fusion-base.png) | 1 | holds servo A, the riser for servo B, and bolts onto the chassis through 4 slots |
| [Servo B riser](images/parts/fusion-servo-b-riser.png) | 1 | lifts servo B 10mm so the two chains move in different layers and never collide |
| [Proximal link](images/parts/fusion-proximal-link.png) | 2 | short stiff arm glued to each servo horn |
| [Distal link](images/parts/fusion-distal-link.png) | 2 | long arm with triangle cutouts to save weight but stay stiff |
| [Hub](images/parts/fusion-hub.png) | 1 | joins both chains on one bolt and clamps the pen holder |

`cad/gen_5bar.py` writes `cad/5bar_parts.dxf`, and `cad/make_steps.py` exports every part as a STEP file into `cad/step`. Change the servo slot, link lengths or pen size at the top of the scripts and run them again. Parts are drawn at true size, so set about 0.15mm kerf in the laser software.

## 3D printed parts

| Part | Qty | What it does |
| --- | --- | --- |
| [Nut lock cap](images/parts/nut-lock-cap.png) | 1 per pivot | hex pocket stops the M3 lock nut from turning and covers it so nothing snags |
| [Shoulder gusset](images/parts/shoulder-gusset.png) | 2 | braces the glued shoulder joint so the link can't tilt on the horn |
| [Pen holder housing](images/parts/pen-holder-housing.png) | 1 | plugs into the hub's 13mm pen bore and guides the carriage |
| [Pen carriage](images/parts/pen-holder-carriage.png) | 1 | grips the pen and slides in the housing, so the pen floats on the paper |

STL and 3MF files are in `cad/3d-print`.

## Firmware

| File | What it does |
| --- | --- |
| `firmware/servo_jog_calibration/servo_jog_calibration.ino` | move each servo from the serial monitor (`A90`, `B45`, `Z`, `C`) to find the calibration offsets |
| `firmware/arm_remote_esp32/arm_remote_esp32.ino` | the final code: WiFi remote, IK, smooth moves and all the shapes |
| `code/ik_and_paths.py` | IK, FK check, shape paths and Arduino angle arrays |

The code was written with help from AI. The IK was checked with forward kinematics in Python, and the arm has been moved on the hardware, but the servos were replaced, so the offsets in the final code are still placeholders. Redo the calibration before drawing.

### Setup

1. Install the ESP32 board package and the `ESP32Servo` library in the Arduino IDE
2. Flash `servo_jog_calibration.ino`, command a known angle, measure the real link angle, and work out `OFFSET_A`, `OFFSET_B`, `DIR_A` and `DIR_B`
3. Put those values at the top of `arm_remote_esp32.ino` and flash it
4. Connect your phone to the `ArmRemote` WiFi (password `drawpen1`) and open the IP the serial monitor prints
5. Press HOME first, then try a shape

Power the servos from a separate battery pack, not the ESP32, and tie all the grounds together.

## Mounting

![chassis](images/chassis-plate.jpg)

![arm on chassis](images/arm-on-chassis.jpg)

The base has 4 slots to bolt it onto the bot chassis. The full assembly and calibration guide is in [docs/build-guide](docs/build-guide/README.md).

## Files

| Folder | What's inside |
| --- | --- |
| `cad` | DXF + generator script, STEP files (`cad/step`) and their export script, 3D print files (`cad/3d-print`) |
| `code` | IK and shape path generator |
| `firmware` | calibration sketch and the final WiFi remote code |
| `docs/build-guide` | step by step assembly and calibration guide |
| `images`, `media` | build photos, part renders, plots and the motion test video |

## BOM

| Part | Qty | Unit price (INR) | Total (INR) | Used for |
| --- | --- | --- | --- | --- |
| 5mm cast acrylic sheet 300x200mm (laser cut) | 1 | 400 | 400 | all arm parts |
| SG90 micro servo | 2 | 120 | 240 | shoulder A and B |
| ESP32 DevKit | 1 | 400 | 400 | controller + WiFi remote |
| half breadboard | 2 | 60 | 120 | mounting the ESP32 |
| jumper wires | 1 | 60 | 60 | wiring |
| M3 x16-20mm bolts + nylon lock nuts | 10 | 8 | 80 | elbow and hub pivots |
| M3 nylon washers | 14 | 2 | 28 | between rotating links |
| PLA filament (~40g) | 1 | 60 | 60 | nut caps, gussets, pen holder |
| 4x AA battery holder + cells | 1 | 120 | 120 | servo power |
| pen (~13mm barrel) | 1 | 20 | 20 | drawing |
| CA glue | 1 | 40 | 40 | horn to link bonds |
| **Total** | | | **1568** | |

Same list in [BOM.csv](BOM.csv).
