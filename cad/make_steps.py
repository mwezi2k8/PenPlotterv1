"""STEP export for the MRT x XLR8 5-bar pen plotter parts.
All dimensions copied from gen_5bar.py. Each part is a 5 mm solid,
bottom face on Z=0, with its main pivot / centre at the XY origin."""
import sys
import cadquery as cq

THK = 5.0
SERVO_SLOT_L, SERVO_SLOT_W, SERVO_SLOT_R = 23.0, 12.5, 1.0
SHOULDER_SEP, LA, LB = 60.0, 45.0, 90.0
PROX_W, DIST_W = 18.0, 16.0
PIVOT_GLUE_D, PIVOT_BOLT_D = 6.0, 3.2
PEN_D, RELIEF_D, SLIT_W, HUB_D = 13.0, 1.5, 0.8, 20.0
BASE_W, BASE_H, BASE_R = 110.0, 46.0, 6.0
CHASSIS_SLOT_W, CHASSIS_SLOT_L, CHASSIS_INSET = 3.4, 8.0, 9.0
RISER_W, RISER_H, RISER_R = 34.0, 22.0, 3.0
RISER_HOLE_D, RISER_HOLE_INSET = 3.2, 4.0

OUT = sys.argv[1]
WP = lambda: cq.Workplane("XY")
EXT = THK + 2  # cutter height


def rrect(w, h, r, x=0, y=0):
    s = WP().center(x, y).rect(w, h).extrude(THK)
    return s.edges("|Z").fillet(r) if r > 0 else s


def rrect_cut(w, h, r, x=0, y=0):
    s = WP().workplane(offset=-1).center(x, y).rect(w, h).extrude(EXT)
    return s.edges("|Z").fillet(r) if r > 0 else s


def holes(pts, d):
    return WP().workplane(offset=-1).pushPoints(pts).circle(d / 2).extrude(EXT)


def base():
    p = rrect(BASE_W, BASE_H, BASE_R)
    hx, hy = BASE_W / 2 - CHASSIS_INSET, BASE_H / 2 - CHASSIS_INSET
    slots = (WP().workplane(offset=-1)
             .pushPoints([(sx * hx, sy * hy) for sx in (-1, 1) for sy in (-1, 1)])
             .slot2D(CHASSIS_SLOT_L, CHASSIS_SLOT_W, angle=90).extrude(EXT))
    p = p.cut(slots)
    p = p.cut(rrect_cut(SERVO_SLOT_L, SERVO_SLOT_W, SERVO_SLOT_R, x=-SHOULDER_SEP / 2))
    hx2, hy2 = RISER_W / 2 - RISER_HOLE_INSET, RISER_H / 2 - RISER_HOLE_INSET
    xb = SHOULDER_SEP / 2
    p = p.cut(holes([(xb + ex * hx2, ey * hy2) for ex in (-1, 1) for ey in (-1, 1)], RISER_HOLE_D))
    return p


def riser():
    p = rrect(RISER_W, RISER_H, RISER_R)
    p = p.cut(rrect_cut(SERVO_SLOT_L, SERVO_SLOT_W, SERVO_SLOT_R))
    hx2, hy2 = RISER_W / 2 - RISER_HOLE_INSET, RISER_H / 2 - RISER_HOLE_INSET
    p = p.cut(holes([(ex * hx2, ey * hy2) for ex in (-1, 1) for ey in (-1, 1)], RISER_HOLE_D))
    return p


def proximal():
    # shoulder (6 mm glue bore) at origin, elbow (M3) at +X = LA
    p = WP().center(LA / 2, 0).slot2D(LA + PROX_W, PROX_W).extrude(THK)
    p = p.cut(holes([(0, 0)], PIVOT_GLUE_D)).cut(holes([(LA, 0)], PIVOT_BOLT_D))
    return p


def distal():
    # elbow at origin, hub pivot at +X = LB
    p = WP().center(LB / 2, 0).slot2D(LB + DIST_W, DIST_W).extrude(THK)
    p = p.cut(holes([(0, 0), (LB, 0)], PIVOT_BOLT_D))
    tri_base, h, n = 11.0, DIST_W - 8, 4
    smin = DIST_W / 2 + 4 + tri_base / 2
    smax = LB - DIST_W / 2 - 4 - tri_base / 2
    for i in range(n):
        x = smin + i * (smax - smin) / (n - 1)
        if i % 2 == 0:
            pts = [(x - tri_base / 2, -h / 2), (x + tri_base / 2, -h / 2), (x, h / 2)]
        else:
            pts = [(x - tri_base / 2, h / 2), (x + tri_base / 2, h / 2), (x, -h / 2)]
        p = p.cut(WP().workplane(offset=-1).polyline(pts).close().extrude(EXT))
    return p


def hub():
    # shared M3 pivot at origin, pen clamp at +X
    boss_d = PEN_D + 12.0
    x_pen = HUB_D / 2 + boss_d / 2 + 3
    p = (WP().circle(HUB_D / 2).extrude(THK)
         .union(WP().center(x_pen, 0).circle(boss_d / 2).extrude(THK))
         .union(WP().center(x_pen / 2, 0).rect(x_pen, HUB_D * 0.6).extrude(THK)))
    p = p.cut(holes([(x_pen, 0)], PEN_D))
    slit_x0 = x_pen + PEN_D / 2 - 0.5
    slit_x1 = x_pen + boss_d / 2 + 2
    p = p.cut(WP().workplane(offset=-1).center((slit_x0 + slit_x1) / 2, 0)
              .rect(slit_x1 - slit_x0, SLIT_W).extrude(EXT))
    p = p.cut(holes([(slit_x0, 0)], RELIEF_D))
    p = p.cut(holes([(0, 0)], PIVOT_BOLT_D))
    return p


parts = {
    "Part1_Base": base(),
    "Part2_ServoB_Riser": riser(),
    "Part3_Proximal_Link_x2": proximal(),
    "Part4_Distal_Link_x2": distal(),
    "Part5_EndEffector_Hub": hub(),
}
for name, wp in parts.items():
    s = wp.val()
    bb = s.BoundingBox()
    print(f"{name:26s} valid={s.isValid()} solids={len(wp.solids().vals())} "
          f"bbox={bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} vol={s.Volume():.0f} mm3")
    cq.exporters.export(wp, f"{OUT}/{name}.step")
