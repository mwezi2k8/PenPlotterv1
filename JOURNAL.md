<div align="center">
  <h1>5-Bar Pen Plotter</h1>
  <h3>By Shadow</h3>
  <h3>Total Time Spent : 23.25 Hours</h3>
</div>

---

### Journal #1 Picking the design
Time spent : 1.5 hours   

The task was an arm that draws shapes with a pen. The easy way is a 2-link arm with one servo at the shoulder and one at the elbow, but then the elbow servo swings around with the arm and everything wobbles. I went with a 5-bar linkage instead, so both servos sit on the base and only light acrylic links move.

Then I had to size the links. With 60mm between the two servos, 45mm proximal links and 90mm distal links, the reachable area is a big arch in front of the servos. I plotted it to check where a draw zone fits. The 80x80 box I first wanted pokes out of the top, so I went with a safe 60x60mm zone in the middle :D

<div align="center">

| Reachable workspace |
| --- |
| <img width="500" alt="Reachable workspace" src="images/workspace.png" /> |

</div>

---

### Journal #2 Laser cut parts
Time spent : 1.5 hours   

I made the parts in a Python script (gen_5bar.py) that writes the DXF, so if a servo slot or the pen size is off I just change a number and cut again. It's all on one 300x200mm sheet of 5mm acrylic: the base, a riser plate for servo B, 2 proximal links, 2 distal links and the hub with a pen clamp.

The tricky bit is that both chains are the same flat shape, so if they sit at the same height they hit each other. The fix is to lift servo B by 10mm so its chain moves in a different layer.

<div align="center">

| Cut sheet |
| --- |
| <img width="500" alt="Cut sheet" src="images/dxf-preview.png" /> |

</div>

---

### Journal #3 Designing the base
Time spent : 1 hour   

The base is a 110 x 46mm plate with 6mm rounded corners. It has a press fit slot for servo A (23 x 12.5mm, sized for an SG90 with a bit of room), and for servo B it only has 4 M3 holes because servo B sits on the riser instead. The 4 long slots in the corners are for bolting the whole arm onto the bot chassis, and I made them slots and not holes so I can slide the arm a few mm to line it up.

Why it helps: everything that doesn't move lives on this one plate, so the distance between the two shoulders is exactly 60mm, which is what all the IK math assumes.

<div align="center">

| Base in Fusion |
| --- |
| <img width="500" alt="Base in Fusion" src="images/parts/fusion-base.png" /> |

</div>

---

### Journal #4 Servo B riser
Time spent : 0.5 hours   

This small 34 x 22mm plate holds servo B 10mm above the base on 4 M3 standoffs. It has the same servo slot as the base and the same 4 hole pattern, so it just bolts on top.

Why it helps: it puts chain B in a different layer from chain A, so the two arms can cross over each other without crashing. Without it the 5-bar doesn't work at all.

<div align="center">

| Servo B riser in Fusion |
| --- |
| <img width="500" alt="Servo B riser in Fusion" src="images/parts/fusion-servo-b-riser.png" /> |

</div>

---

### Journal #5 Proximal links
Time spent : 0.5 hours   

The proximal link is the first arm, 45mm between holes and 18mm wide. The shoulder end has a 6mm hole that sits over the servo horn and gets glued, the elbow end has a 3.2mm hole for an M3 bolt. I cut two, one per servo.

Why it helps: it's short and wide so it's stiff, and the servo only has to swing this small piece directly.

<div align="center">

| Proximal link in Fusion |
| --- |
| <img width="500" alt="Proximal link in Fusion" src="images/parts/fusion-proximal-link.png" /> |

</div>

---

### Journal #6 Distal links
Time spent : 0.75 hours   

The distal link is the long arm, 90mm between the two M3 holes and 16mm wide. I added 4 triangle cutouts along the middle, pointing up and down in turns, to make it lighter without making it floppy.

Why it helps: this is the part that swings the furthest, so every gram here makes the servos slower to settle. The triangles cut weight but keep a truss shape so it stays stiff.

<div align="center">

| Distal link in Fusion |
| --- |
| <img width="500" alt="Distal link in Fusion" src="images/parts/fusion-distal-link.png" /> |

</div>

---

### Journal #7 End effector hub
Time spent : 0.75 hours   

The hub is where both distal links meet. The left side has the shared M3 pivot, the right side has a 13mm bore for the pen. There's a thin 0.8mm slit cut out from the bore to the edge so it works like a clamp, and a small 1.5mm relief hole at the end of the slit so the acrylic doesn't crack when it flexes.

Why it helps: one bolt joins both chains and the pen at the same point, so the pen tip is exactly where the IK says it is.

<div align="center">

| Hub in Fusion |
| --- |
| <img width="500" alt="Hub in Fusion" src="images/parts/fusion-hub.png" /> |

</div>

---

### Journal #8 Exporting STEP files
Time spent : 0.5 hours   

I wrote make_steps.py to turn every part into a 5mm thick solid and export it as a STEP file, with the same numbers as gen_5bar.py. Each part sits on Z=0 with its main pivot at the origin, so it's easy to put them together in an assembly. It also prints the size and volume of each part so I can check nothing went wrong.

<div align="center">

| All laser cut parts (renders) |
| --- |
| <img width="500" alt="All laser cut parts (renders)" src="images/parts/all-laser-parts.png" /> |

</div>

---

### Journal #9 Mounting the servos
Time spent : 1.5 hours   

I pressed servo A straight into its slot on the base. For servo B I didn't use the acrylic riser with standoffs in the end, I put it on a wooden block instead, which gives it the height it needs to keep the two chains apart. Then I centered both servos and put the horns on.

<div align="center">

| Servos on the base |
| --- |
| <img width="500" alt="Servos on the base" src="images/servos-on-base.jpg" /> |

</div>

---

### Journal #10 Assembling the arm
Time spent : 1.5 hours   

The proximal links are glued onto the servo horns. The elbows and the hub are bolted with M3 bolts and lock nuts, with a washer between the layers so the links don't rub. Then I did a shake test, holding the hub and wiggling it, because any play there shows up as wobbly lines later.

<div align="center">

| Assembled arm |
| --- |
| <img width="500" alt="Assembled arm" src="images/arm-top-view.jpg" /> |

</div>

---

### Journal #11 Nut lock caps
Time spent : 0.5 hours   

The pivots are M3 bolts with lock nuts, and they kept catching on things. I made a small 12mm round cap, 4mm tall, with a hex pocket on top that the nut sits in and a 3.6mm hole for the bolt to pass through.

Why it helps: the hex pocket stops the nut from turning, so the joint stays at the same tightness, and the round outside covers the sharp nut so nothing snags on it while the arm moves.

<div align="center">

| Nut lock cap (render) |
| --- |
| <img width="500" alt="Nut lock cap (render)" src="images/parts/nut-lock-cap.png" /> |

</div>

---

### Journal #12 Shoulder gusset
Time spent : 0.75 hours   

The shoulder is the weak spot because the proximal link is only glued onto the servo horn. I made a printed gusset, a 22 x 27 x 18mm wedge with ribs on one side, that braces that joint.

Why it helps: the link can't tilt or peel off the horn when the arm changes direction quickly, so the shoulder angle stays the same as the servo angle.

<div align="center">

| Shoulder gusset (render) |
| --- |
| <img width="500" alt="Shoulder gusset (render)" src="images/parts/shoulder-gusset.png" /> |

</div>

---

### Journal #13 Pen holder housing
Time spent : 1 hour   

Holding the pen straight in the acrylic hub meant the pen either pressed too hard or lifted off the paper. So I made a pen holder. The housing is a 24mm tube, 48mm tall, with an 18.4mm bore inside and side slots. At the bottom it has a 13mm stub that plugs straight into the hub's pen bore, so it uses the clamp I already had.

<div align="center">

| Pen holder housing (render) |
| --- |
| <img width="500" alt="Pen holder housing (render)" src="images/parts/pen-holder-housing.png" /> |

</div>

---

### Journal #14 Pen carriage
Time spent : 1 hour   

The carriage is an 18mm tube, 24mm tall, with a 13mm bore for the pen. It slides up and down inside the housing, and it has a slit so it grips the pen.

Why it helps: the pen floats. Its own weight keeps it on the paper, and if the paper is a bit uneven the carriage just slides up instead of the pen digging in or lifting off, so the lines come out even.

<div align="center">

| Pen carriage (render) |
| --- |
| <img width="500" alt="Pen carriage (render)" src="images/parts/pen-holder-carriage.png" /> |

</div>

<div align="center">

| Housing + carriage, cut in half |
| --- |
| <img width="500" alt="Housing + carriage, cut in half" src="images/parts/pen-holder-section.png" /> |

</div>

---

### Journal #15 ESP32 and wiring
Time spent : 1 hour   

The brain is an ESP32 on a breadboard. Servo A signal goes to GPIO 18 and servo B to GPIO 19. The servos get their own power from a battery pack, not from the ESP32, because two servos can brown out the board's regulator. All the grounds are tied together.

<div align="center">

| ESP32 |
| --- |
| <img width="500" alt="ESP32" src="images/esp32.jpg" /> |

</div>

<div align="center">

| Soldering |
| --- |
| <img width="500" alt="Soldering" src="images/soldering.jpg" /> |

</div>

---

### Journal #16 Understanding the IK
Time spent : 1.5 hours   

This was the part I had to sit with the longest. To put the pen at a point, I need the two servo angles. The idea that made it click: the proximal link can only reach points on a circle around its servo, and the elbow also has to be exactly one distal length from the target, so that's a second circle around the target. Where the two circles cross is where the elbow has to be. Once I know the elbow, the servo angle is just the direction from the servo to the elbow. I do this twice for every point, once for each servo.

<div align="center">

| Two circles idea |
| --- |
| <img width="500" alt="Two circles idea" src="images/ik-two-circles.jpg" /> |

</div>

<div align="center">

| IK notes |
| --- |
| <img width="500" alt="IK notes" src="images/ik-notes.jpg" /> |

</div>

---

### Journal #17 IK code and shapes
Time spent : 1.5 hours   

I wrote the IK in ik_and_paths.py. For every point it also runs forward kinematics on the answer to check the pen lands back on the same point, so I know the math is right before the hardware touches it. It makes the square, triangle and circle paths inside the safe zone and prints the angle arrays ready to paste into Arduino.

<div align="center">

| Simulated shapes |
| --- |
| <img width="500" alt="Simulated shapes" src="images/shapes-check.png" /> |

</div>

---

### Journal #18 First motion test
Time spent : 1 hour   

First time moving the links with the servos. No pen yet, just checking that both chains move without hitting each other and that nothing binds.

<div align="center">

| First motion test |
| --- |
| <img width="500" alt="First motion test" src="media/first-motion-test.gif" /> |

</div>

---

### Journal #19 Calibration
Time spent : 1 hour   

The IK angles are measured from horizontal, but the horn is never glued at exactly that angle. So I wrote a small jog sketch (servo_jog_calibration.ino) where I type A90 or B45 in the serial monitor to move a servo. I command a known angle, measure the real angle of the link, and the difference is the offset I add to every angle from the IK.

<div align="center">

| Arm with the pen |
| --- |
| <img width="500" alt="Arm with the pen" src="images/arm-with-pen.jpg" /> |

</div>

---

### Journal #20 WiFi remote
Time spent : 1 hour   

The final code (arm_remote_esp32.ino) makes the ESP32 its own WiFi hotspot with a web page: a HOME button, X/Y jog buttons and a button for every shape. Jog and shapes both go through the same IK function, so there's only one calibration to get right. HOME is set as both servos at 90, and every shape is built around that same point, so HOME and the shapes can never disagree.

<div align="center">

| Code concepts |
| --- |
| <img width="500" alt="Code concepts" src="images/code-concepts-notes.jpg" /> |

</div>

---

### Journal #21 Innovation: drawing without a pen lift
Time spent : 0.75 hours   

The arm has no third servo to lift the pen, so anything I draw has to be one continuous line. For the MRT text I made all three letters one stroke and routed the jumps between letters along the bottom line, so the extra line between letters is as short and low as possible. The lamp design is also one closed stroke. I added big single letters too (M, R, T) that use most of the safe zone.

<div align="center">

| One stroke paths |
| --- |
| <img width="500" alt="One stroke paths" src="images/one-stroke-paths.png" /> |

</div>

---

### Journal #22 Innovation: smooth motion without feedback
Time spent : 0.5 hours   

SG90s don't tell the code where they are, so if I jump straight to each point, big moves don't finish before the next command and tiny moves get stuck on friction. In moveTo() I split every move into 1.2 degree sub-steps with 28ms between them and a 60ms pause at each point. It roughly doubles the drawing time but the lines come out much cleaner. I also unwrap the angles so a servo never takes the long way around 180 degrees.

<div align="center">

| Servo angles while drawing a circle |
| --- |
| <img width="500" alt="Servo angles while drawing a circle" src="images/circle-motion-profile.png" /> |

</div>

---

### Journal #23 Innovation: the collision fix
Time spent : 0.75 hours   

The biggest problem with a 5-bar cut from one flat sheet is that both chains live in the same plane. Raising servo B by 10mm puts its whole chain in a second layer, so the arms can pass over each other. Washers between every pair of moving links stop them from rubbing, the nut caps keep the pivots from loosening, and the gusset keeps the glued shoulder from flexing. Together that's what keeps the slop out of the joints.

<div align="center">

| Riser that lifts chain B |
| --- |
| <img width="500" alt="Riser that lifts chain B" src="images/parts/fusion-servo-b-riser.png" /> |

</div>

<div align="center">

| Two layers in the real arm |
| --- |
| <img width="500" alt="Two layers in the real arm" src="images/arm-top-view.jpg" /> |

</div>

---

### Journal #24 Mounting it on the bot
Time spent : 1 hour   

The base has slots so the arm bolts onto the XLR8 bot chassis. The servos got replaced along the way, so the offsets in the code are placeholders from the old servos right now and I need to redo the calibration before the final run.

<div align="center">

| Chassis plate |
| --- |
| <img width="500" alt="Chassis plate" src="images/chassis-plate.jpg" /> |

</div>

<div align="center">

| Arm on the chassis |
| --- |
| <img width="500" alt="Arm on the chassis" src="images/arm-on-chassis.jpg" /> |

</div>

---

If you are reading by here, thank you :D
