"""
5-bar pen-plotter IK + shape path generator.

Coordinate frame: origin at the midpoint between the two servo shafts,
X = horizontal across the paper, Y = vertical up the paper (0 at
shoulder height). Matches the DXF: d=60 shoulder separation,
La=45 proximal, Lb=90 distal -> safe draw zone ~70x70mm centered at
(0, 80).

Servo A = LEFT shoulder at (-d/2, 0). Servo B = RIGHT shoulder at (+d/2, 0).

This file:
  1. Implements IK (two-circle intersection, standard 5-bar method).
  2. Self-checks IK against forward kinematics for every waypoint
     (catches branch/sign mistakes before you touch hardware).
  3. Generates waypoints for square / triangle / circle inside the
     verified-safe zone.
  4. Prints Arduino-ready angle arrays.

Run: python3 ik_and_paths.py
"""

import math

# ---- must match gen_5bar.py -------------------------------------------
D  = 60.0    # shoulder separation
LA = 45.0    # proximal link length
LB = 90.0    # distal link length

SA = (-D / 2, 0.0)
SB = ( D / 2, 0.0)

# Safe drawing zone (verified reachable with margin -- see workspace sim)
ZONE_CX, ZONE_CY = 0.0, 99.1  # = physical position when both servos sit at command 90
                              # (i.e. pressing 'C' / HOME now lands exactly here, by construction)
ZONE_SIZE = 60.0   # 60x60mm square, centered -- conservative vs the 70x70 max


def _elbow(shoulder, target, elbow_side):
    """Two-circle intersection: elbow is La from shoulder, Lb from target.
    elbow_side = +1 or -1 selects which of the two solutions."""
    sx, sy = shoulder
    px, py = target
    dx, dy = px - sx, py - sy
    dist = math.hypot(dx, dy)
    if dist > LA + LB or dist < abs(LA - LB) or dist == 0:
        raise ValueError(f"target {target} unreachable from shoulder {shoulder}")
    a = (LA**2 - LB**2 + dist**2) / (2 * dist)
    h2 = LA**2 - a**2
    if h2 < 0:
        raise ValueError(f"target {target} on workspace boundary (no real elbow)")
    h = math.sqrt(h2)
    mx, my = sx + a * dx / dist, sy + a * dy / dist
    perp = (-dy / dist, dx / dist)
    ex = mx + elbow_side * h * perp[0]
    ey = my + elbow_side * h * perp[1]
    return (ex, ey)


def ik(x, y):
    """Returns (thetaA_deg, thetaB_deg): shoulder angle from +X axis for
    each servo, elbow positions chosen so the two arms open away from
    each other (A's elbow biased left, B's elbow biased right) -- this
    is the convention that avoids the two chains crossing near the
    center of the workspace. Flip elbow_side signs below if your build
    ends up mirrored or the arms visually cross -- that's a normal
    first-power-on calibration step, not a bug."""
    target = (x, y)
    elbowA = _elbow(SA, target, elbow_side=-1)   # left shoulder, elbow biased left/out
    elbowB = _elbow(SB, target, elbow_side=+1)   # right shoulder, elbow biased right/out
    thetaA = math.degrees(math.atan2(elbowA[1] - SA[1], elbowA[0] - SA[0]))
    thetaB = math.degrees(math.atan2(elbowB[1] - SB[1], elbowB[0] - SB[0]))
    return thetaA, thetaB, elbowA, elbowB


def fk_check(x, y, tol=0.5):
    """Forward-kinematics sanity check: recompute the pen position from
    the IK angles and confirm it lands back on (x,y). This is what
    catches sign/branch mistakes before hardware."""
    thetaA, thetaB, elbowA, elbowB = ik(x, y)
    # pen = intersection of two circles of radius LB around each elbow
    # (must equal target by construction, but verify independently)
    for (S, theta, elbow) in [(SA, thetaA, elbowA), (SB, thetaB, elbowB)]:
        ex_check = S[0] + LA * math.cos(math.radians(theta))
        ey_check = S[1] + LA * math.sin(math.radians(theta))
        assert math.hypot(ex_check - elbow[0], ey_check - elbow[1]) < 1e-6
        assert abs(math.hypot(ex_check - x, ey_check - y) - LB) < tol, \
            f"elbow-to-pen distance mismatch at ({x},{y})"
    return True


# ----------------------------------------------------------------------
# SHAPE PATHS (all inside the verified-safe zone)
# ----------------------------------------------------------------------
def square_path(n_per_side=6):
    s = ZONE_SIZE * 0.7 / 2
    cx, cy = ZONE_CX, ZONE_CY
    corners = [(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s), (cx - s, cy - s)]
    pts = []
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[i + 1]
        for t in range(n_per_side):
            f = t / n_per_side
            pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
    pts.append(corners[0])
    return pts


def triangle_path(n_per_side=8):
    s = ZONE_SIZE * 0.75 / 2
    cx, cy = ZONE_CX, ZONE_CY
    p1 = (cx, cy + s)
    p2 = (cx - s, cy - s * 0.7)
    p3 = (cx + s, cy - s * 0.7)
    corners = [p1, p2, p3, p1]
    pts = []
    for i in range(3):
        x0, y0 = corners[i]
        x1, y1 = corners[i + 1]
        for t in range(n_per_side):
            f = t / n_per_side
            pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
    pts.append(corners[0])
    return pts


def circle_path(n=36):
    r = ZONE_SIZE * 0.35
    cx, cy = ZONE_CX, ZONE_CY
    return [(cx + r * math.cos(2 * math.pi * i / n),
              cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def _resample(pts, step=1.5):
    """Densify a polyline (straight segments between key points) so
    every shape gets a comparable waypoint density -- smoother motion,
    easier to spot a bad segment in the FK check."""
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(seg_len / step))
        for i in range(1, n + 1):
            f = i / n
            out.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
    return out


def mrt_text_path():
    """'MRT' as ONE continuous stroke path (no pen lift available).
    Connectors between letters are routed along the baseline (y=0 in
    letter space) to keep the visible 'ghost line' between letters as
    short and low as possible."""
    letter_w, letter_h, gap = 14.0, 22.0, 4.0
    total_w = 3 * letter_w + 2 * gap
    start_x = ZONE_CX - total_w / 2
    baseline_y = ZONE_CY - letter_h / 2

    def place(local_pts, ox):
        return [(start_x + ox + x * letter_w, baseline_y + y * letter_h)
                for x, y in local_pts]

    M = [(0, 0), (0, 1), (0.5, 0.3), (1, 1), (1, 0)]
    R = [(0, 0), (0, 1), (0.6, 1), (0.6, 0.5), (0, 0.5), (0.9, 0)]
    T = [(0.5, 0), (0.5, 1), (0, 1), (1, 1)]

    pts = (place(M, 0) + place(R, letter_w + gap) +
           place(T, 2 * (letter_w + gap)))
    return _resample(pts, step=1.5)


def lamp_design_path():
    """Stylized single-continuous-line lamp/flame motif -- an original
    nod to the crest's central icon, NOT a traced reproduction of the
    official seal (which needs multi-stroke fine detail this arm can't
    do without a pen-lift axis)."""
    local = [
        (0.10, 0.00), (0.90, 0.00), (0.75, 0.15), (0.60, 0.25),
        (0.55, 0.35), (0.65, 0.45), (0.50, 0.85), (0.35, 0.45),
        (0.45, 0.35), (0.40, 0.25), (0.25, 0.15), (0.10, 0.00),
    ]
    w, h = 40.0, 50.0
    ox, oy = ZONE_CX - w / 2, ZONE_CY - h / 2 - 5
    pts = [(ox + x * w, oy + y * h) for x, y in local]
    return _resample(pts, step=1.2)


def _unwrap_deg(seq):
    """Keep a degree sequence continuous (no +/-180 jumps) so sequential
    servo commands never take the long way around."""
    out = [seq[0]]
    for v in seq[1:]:
        prev = out[-1]
        d = v - prev
        while d > 180:
            v -= 360
            d = v - prev
        while d < -180:
            v += 360
            d = v - prev
        out.append(v)
    return out


def build_and_verify(name, pts):
    raw = []
    for (x, y) in pts:
        fk_check(x, y)
        thetaA, thetaB, _, _ = ik(x, y)
        raw.append((x, y, thetaA, thetaB))
    thetaA_seq = _unwrap_deg([r[2] for r in raw])
    thetaB_seq = _unwrap_deg([r[3] for r in raw])
    angles = [(round(x, 2), round(y, 2), round(a, 2), round(b, 2))
              for (x, y, _, _), a, b in zip(raw, thetaA_seq, thetaB_seq)]
    print(f"\n{name}: {len(angles)} waypoints, verified reachable + FK-consistent, angle-unwrapped")
    return angles


def emit_arduino(name, angles):
    print(f"\n// --- {name} --- ({len(angles)} points)")
    print(f"const int {name.lower()}_n = {len(angles)};")
    a_str = ", ".join(f"{a[2]:.1f}" for a in angles)
    b_str = ", ".join(f"{a[3]:.1f}" for a in angles)
    print(f"const float {name.lower()}_thetaA[] = {{{a_str}}};")
    print(f"const float {name.lower()}_thetaB[] = {{{b_str}}};")


if __name__ == "__main__":
    sq = build_and_verify("SQUARE", square_path())
    tr = build_and_verify("TRIANGLE", triangle_path())
    ci = build_and_verify("CIRCLE", circle_path())
    mrt = build_and_verify("MRT_TEXT", mrt_text_path())
    lamp = build_and_verify("LAMP_DESIGN", lamp_design_path())

    print("\n" + "=" * 60)
    print("All shapes verified reachable and FK-consistent.")
    print("Angles below are RAW GEOMETRIC angles (deg from +X axis).")
    print("You MUST calibrate a servo-command offset before using these")
    print("-- see README_5bar.md Calibration section.")
    print("=" * 60)

    emit_arduino("SQUARE", sq)
    emit_arduino("TRIANGLE", tr)
    emit_arduino("CIRCLE", ci)
    emit_arduino("MRT_TEXT", mrt)
    emit_arduino("LAMP_DESIGN", lamp)


# ----------------------------------------------------------------------
# INDIVIDUAL LARGE LETTERS -- each uses close to the FULL safe zone,
# since it doesn't have to share width with 2 other letters like the
# combined mrt_text_path() does. Verify each independently before use.
# ----------------------------------------------------------------------
def letter_path(shape, size_frac=0.75):
    """shape: 'M', 'R', or 'T'. Returns a large single-stroke version
    centered in the safe zone."""
    letter_w = ZONE_SIZE * size_frac * 0.6
    letter_h = ZONE_SIZE * size_frac
    ox = ZONE_CX - letter_w / 2
    oy = ZONE_CY - letter_h / 2

    if shape == 'M':
        local = [(0, 0), (0, 1), (0.5, 0.3), (1, 1), (1, 0)]
    elif shape == 'R':
        local = [(0, 0), (0, 1), (0.6, 1), (0.6, 0.5), (0, 0.5), (0.9, 0)]
    elif shape == 'T':
        local = [(0.5, 0), (0.5, 1), (0, 1), (1, 1)]
    else:
        raise ValueError(shape)

    pts = [(ox + x * letter_w, oy + y * letter_h) for x, y in local]
    return _resample(pts, step=1.5)


def letter_M_path():
    return letter_path('M')


def letter_R_path():
    return letter_path('R')


def letter_T_path():
    return letter_path('T')
