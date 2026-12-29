"""Screwless wood-mount case for the LilyGO T-PoE-Pro.

Regenerate:  uv run --no-project --python 3.12 --with cadquery python case.py

Origin: PCB corner, component side up, connectors on +X, z=0 against the wood.
Mounted with +X pointing DOWN, so on the wall "up" is -X and "right" is +Y.
All sizes in mm. "M" = from LilyGO's T-POE-Pro.DXF, "P" = estimated from photos.
"""
from pathlib import Path
import cadquery as cq

# --- text ----------------------------------------------------------------
FONT = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"   # any bold .ttf
TITLE = "SDM630 Sniffer"
SUBTITLE = "3-phase energy meter monitor"
SPECS = ["Modbus RTU / 9600 8N1", "Listen only", "Ethernet + PoE"]
LABELS = {"RS485": 15.0, "LAN / PoE": 60.3}       # above the cable exits, by y
SIZE_TITLE, SIZE_SUB, SIZE_SMALL = 11.5, 5.8, 5.6
ACCENT = True                                     # short bar under the subtitle

# --- nameplate (prints face up; change filament at height PLATE) ------------
PLATE = 1.2            # light, 6 layers of 0.2
LETTER = 0.4           # black, 2 layers of 0.2
PLATE_INSET = 1.0      # from the edge of the flat front
DOWELS = [(12.0, 12.0), (112.0, 74.0)]   # x, y; located by bits of 1.75 mm filament
DOWEL_D, DOWEL_PLATE, DOWEL_LID = 1.95, 0.7, 1.4

# --- board ---------------------------------------------------------------
PCB_X, PCB_Y, PCB_T = 95.1, 86.05, 1.6                               # M, M, assumed
HOLES = [(2.72, 2.46), (92.66, 2.54), (92.58, 83.39), (2.72, 83.41)]  # M
# openings between electronics and terminal bay: y_min, y_max, height over PCB
# centres (M): RS485 14.98, GPIO 33.70, USB-C 45.92, RJ45 60.3, VIN 75.61; widths P
OPENINGS = [(5.2, 49.3, 13.0), (51.7, 81.3, 15.0)]
# cable exits in the bottom face: y centre, width, top z
EXITS = [(15.0, 9.0, 20.0), (60.3, 16.0, 26.0)]

# --- case ----------------------------------------------------------------
WALL, ROOF, FLOOR, TRAY = 2.4, 2.6, 3.0, 2.0
FIT = 0.3                            # play between cover and tray, per side
GAP_L, GAP_R, GAP_Y = 2.2, 1.0, 1.0  # buttons overhang the left edge ~1.3 (P)
STANDOFF, HEADROOM, DIP = 6.0, 18.0, 2.5
BAY = 32.0                           # terminal bay behind the hood
RADIUS, EDGE = 8.0, 2.0              # outer corner radius, front edge chamfer
SHADOW = 0.8                         # gap between cover and wood
GROOVE = 0.6                         # depth of the line on the sides
PILOT_PCB = 2.1                      # M2.5 x 6 self-tapping
WOOD_HOLE, WOOD_HEAD = 4.5, 9.0      # 4 mm countersunk wood screws
WOOD_XY = [(28, 16), (28, 56), (119, 34), (119, 79)]
SNAPS = [(45.0, 16.0), (115.0, 10.0)]   # x centre, length; kept away from the stiff spots
SNAP_Z, SNAP = 6.0, 0.8              # net interference is SNAP - FIT

Z_PCB = FLOOR + STANDOFF
Z_RIM = Z_PCB + PCB_T
Z_IN = Z_RIM + HEADROOM
Z_TOP = Z_IN + ROOF
XW = PCB_X + GAP_R                   # partition, electronics side
# tray outer faces
TX0, TX1 = -GAP_L - TRAY, XW + TRAY + BAY
TY0, TY1 = -GAP_Y - TRAY, PCB_Y + GAP_Y + TRAY
# cover inner and outer faces
IX0, IX1, IY0, IY1 = TX0 - FIT, TX1 + FIT, TY0 - FIT, TY1 + FIT
X0, X1, Y0, Y1 = IX0 - WALL, IX1 + WALL, IY0 - WALL, IY1 + WALL
YC = (Y0 + Y1) / 2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    return box(x0, x1, y0, y1, z0, z1).edges("|Z").fillet(r)


def cyl(x, y, r, z0, z1):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def cone(x, y, r_top, r_bot, z_top):
    h = r_top - r_bot
    return cq.Workplane(cq.Solid.makeCone(r_bot, r_top, h)).translate((x, y, z_top - h))


def ridge(x, y, side, depth, length):
    """45 degree ridge along X on a wall at y, pointing to side (+1/-1)."""
    pts = [(y - side * 0.3, SNAP_Z - depth - 0.3), (y + side * depth, SNAP_Z), (y - side * 0.3, SNAP_Z + depth + 0.3)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(length).translate((x - length / 2, 0, 0))


def make_base():
    b = rbox(TX0, TX1, TY0, TY1, 0, Z_RIM, RADIUS - WALL - FIT)
    b = b.faces("<Z").edges().chamfer(0.4)
    b = b.cut(rbox(TX0 + TRAY, TX1 - TRAY, TY0 + TRAY, TY1 - TRAY, FLOOR, Z_RIM + 1, RADIUS - WALL - FIT - TRAY))
    b = b.cut(box(TX1 - TRAY - 4, TX1 + 1, TY0 + 8, TY1 - 8, FLOOR, Z_RIM + 1))   # open end for cables
    wall = box(XW, XW + TRAY, TY0 + 1, TY1 - 1, FLOOR - 1, Z_RIM)
    for y0, y1, _ in OPENINGS:
        wall = wall.cut(box(XW - 1, XW + TRAY + 1, y0, y1, Z_RIM - DIP, Z_RIM + 1))
    b = b.union(wall)
    for x, y in HOLES:
        b = b.union(cyl(x, y, 3.2, FLOOR - 0.5, Z_PCB))
    for x, y in HOLES:
        b = b.cut(cyl(x, y, PILOT_PCB / 2, 1.2, Z_PCB + 1))
    for x, y in WOOD_XY:
        b = b.cut(cyl(x, y, WOOD_HOLE / 2, -1, FLOOR + 1)).cut(cone(x, y, WOOD_HEAD / 2, WOOD_HOLE / 2, FLOOR + 0.01))
    # zip-tie anchor for the RS485 cable, tie threads through along Y
    b = b.union(box(112, 121, 9, 21, FLOOR - 0.5, 9.0)).cut(box(114, 119, 8, 22, 4.2, 6.6))
    for x, n in SNAPS:
        for y, s in ((TY0, -1), (TY1, 1)):
            b = b.union(ridge(x, y, s, SNAP, n))
    return b


def text_2d(s, size, x, y, align="left"):
    t = cq.Workplane("XY").text(s, size, LETTER + 0.2, fontPath=FONT, halign=align, valign="center", combine=True)
    return t.rotate((0, 0, 0), (0, 0, 1), 90).translate((x, y, Z_TOP + PLATE - 0.2))


def make_text():
    m = IY0 + 8                                    # left margin as seen on the wall
    z = Z_TOP + PLATE
    parts = [text_2d(TITLE, SIZE_TITLE, 16, m), text_2d(SUBTITLE, SIZE_SUB, 28, m)]
    if ACCENT:
        parts.append(box(35.2, 36.8, m, m + 18, z - 0.2, z + LETTER))
    parts += [text_2d(s, SIZE_SMALL, 71 + 8.2 * i, m) for i, s in enumerate(SPECS)]
    parts += [text_2d(s, SIZE_SMALL, X1 - 11, y, "center") for s, y in LABELS.items()]
    t = parts[0]
    for p in parts[1:]:
        t = t.add(p)
    return cq.Workplane(cq.Compound.makeCompound([s for s in t.solids().vals()]))


def make_plate(text):
    i = EDGE + PLATE_INSET
    p = rbox(X0 + i, X1 - i, Y0 + i, Y1 - i, Z_TOP, Z_TOP + PLATE, RADIUS - i)
    p = p.faces(">Z").edges().chamfer(0.4)
    xg = XW + TRAY / 2                              # line above the terminal section
    p = p.cut(box(xg - 0.5, xg + 0.5, Y0, Y1, Z_TOP + PLATE - 0.4, Z_TOP + PLATE + 1))
    for x, y in DOWELS:
        p = p.cut(cyl(x, y, DOWEL_D / 2, Z_TOP - 1, Z_TOP + DOWEL_PLATE))
    for s in text.solids().vals():
        p = p.union(cq.Workplane(s))
    return p


def make_lid():
    l = rbox(X0, X1, Y0, Y1, SHADOW, Z_TOP, RADIUS).faces(">Z").edges().chamfer(EDGE)
    l = l.cut(rbox(IX0, IX1, IY0, IY1, 0, Z_IN, RADIUS - WALL))
    part = box(XW, XW + TRAY, IY0 - 0.5, IY1 + 0.5, Z_RIM, Z_IN + 0.5)
    for y0, y1, h in OPENINGS:
        part = part.cut(box(XW - 1, XW + TRAY + 1, y0, y1, Z_RIM - 1, Z_RIM + h))
    l = l.union(part)
    for x in (8, 74, 126):                          # ribs that seat on the tray rim
        for ya, yb in ((IY0 - 0.5, TY0 + TRAY), (TY1 - TRAY, IY1 + 0.5)):
            l = l.union(box(x - 2, x + 2, ya, yb, Z_RIM, Z_IN + 0.5))
    for y, w, z in EXITS:
        e = box(IX1 - 1, X1 + 1, y - w / 2, y + w / 2, -5, z).edges("|X and >Z").fillet(w * 0.35)
        l = l.cut(e)
    for i in range(8):                              # side vents, near the top on the wall
        x = 12.5 + i * 3.6
        l = l.cut(box(x, x + 1.6, Y0 - 1, Y1 + 1, Z_RIM + 3, Z_RIM + 14))
    for x, n in SNAPS:
        for y, s in ((TY0, -1), (TY1, 1)):
            l = l.cut(ridge(x, y, s, SNAP + 0.15, n + 1.0))
    xg = XW + TRAY / 2                              # groove that marks the terminal cover
    core = rbox(X0 + GROOVE, X1 - GROOVE, Y0 + GROOVE, Y1 - GROOVE, -1, Z_TOP - GROOVE, RADIUS - GROOVE)
    core = core.faces(">Z").edges().chamfer(EDGE - 0.35)
    l = l.cut(box(xg - 0.5, xg + 0.5, Y0 - 1, Y1 + 1, -1, Z_TOP + 1).cut(core))
    for x, y in DOWELS:
        l = l.cut(cyl(x, y, DOWEL_D / 2, Z_TOP - DOWEL_LID, Z_TOP + 1))
    return l


def make_board():
    """Simplified board plus cables, only for the collision check."""
    b = box(0, PCB_X, 0, PCB_Y, Z_PCB, Z_RIM)
    for x, y in HOLES:
        b = b.cut(cyl(x, y, 1.5, 0, 50))
    top = lambda x0, x1, y0, y1, h: box(x0, x1, y0, y1, Z_RIM, Z_RIM + h)
    for p in [
        top(79.5, 104.0, 14.98 - 8.5, 14.98 + 8.5, 11.5), top(79.5, 104.0, 33.70 - 8.5, 33.70 + 8.5, 11.5),
        top(79.5, 104.0, 75.61 - 4.6, 75.61 + 4.6, 11.5), top(75.0, 96.5, 60.3 - 8.1, 60.3 + 8.1, 13.6),
        top(80.5, 96.2, 45.92 - 1.8, 45.92 + 1.8, 10.0), top(6, 67, 65, 81, 14.5),
        cyl(14.6, 59.3, 5.2, Z_RIM, Z_RIM + 14.5), top(0, 32, 31, 50, 3.5), top(-1.5, 4, 8, 24, 3.0),
        box(6.5, 89, 6, 80, Z_PCB - 3, Z_PCB),
        top(96, 145, 60.3 - 6.5, 60.3 + 6.5, 13.5),                      # Ethernet plug, boot, cable
        box(104, 121, 12, 18, 12, 19), box(121, 145, 12, 18, 10, 17),    # RS485 cable
    ]:
        b = b.union(p)
    return b


def volume(a, b):
    h = a.intersect(b)
    return sum(s.Volume() for s in h.solids().vals())


if __name__ == "__main__":
    out = Path(__file__).resolve().parent
    text = make_text()
    base, lid, plate, board = make_base(), make_lid(), make_plate(text), make_board()
    for name, part in (("base", base), ("lid", lid), ("plate", plate)):
        assert part.val().isValid() and part.solids().size() == 1, (name, part.val().isValid(), part.solids().size())
        bb, v = part.val().BoundingBox(), volume(part, board)
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}, overlap with board {v:.3f} mm3")
        assert v < 0.01
    print("base/lid overlap", round(volume(base, lid), 4))
    assert volume(base, lid) < 0.01
    tb = text.val().BoundingBox()
    print(f"text on wall: right {tb.ymin:.1f}..{tb.ymax:.1f} (case {Y0:.1f}..{Y1:.1f}), down {tb.xmin:.1f}..{tb.xmax:.1f}")
    assert tb.ymin > Y0 + EDGE + 1 and tb.ymax < Y1 - EDGE - 1
    print("lid/plate overlap", round(volume(lid, plate), 4))
    assert volume(lid, plate) < 0.01
    assert tb.xmin > X0 + EDGE + PLATE_INSET and tb.xmax < X1 - EDGE - PLATE_INSET
    flip = lambda p: p.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP))
    for name, part, pr in (("base", base, base), ("lid", lid, flip(lid)), ("plate", plate, plate.translate((0, 0, -Z_TOP)))):
        cq.exporters.export(part, str(out / f"{name}.step"))
        cq.exporters.export(pr, str(out / f"{name}.stl"), tolerance=0.03)
    print("ok")
