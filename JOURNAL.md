# 5-Bar Pen Plotter

By Mwezi

Total time spent: 49 hours 30 minutes

## Journal 1 — Picking the design
Time spent: 3 hours

The task was an arm that draws shapes with a pen. The easy way is a 2-link arm with one servo at the shoulder and one at the elbow, but then the elbow servo swings around with the arm and everything wobbles. I went with a 5-bar linkage instead, so both servos sit on the base and only light acrylic links move.

Then I had to size the links. With 60mm between the two servos, 45mm proximal links and 90mm distal links, the reachable area is a big arch in front of the servos. I plotted it to check where a draw zone fits. The 80x80 box I first wanted pokes out of the top, so I went with a safe 60x60mm zone in the middle :D

![Reachable workspace](images/workspace.png)

## Journal 2 — Laser cut parts
Time spent: 3 hours

I made the parts in a Python script (gen_5bar.py) that writes the DXF, so if a servo slot or the pen size is off I just change a number and cut again. It's all on one 300x200mm sheet of 5mm acrylic: the base, a riser plate for servo B, 2 proximal links, 2 distal links and the hub with a pen clamp.

The tricky bit is that both chains are the same flat shape, so if they sit at the same height they hit each other. The fix is to lift servo B by 10mm so its chain moves in a different layer.

![Cut sheet](images/dxf-preview.png)

## Journal 3 — Designing the base
Time spent: 2 hours

The base is a 110 x 46mm plate with 6mm rounded corners. It has a press fit slot for servo A (23 x 12.5mm, sized for an SG90 with a bit of room), and for servo B it only has 4 M3 holes because servo B sits on the riser instead. The 4 long slots in the corners are for bolting the whole arm onto the bot chassis, and I made them slots and not holes so I can slide the arm a few mm to line it up.

Why it helps: everything that doesn't move lives on this one plate, so the distance between the two shoulders is exactly 60mm, which is what all the IK math assumes.

![Base in Fusion](images/parts/fusion-base.png)

## Journal 4 — Servo B riser
Time spent: 1 hour

This small 34 x 22mm plate holds servo B 10mm above the base on 4 M3 standoffs. It has the same servo slot as the base and the same 4 hole pattern, so it just bolts on top.

Why it helps: it puts chain B in a different layer from chain A, so the two arms can cross over each other without crashing. Without it the 5-bar doesn't work at all.

![Servo B riser in Fusion](images/parts/fusion-servo-b-riser.png)

## Journal 5 — Proximal links
Time spent: 1 hour

The proximal link is the first arm, 45mm between holes and 18mm wide. The shoulder end has a 6mm hole that sits over the servo horn and gets glued, the elbow end has a 3.2mm hole for an M3 bolt. I cut two, one per servo.

Why it helps: it's short and wide so it's stiff, and the servo only has to swing this small piece directly.

![Proximal link in Fusion](images/parts/fusion-proximal-link.png)

## Journal 6 — Distal links
Time spent: 1 hour 30 minutes

The distal link is the long arm, 90mm between the two M3 holes and 16mm wide. I added 4 triangle cutouts along the middle, pointing up and down in turns, to make it lighter without making it floppy.

Why it helps: this is the part that swings the furthest, so every gram here makes the servos slower to settle. The triangles cut weight but keep a truss shape so it stays stiff.

![Distal link in Fusion](images/parts/fusion-distal-link.png)

## Journal 7 — End effector hub
Time spent: 1 hour 30 minutes

The hub is where both distal links meet. The left side has the shared M3 pivot, the right side has a 13mm bore for the pen. There's a thin 0.8mm slit cut out from the bore to the edge so it works like a clamp, and a small 1.5mm relief hole at the end of the slit so the acrylic doesn't crack when it flexes.

Why it helps: one bolt joins both chains and the pen at the same point, so the pen tip is exactly where the IK says it is.

![Hub in Fusion](images/parts/fusion-hub.png)

## Journal 8 — Exporting STEP files
Time spent: 1 hour

I wrote make_steps.py to turn every part into a 5mm thick solid and export it as a STEP file, with the same numbers as gen_5bar.py. Each part sits on Z=0 with its main pivot at the origin, so it's easy to put them together in an assembly. It also prints the size and volume of each part so I can check nothing went wrong.

![All laser cut parts (renders)](images/parts/all-laser-parts.png)

## Journal 9 — Mounting the servos
Time spent: 3 hours

I pressed servo A straight into its slot on the base. For servo B I didn't use the acrylic riser with standoffs in the end, I put it on a wooden block instead, which gives it the height it needs to keep the two chains apart. Then I centered both servos and put the horns on.

![Servos on the base](images/servos-on-base.jpg)

## Journal 10 — Assembling the arm
Time spent: 3 hours

The proximal links are glued onto the servo horns. The elbows and the hub are bolted with M3 bolts and lock nuts, with a washer between the layers so the links don't rub. Then I did a shake test, holding the hub and wiggling it, because any play there shows up as wobbly lines later.

![Assembled arm](images/arm-top-view.jpg)

## Journal 11 — Nut lock caps
Time spent: 1 hour

The pivots are M3 bolts with lock nuts, and they kept catching on things. I made a small 12mm round cap, 4mm tall, with a hex pocket on top that the nut sits in and a 3.6mm hole for the bolt to pass through.

Why it helps: the hex pocket stops the nut from turning, so the joint stays at the same tightness, and the round outside covers the sharp nut so nothing snags on it while the arm moves.

![Nut lock cap (render)](images/parts/nut-lock-cap.png)

## Journal 12 — Shoulder gusset
Time spent: 1 hour 30 minutes

The shoulder is the weak spot because the proximal link is only glued onto the servo horn. I made a printed gusset, a 22 x 27 x 18mm wedge with ribs on one side, that braces that joint.

Why it helps: the link can't tilt or peel off the horn when the arm changes direction quickly, so the shoulder angle stays the same as the servo angle.

![Shoulder gusset (render)](images/parts/shoulder-gusset.png)

## Journal 13 — Pen holder housing
Time spent: 2 hours

Holding the pen straight in the acrylic hub meant the pen either pressed too hard or lifted off the paper. So I made a pen holder. The housing is a 24mm tube, 48mm tall, with an 18.4mm bore inside and side slots. At the bottom it has a 13mm stub that plugs straight into the hub's pen bore, so it uses the clamp I already had.

![Pen holder housing (render)](images/parts/pen-holder-housing.png)

## Journal 14 — Pen carriage
Time spent: 2 hours

The carriage is an 18mm tube, 24mm tall, with a 13mm bore for the pen. It slides up and down inside the housing, and it has a slit so it grips the pen.

Why it helps: the pen floats. Its own weight keeps it on the paper, and if the paper is a bit uneven the carriage just slides up instead of the pen digging in or lifting off, so the lines come out even.

![Pen carriage (render)](images/parts/pen-holder-carriage.png)

![Housing + carriage, cut in half](images/parts/pen-holder-section.png)

## Journal 15 — ESP32 and wiring
Time spent: 2 hours

The brain is an ESP32 on a breadboard. Servo A signal goes to GPIO 18 and servo B to GPIO 19. The servos get their own power from a battery pack, not from the ESP32, because two servos can brown out the board's regulator. All the grounds are tied together.

![ESP32](images/esp32.jpg)

![Soldering](images/soldering.jpg)

## Journal 16 — Drawing the wiring in KiCad
Time spent: 3 hours

I had the pin numbers in the code already, but I wanted a drawing I could check without digging through the sketch every time. I used the labels on the ESP32 board and checked them against the code. D18 goes to servo A and D19 goes to servo B.

The ESP32 gets power over USB and the two SG90s run off the 4x AA pack. All three share ground so the servos can read the signal from the ESP32. I gave the controller, battery and servos their own boxes and used the same labels at both ends of the signal wires. Much easier to follow than the jumper wires on the breadboard :D

![Pen plotter wiring in KiCad](images/penplotter-wiring.png)

[KiCad schematic](PenPlotter_Wiring.kicad_sch)

## Journal 17 — Understanding the IK
Time spent: 3 hours

This was the part I had to sit with the longest. To put the pen at a point, I need the two servo angles. The idea that made it click: the proximal link can only reach points on a circle around its servo, and the elbow also has to be exactly one distal length from the target, so that's a second circle around the target. Where the two circles cross is where the elbow has to be. Once I know the elbow, the servo angle is just the direction from the servo to the elbow. I do this twice for every point, once for each servo.

![Two circles idea](images/ik-two-circles.jpg)

![IK notes](images/ik-notes.jpg)

## Journal 18 — IK code and shapes
Time spent: 3 hours

I wrote the IK in ik_and_paths.py. For every point it also runs forward kinematics on the answer to check the pen lands back on the same point, so I know the math is right before the hardware touches it. It makes the square, triangle and circle paths inside the safe zone and prints the angle arrays ready to paste into Arduino.

![Simulated shapes](images/shapes-check.png)

## Journal 19 — First motion test
Time spent: 2 hours

First time moving the links with the servos. No pen yet, just checking that both chains move without hitting each other and that nothing binds.

![First motion test](media/first-motion-test.gif)

## Journal 20 — Calibration
Time spent: 2 hours

The IK angles are measured from horizontal, but the horn is never glued at exactly that angle. So I wrote a small jog sketch (servo_jog_calibration.ino) where I type A90 or B45 in the serial monitor to move a servo. I command a known angle, measure the real angle of the link, and the difference is the offset I add to every angle from the IK.

![Arm with the pen](images/arm-with-pen.jpg)

## Journal 21 — WiFi remote
Time spent: 2 hours

The final code (arm_remote_esp32.ino) makes the ESP32 its own WiFi hotspot with a web page: a HOME button, X/Y jog buttons and a button for every shape. Jog and shapes both go through the same IK function, so there's only one calibration to get right. HOME is set as both servos at 90, and every shape is built around that same point, so HOME and the shapes can never disagree.

![Code concepts](images/code-concepts-notes.jpg)

## Journal 22 — Innovation: drawing without a pen lift
Time spent: 1 hour 30 minutes

The arm has no third servo to lift the pen, so anything I draw has to be one continuous line. The lamp design is one closed stroke. I added big single letters too (M, R, T) that use most of the safe zone.

![One stroke paths](images/one-stroke-paths.png)

## Journal 23 — Innovation: smooth motion without feedback
Time spent: 1 hour

SG90s don't tell the code where they are, so if I jump straight to each point, big moves don't finish before the next command and tiny moves get stuck on friction. In moveTo() I split every move into 1.2 degree sub-steps with 28ms between them and a 60ms pause at each point. It roughly doubles the drawing time but the lines come out much cleaner. I also unwrap the angles so a servo never takes the long way around 180 degrees.

![Servo angles while drawing a circle](images/circle-motion-profile.png)

## Journal 24 — Innovation: the collision fix
Time spent: 1 hour 30 minutes

The biggest problem with a 5-bar cut from one flat sheet is that both chains live in the same plane. Raising servo B by 10mm puts its whole chain in a second layer, so the arms can pass over each other. Washers between every pair of moving links stop them from rubbing, the nut caps keep the pivots from loosening, and the gusset keeps the glued shoulder from flexing. Together that's what keeps the slop out of the joints.

![Riser that lifts chain B](images/parts/fusion-servo-b-riser.png)

![Two layers in the real arm](images/arm-top-view.jpg)

## Journal 25 — Mounting it on the bot
Time spent: 2 hours

The base has slots so the arm bolts onto the bot chassis. The servos got replaced along the way, so the offsets in the code are placeholders from the old servos right now and I need to redo the calibration before the final run.

![Chassis plate](images/chassis-plate.jpg)

![Arm on the chassis](images/arm-on-chassis.jpg)

If you are reading by here, thank you :D
