<div align="center">
  <h1>5-Bar Pen Plotter</h1>
  <h3>By Shadow</h3>
  <h3>Total Time Spent : 14 Hours</h3>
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

I made the parts in a Python script (gen_5bar.py) that writes the DXF, so if a servo slot or the pen size is off I just change a number and cut again. It's all on one 300x200mm sheet of 5mm acrylic: the base, a riser plate for servo B, 2 proximal links, 2 distal links with triangle cutouts to make them lighter, and the hub with a pen clamp.

The tricky bit is that both chains are the same flat shape, so if they sit at the same height they hit each other. The fix is to lift servo B by 10mm so its chain moves in a different layer.

<div align="center">

| Cut sheet |
| --- |
| <img width="500" alt="Cut sheet" src="images/dxf-preview.png" /> |

</div>

---

### Journal #3 Mounting the servos
Time spent : 1.5 hours   

I pressed servo A straight into its slot on the base. For servo B I didn't use the acrylic riser with standoffs in the end, I put it on a wooden block instead, which gives it the height it needs to keep the two chains apart. Then I centered both servos and put the horns on.

<div align="center">

| Servos on the base |
| --- |
| <img width="500" alt="Servos on the base" src="images/servos-on-base.jpg" /> |

</div>

---

### Journal #4 Assembling the arm
Time spent : 1.5 hours   

The proximal links are glued onto the servo horns. The elbows and the hub are bolted with M3 bolts and lock nuts, with a washer between the layers so the links don't rub. I put the pen in a holder on the hub. Then I did a shake test, holding the hub and wiggling it, because any play there shows up as wobbly lines later.

<div align="center">

| Assembled arm |
| --- |
| <img width="500" alt="Assembled arm" src="images/arm-top-view.jpg" /> |

</div>

---

### Journal #5 ESP32 and wiring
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

### Journal #6 Understanding the IK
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

### Journal #7 IK code and shapes
Time spent : 1.5 hours   

I wrote the IK in ik_and_paths.py. For every point it also runs forward kinematics on the answer to check the pen lands back on the same point, so I know the math is right before the hardware touches it. It makes the square, triangle and circle paths inside the safe zone, plus MRT text and a lamp design as one continuous line each, since the arm has no pen lift. It prints the angle arrays ready to paste into Arduino.

<div align="center">

| Simulated shapes |
| --- |
| <img width="500" alt="Simulated shapes" src="images/shapes-check.png" /> |

</div>

---

### Journal #8 First motion test
Time spent : 1 hour   

First time moving the links with the servos. No pen yet, just checking that both chains move without hitting each other and that nothing binds.

<div align="center">

| First motion test |
| --- |
| <img width="500" alt="First motion test" src="media/first-motion-test.gif" /> |

</div>

---

### Journal #9 Calibration
Time spent : 1 hour   

The IK angles are measured from horizontal, but the horn is never glued at exactly that angle. So I wrote a small jog sketch (servo_jog_calibration.ino) where I type A90 or B45 in the serial monitor to move a servo. I command a known angle, measure the real angle of the link, and the difference is the offset I add to every angle from the IK.

<div align="center">

| Arm with the pen |
| --- |
| <img width="500" alt="Arm with the pen" src="images/arm-with-pen.jpg" /> |

</div>

---

### Journal #10 WiFi remote and smooth motion
Time spent : 1 hour   

The final code (arm_remote_esp32.ino) makes the ESP32 its own WiFi hotspot with a web page: a HOME button, X/Y jog buttons and a button for every shape. Jog and shapes both go through the same IK function, so there's only one calibration to get right. The servos don't tell the code where they are, so instead of jumping to each point I break every move into small steps with a short delay, which gives the servo time to catch up.

<div align="center">

| Code concepts |
| --- |
| <img width="500" alt="Code concepts" src="images/code-concepts-notes.jpg" /> |

</div>

---

### Journal #11 Mounting it on the bot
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
