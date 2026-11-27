# MRT x XLR8 — 5-Bar Pen Plotter: All-Nighter Build Guide

14 hours, from scratch. This is written to be executed in order, in
parallel across your team. Don't reorder unless you know why.

## 0. The bet you're making (read once, then don't relitigate it)
Both servos live on the base → ~60% less swinging mass than a serial
2-link arm → faster settle, less vibration, better line quality and
consistency. That's the whole reason to do this. The cost is a second
moving chain that must never physically touch the first, and 5 pivot
points instead of 2 (more places for slop to creep in). Every step
below exists to kill one of those two risks. Don't skip the washers.

## 1. Bill of materials
- 5mm cast acrylic, ≥300×200mm (1 sheet, parts already nested)
- 2x SG90 / MG90S micro servo + horns (confirm body ≈22.2×11.8mm —
  if not, edit `SERVO_SLOT_L/W` in `gen_5bar.py` and re-cut)
- 4x M3×10mm nylon standoffs (Servo B riser)
- ~10x M3×16–20mm bolts + nylon-insert lock nuts (elbow + hub pivots)
- ~14x M3 nylon washers (2 per rotating interface — do not skip)
- 1x pen/marker, ~13mm barrel (measure it — edit `PEN_D` if off)
- Thin CA glue (super glue) for horn-to-link bonds
- A hand drill + 1.5–2mm bit (on-site pilot holes, see §4)

## 2. Cut it (30–45 min machine time)
File: `xlr8_5bar_parts.dxf` on `CUT` layer (labels on `ETCH`, optional,
turn off if you don't want a second pass). Sheet 300×200mm, single 5mm
acrylic. Set kerf offset ≈0.15mm in your laser software — parts are
drawn at true nominal size.

Parts you'll get:
| Part | Qty | Role |
|---|---|---|
| Base | 1 | Chassis mount + Servo A direct slot + Servo B standoff holes |
| Servo B Riser | 1 | Carries Servo B 10mm proud of the base |
| Proximal Link | 2 | Shoulder → elbow, one per chain |
| Distal Link | 2 | Elbow → hub, one per chain |
| End-Effector Hub | 1 | Shared pivot for both distal links + pen clamp |

## 3. The collision-avoidance scheme (understand this before assembling)
Chain A (Servo A → Proximal A → Distal A) and Chain B are cut from the
**same flat silhouette** and will physically collide unless separated
in depth. The fix:

- **Servo A** press-fits straight into the Base plate. Flush. Zero offset.
- **Servo B** mounts on the **Riser plate**, which stands off the Base
  on 4× M3×10 nylon standoffs — i.e. Servo B's shaft ends up **10mm in
  front of** Servo A's shaft.
- Because Chain B starts 10mm forward, its entire proximal + distal
  link stays in that forward plane automatically. No collision, no
  further offset needed anywhere else in Chain B.
- At every pivot (elbow, hub) put a **nylon washer between the two
  rotating layers** — this is what stops adjacent links from binding
  or scraping paint/material off each other over repeated cycles. Two
  washers at the hub (link–hub, hub–link), one at each elbow.

If you only remember one sentence from this section: **Servo A flush,
Servo B on the riser, washer at every joint.**

## 4. Assemble — do this in order
1. **Base**: press Servo A into its slot. Bolt the Riser plate onto
   the base via the 4 standoffs (don't overtighten — nylon strips
   easily). Press Servo B into the Riser.
2. **Horns**: power both servos, center them (90°, or your controller's
   neutral), press a horn onto each shaft.
3. **Shoulder joints (glue-on, not bolted)**: hold each Proximal Link
   over its horn in the desired zero-position orientation (see §5 —
   decide this *before* gluing). Mark it. **Use the horn's own arms as
   a drill jig**: hand-drill 2 small pilot holes through the link into
   the horn arms, run 2 tiny self-tapping screws, then run a thin bead
   of CA glue around the joint. This is more reliable than trying to
   match a horn hole pattern blind.
4. **Elbow joints**: M3 bolt through Proximal + Distal link, 1 nylon
   washer between them, nylon lock nut on the far side. Snug, not
   crushed — the link must spin freely with zero perceptible wobble.
   Same for both chains.
5. **Hub joint**: stack Distal-A → washer → Hub → washer → Distal-B on
   one M3 bolt (~M3×20–25mm depending on your actual stack height),
   lock nut on the end. Spin-test it — should rotate freely with no
   binding.
6. **Pen**: press the pen into the hub's slit-clamp bore. If it's
   loose, wrap a turn of tape around the barrel. If the acrylic looks
   like it's about to crack at the slit, back off — the relief hole is
   there to stop that, but don't force an oversized pen in.
7. **Shake test the whole thing** before it goes anywhere near a
   servo tester or code: grab the hub, gently wiggle. Any play you
   feel here is play that shows up as line wobble later. Chase it out
   now (tighten the offending joint) rather than after you've started
   calibrating.

## 5. Calibration (do this before running any shape)
Geometric IK angles (from `ik_and_paths.py`) assume 0° = horizontal,
measured from each servo's own shoulder. Your physical horn zero-glue
position almost certainly isn't at exactly that angle. Fix:

1. Command both servos to a known PWM/angle value (e.g. 90°) via a
   basic servo-sweep test sketch.
2. With the arm powered and both servos held at that command value,
   **measure the actual physical angle** of each proximal link off a
   protractor or against a printed angle guide.
3. `offset = commanded_angle − measured_geometric_angle`. Apply this
   offset (and check the sign/direction — if the servo turns the wrong
   way, negate the geometric angle before adding the offset) to every
   value coming out of `ik_and_paths.py` before sending it as a servo
   command.
4. Sanity check: command the arm to the IK angles for the **center of
   the safe zone** `(0, 80)` first. The pen tip should land roughly
   80mm out from the shoulders, on the paper's centerline. If it's
   wildly off, your offset or sign is wrong — fix it here before
   trying a full shape.

## 6. Run a shape
`ik_and_paths.py` already:
- Computes IK for every waypoint of the square/triangle/circle.
- Self-verifies each one against forward kinematics (so you know the
  math is right before hardware is involved).
- Unwraps the angle sequences so servo commands never take the long
  way around ±180°.
- Prints ready-to-paste Arduino `float[]` arrays for `thetaA`/`thetaB`.

Apply your §5 calibration offset to those arrays (either in a
post-processing step, or bake it into the Arduino loop:
`servo.write(thetaA[i] + OFFSET_A)`), then step through the array with
a small delay between points (start with 150–250ms/point, tighten once
it's stable — too fast will bounce the pen off the paper). If a shape
comes out mirrored or rotated, it's almost always a sign error in the
calibration offset, not a geometry bug — the IK has already been
verified against forward kinematics for every point in this file.

## 7. If you run low on time
Cut scope in this order, not randomly:
1. Skip "MRT" text and the bonus complex-shape — square/triangle/circle
   are the graded minimum.
2. Skip fine-tuning point density (drop `n_per_side`/`n` in
   `ik_and_paths.py` for fewer, coarser waypoints — still draws the
   shape, just less smooth).
3. **Do not** skip the shake test or the washers — that's where
   all-nighter builds actually fail on run day (loose joints), not in
   the code.
4. If Chain B genuinely won't behave (riser too fiddly under time
   pressure), you can fall back to the serial 2-link arm design
   (`xlr8_arm_parts.dxf` from earlier) — simpler kinematics, one servo
   per link, no depth-offset problem at all. Slower and less accurate,
   but a working slow arm beats a non-functional fast one on scoring
   day. Keep that file on hand as your insurance policy.

## 8. Files in this delivery
- `xlr8_5bar_parts.dxf` — laser-ready parts, true size, kerf-uncompensated
- `gen_5bar.py` — parametric generator (edit constants, re-run, re-cut)
- `ik_and_paths.py` — IK, FK self-check, shape waypoints, Arduino arrays
- `5bar_preview.png` — what you're about to cut
- `workspace.png` — reachable zone, used to size La/Lb/d
- `shapes_check.png` — simulated pen paths for square/triangle/circle
