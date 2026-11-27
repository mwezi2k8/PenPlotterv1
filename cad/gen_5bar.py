"""
5-Bar Parallel Linkage Pen Plotter
Laser-cut part generator (5mm cast acrylic, single sheet)

Symmetric 5-bar: two servos on the base, each driving a proximal link;
both proximal links connect via distal links to a shared end-effector
(pen) pivot. Both servos fixed at base = low swinging mass = faster,
more accurate, more consistent strokes than a serial 2-link arm.

CRITICAL BUILD NOTE (read before cutting):
Chain A (servo A -> proximal A -> distal A) and Chain B (servo B ->
proximal B -> distal B) occupy the SAME 2D silhouette and WILL collide
in real 3D space unless separated in depth (Z). This file does not (and
cannot -- it's flat 2D) encode that offset. You create it at assembly
by mounting Servo B on the included riser plate, which stands it off
10mm in front of the base plate. See docs/build-guide/README.md.

Kinematics: symmetric planar 5-bar. Params below match the workspace
analysis (d=60, La=45, Lb=90 -> ~70x70mm usable draw zone, ~80mm out
from the shoulders). Don't change La/Lb/d without re-running the
workspace check in the guide.
"""

from pathlib import Path

import ezdxf
import math
from shapely.geometry import Point, box
from shapely.ops import unary_union

# ----------------------------------------------------------------------
# PARAMETERS
# ----------------------------------------------------------------------
THK           = 5.0
KERF          = 0.15    # reference only -- compensate in laser software

# Servo (SG90/MG90S press-fit, same as before)
SERVO_SLOT_L  = 23.0
SERVO_SLOT_W  = 12.5
SERVO_SLOT_R  = 1.0

SHOULDER_SEP  = 60.0     # d: distance between the two servo shaft centers
LA            = 45.0     # proximal link, shoulder-to-elbow c-c
LB            = 90.0     # distal link, elbow-to-hub c-c

PROX_W        = 18.0     # proximal link width
DIST_W        = 16.0     # distal link width

PIVOT_GLUE_D  = 6.0      # shoulder bore (glued servo horn)
PIVOT_BOLT_D  = 3.2      # M3 clearance -- elbow & hub joints

PEN_D         = 13.0
RELIEF_D      = 1.5
SLIT_W        = 0.8
HUB_D         = 20.0     # hub body diameter around the shared pivot

# Base plate
BASE_W        = 110.0
BASE_H        = 46.0
BASE_R        = 6.0
CHASSIS_SLOT_W = 3.4
CHASSIS_SLOT_L = 8.0
CHASSIS_INSET  = 9.0

# Servo-B riser plate (mounts 10mm proud of the base, on standoffs)
RISER_W       = 34.0
RISER_H       = 22.0
RISER_R       = 3.0
RISER_HOLE_D  = 3.2      # M3 clearance for standoffs
RISER_HOLE_INSET = 4.0

SHEET_W       = 300.0
SHEET_H       = 200.0
MARGIN        = 10.0
GAP           = 8.0

BULGE90 = math.tan(math.radians(90) / 4)


# ----------------------------------------------------------------------
# GEOMETRY HELPERS
# ----------------------------------------------------------------------
def rounded_rect(msp, cx, cy, w, h, r, layer="CUT"):
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - h / 2, cy + h / 2
    if r <= 0:
        msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
                            close=True, dxfattribs={"layer": layer})
        return
    r = min(r, w / 2, h / 2)
    pts = [
        (x0 + r, y0, 0), (x1 - r, y0, BULGE90), (x1, y0 + r, 0),
        (x1, y1 - r, BULGE90), (x1 - r, y1, 0), (x0 + r, y1, BULGE90),
        (x0, y1 - r, 0), (x0, y0 + r, BULGE90),
    ]
    msp.add_lwpolyline(pts, format="xyb", close=True, dxfattribs={"layer": layer})


def capsule(msp, cx, cy, length, height, layer="CUT"):
    rounded_rect(msp, cx, cy, length, height, height / 2, layer)


def circle(msp, cx, cy, d, layer="CUT"):
    msp.add_circle((cx, cy), d / 2, dxfattribs={"layer": layer})


def slot(msp, cx, cy, w, h, layer="CUT"):
    rounded_rect(msp, cx, cy, w, h, w / 2, layer)


def label(msp, x, y, text, height=3.0, layer="ETCH"):
    msp.add_text(text, dxfattribs={"layer": layer, "height": height}).set_placement((x, y))


# ----------------------------------------------------------------------
# PART BUILDERS
# ----------------------------------------------------------------------
def build_base(msp, ox, oy):
    cx, cy = ox + BASE_W / 2, oy + BASE_H / 2
    rounded_rect(msp, cx, cy, BASE_W, BASE_H, BASE_R)

    hx, hy = BASE_W / 2 - CHASSIS_INSET, BASE_H / 2 - CHASSIS_INSET
    for sx in (-1, 1):
        for sy in (-1, 1):
            slot(msp, cx + sx * hx, cy + sy * hy, CHASSIS_SLOT_W, CHASSIS_SLOT_L)

    # Servo A: direct press-fit slot, flush on the base plate
    sxA = cx - SHOULDER_SEP / 2
    rounded_rect(msp, sxA, cy, SERVO_SLOT_L, SERVO_SLOT_W, SERVO_SLOT_R)

    # Servo B position: NOT a slot here -- 4 standoff holes for the riser
    # plate, which carries Servo B 10mm forward. Pattern matches RISER_*.
    sxB = cx + SHOULDER_SEP / 2
    hx2 = RISER_W / 2 - RISER_HOLE_INSET
    hy2 = RISER_H / 2 - RISER_HOLE_INSET
    for ex in (-1, 1):
        for ey in (-1, 1):
            circle(msp, sxB + ex * hx2, cy + ey * hy2, RISER_HOLE_D)

    label(msp, cx - 30, cy - BASE_H / 2 - 6,
          "PART 1: BASE  (Servo A direct / Servo B via riser standoffs)")
    return BASE_W, BASE_H


def build_riser(msp, ox, oy):
    cx, cy = ox + RISER_W / 2, oy + RISER_H / 2
    rounded_rect(msp, cx, cy, RISER_W, RISER_H, RISER_R)
    rounded_rect(msp, cx, cy, SERVO_SLOT_L, SERVO_SLOT_W, SERVO_SLOT_R)
    hx2 = RISER_W / 2 - RISER_HOLE_INSET
    hy2 = RISER_H / 2 - RISER_HOLE_INSET
    for ex in (-1, 1):
        for ey in (-1, 1):
            circle(msp, cx + ex * hx2, cy + ey * hy2, RISER_HOLE_D)
    label(msp, cx - 26, cy - RISER_H / 2 - 5,
          "PART 2: SERVO B RISER (mounts on 4x M3x10 standoffs)")
    return RISER_W, RISER_H


def build_proximal(msp, ox, oy):
    r_end = PROX_W / 2
    total_l = LA + 2 * r_end
    cx, cy = ox + total_l / 2, oy + PROX_W / 2
    capsule(msp, cx, cy, total_l, PROX_W)
    x_shoulder = cx - LA / 2
    x_elbow = cx + LA / 2
    circle(msp, x_shoulder, cy, PIVOT_GLUE_D)   # glued to servo horn
    circle(msp, x_elbow, cy, PIVOT_BOLT_D)      # bolted elbow joint
    label(msp, cx - 22, cy - PROX_W / 2 - 5, "PART 3: PROXIMAL LINK (x2)")
    return total_l, PROX_W


def build_distal(msp, ox, oy):
    r_end = DIST_W / 2
    total_l = LB + 2 * r_end
    cx, cy = ox + total_l / 2, oy + DIST_W / 2
    capsule(msp, cx, cy, total_l, DIST_W)
    x_elbow = cx - LB / 2
    x_hub = cx + LB / 2
    circle(msp, x_elbow, cy, PIVOT_BOLT_D)
    circle(msp, x_hub, cy, PIVOT_BOLT_D)

    # lightening triangles along the long distal link
    tri_base = 11.0
    safe_min = x_elbow + DIST_W / 2 + 4 + tri_base / 2
    safe_max = x_hub - DIST_W / 2 - 4 - tri_base / 2
    n = 4
    if safe_max > safe_min:
        xs = [safe_min + i * (safe_max - safe_min) / (n - 1) for i in range(n)]
        for i, x in enumerate(xs):
            h = DIST_W - 8
            pts_up = i % 2 == 0
            if pts_up:
                pts = [(x - tri_base/2, cy - h/2), (x + tri_base/2, cy - h/2), (x, cy + h/2)]
            else:
                pts = [(x - tri_base/2, cy + h/2), (x + tri_base/2, cy + h/2), (x, cy - h/2)]
            msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "CUT"})

    label(msp, cx - 24, cy - DIST_W / 2 - 5, "PART 4: DISTAL LINK (x2)")
    return total_l, DIST_W


def polygon_to_dxf(msp, poly, layer="CUT", n=96):
    """Draw a shapely Polygon's exterior + interior rings as closed
    LWPOLYLINEs -- the ONLY safe way to laser-cut a boolean union/diff
    (never draw overlapping closed curves directly)."""
    def ring_pts(ring):
        return [(x, y) for x, y in ring.coords]
    ext = poly.exterior
    msp.add_lwpolyline(ring_pts(ext), close=True, dxfattribs={"layer": layer})
    for interior in poly.interiors:
        msp.add_lwpolyline(ring_pts(interior), close=True, dxfattribs={"layer": layer})


def build_hub(msp, ox, oy):
    boss_d = PEN_D + 12.0  # solid wall around the pen bore
    cx, cy = ox + HUB_D / 2 + 2, oy + HUB_D / 2 + 2
    x_pen = cx + HUB_D / 2 + boss_d / 2 + 3

    # --- solid silhouette: union(hub circle, bridge, boss circle) ---
    n = 96
    hub_c = Point(cx, cy).buffer(HUB_D / 2, resolution=n)
    boss_c = Point(x_pen, cy).buffer(boss_d / 2, resolution=n)
    bridge = box(cx, cy - HUB_D * 0.3, x_pen, cy + HUB_D * 0.3)
    solid = unary_union([hub_c, boss_c, bridge])

    # --- subtract pen bore + relief slit + relief hole (these open to
    #     the outside, forming the friction-clamp slit) ---
    pen_bore = Point(x_pen, cy).buffer(PEN_D / 2, resolution=n)
    slit_x0 = x_pen + PEN_D / 2 - 0.5
    slit_x1 = cx + HUB_D / 2 + boss_d / 2 + boss_d / 2  # runs to outer edge
    slit = box(slit_x0, cy - SLIT_W / 2, slit_x1, cy + SLIT_W / 2)
    relief = Point(slit_x0, cy).buffer(RELIEF_D / 2, resolution=n)
    solid = solid.difference(unary_union([pen_bore, slit, relief]))

    if solid.geom_type == "MultiPolygon":
        solid = max(solid.geoms, key=lambda g: g.area)
    polygon_to_dxf(msp, solid)

    # shared pivot bore -- fully enclosed, safe as an independent hole
    circle(msp, cx, cy, PIVOT_BOLT_D)

    label(msp, cx - 15, cy - HUB_D / 2 - 8, "PART 5: END-EFFECTOR HUB + PEN CLAMP")
    minx, miny, maxx, maxy = solid.bounds
    return (maxx - ox), (maxy - oy)


# ----------------------------------------------------------------------
# SHEET LAYOUT
# ----------------------------------------------------------------------
def main():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.layers.add("CUT", color=1)
    doc.layers.add("ETCH", color=5)
    doc.layers.add("SHEET", color=8)
    msp.add_lwpolyline([(0,0),(SHEET_W,0),(SHEET_W,SHEET_H),(0,SHEET_H)],
                        close=True, dxfattribs={"layer": "SHEET"})

    x, y = MARGIN, MARGIN

    # Row 1: base plate
    w, h = build_base(msp, x, y)
    y_row2 = y + h + GAP

    # Row 1 (cont.): riser next to base
    build_riser(msp, x + w + GAP, y)

    # Row 2: two proximal links
    w1, h1 = build_proximal(msp, x, y_row2)
    w1b, h1b = build_proximal(msp, x + w1 + GAP, y_row2)
    y_row3 = y_row2 + max(h1, h1b) + GAP

    # Row 3: two distal links
    w2, h2 = build_distal(msp, x, y_row3)
    w2b, h2b = build_distal(msp, x + w2 + GAP, y_row3)
    y_row4 = y_row3 + max(h2, h2b) + GAP

    # Row 4: hub
    build_hub(msp, x, y_row4)

    title = ("5-Bar Pen Plotter | 5mm Cast Acrylic | "
             f"d={SHOULDER_SEP} La={LA} Lb={LB} | Kerf ref {KERF}mm, compensate in laser software")
    label(msp, MARGIN, SHEET_H - 6, title, height=4.0)

    doc.saveas(Path(__file__).with_name("5bar_parts.dxf"))
    print("DXF written.")


if __name__ == "__main__":
    main()
