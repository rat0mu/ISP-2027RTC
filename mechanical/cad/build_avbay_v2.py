"""Generate the avionics bay concept model avbay v2 (HAMSTER-like layout) in SOLIDWORKS.

v2 is a new layout, not a revision of v1.9. It starts from the team's own HAMSTER-like
reference assembly (2026-12-30, STL export "hamster_reference_assembly") with the changes
agreed in the design discussion:

- The spine below the equipment bay is a round pillar (dia 46) instead of a square post, and
  the pillar meets the battery channel's back plate through R6 fillets (no notch), so the
  board slot follows it with a tangent arc instead of a sharp tooth.
- The pillar flares into the equipment bay through a filleted loft (vertical at the pillar,
  flat where it meets the bay floor) instead of a square step.
- The two side rails (the battery channel) stop above the second cell tier; above station
  ~100 their outer edge follows the nose cone inner surface with 3 mm clearance.
- The boards (dia 124) only clear the pillar and the channel (3 mm).

Second pass (2026-12-30, "make it less rough"), taking over the reviewed v1.9 details:

- Bulkhead: 6061 plate dia 133.5 x 10 with six M4 radial screws into the nose cone, an O-ring
  groove, blind tapped holes for rods and spine foot, weight pockets from below, a 1 mm G10
  shield under it and a potted harness hole; M10 eyebolt (DIN 580 placeholder) with washer
  and a thin lock nut on top.
- Board stack: a printed frame on the top board, hugging the spine, clamped by the rod nuts.
- Batteries (third pass): each 2S 18650 pack (two cells side by side, shrink-wrapped, as one
  unit) sits in its own closed printed battery box with a 1 mm EVA foam liner all round and a
  lid held by four M2 screws. Each box is a drawer: it slides out along +Y between the rails
  once its four M3 screws through the rails are out (the DTEG rule: hook-and-loop or ties alone
  are not enough). The two packs are kept apart: separate closed boxes (two end walls between
  them), separate lead exits (backup at -X low into the -X half of the pillar bore, main at
  +X into the bay and down the +X half), a wall splitting the pillar bore, separate windows to
  the board stack and separate harness holes in the bulkhead.
- Equipment bay: a 3 mm floor with a harness hole, the stock GPS tracker in a printed cradle
  (two U bands, open to +X), a screwed side cover on +X, and the C1 antenna set moved to the
  v2 bay: main GNSS QHA (4) and tracker whip (2) on the roof, 433 MHz whip (1) on a -X bracket,
  923 MHz whip (3) on a -Y bracket, backup GNSS board (5)
  on +Y above the rails, with coax holes through the walls.

Fourth pass (2026-12-30, NOSE_v3.2): the avbay is fitted to the structures team's NOSE_v3.2
(nose_v3_2/), which has its own glass-fibre shoulder and, inside the printed mold at the cone's
open end, a ring (dia 127, 2 mm), an O-ring groove (dia 133, 4 mm) and a ledge (dia 120.3, 4 mm).
- Bulkhead: stepped like the team's NOSE_v3.1_base: a dia 132.8 x 10 flange (radial screws)
  and a dia 126.9 x 6 ring on top whose outer face is the O-ring's sealing face; the flange's top
  face stops on the dia 127 ring and the ring's top face on the ledge. The O-ring sits in the
  mold's groove, not on the bulkhead.
- Everything above the bulkhead goes in through the dia 120.3 ledge: boards dia 116, rails cut
  back, PASS clearance checked against the narrowest point the part passes on the way in.
- The board stack is raised: bottom board 22 mm above the flange (room for harness and
  connectors), carried on four M4 rods with dia 8 aluminium standoffs and spacers, clamped by
  the rod nuts. No printed frames on the boards (they took component area); the pillar is
  dia 42 and the slots keep 2 mm, to win back board area; the 433 MHz whip is moved up, away
  from the stack. The recovery helical (6) is left out, and the main GNSS QHA (4) and the
  tracker whip (2) on the roof are moved apart (10 mm edge to edge).

Not modelled (to be decided): wiring, the battery leads and nickel strips, the arming switch,
board-to-board connectors, antenna models. Nothing here is a strength, thermal, RF or
manufacturing check.

Coordinates: z = 0 at the bulkhead bottom face (= the NOSE_v3.2 cone's open end), +Z toward the tip, +Y = battery side,
+X = side cover. Drives a running SOLIDWORKS session through its COM API (helpers from
build_avbay.py) and writes SLDPRT / SLDASM files, a STEP and preview images next to this script.

Requirements: Windows, SOLIDWORKS 2018 or later, Python 3.10+, pywin32.
Usage:        python mechanical/cad/build_avbay_v2.py [--out DIR]
"""

from __future__ import annotations

import argparse
import math
import os
import sys

import pythoncom
from win32com.client import VARIANT
import win32com.client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_avbay as v1  # noqa: E402  (helpers and the measured NOSE_v3 profile)

from build_avbay import (  # noqa: E402
    MM, box_mm, circle, circular_pattern, cut, extrude, fillet,
    find_template, interp, noarg, place, place_radial, ref_planes, save, sector, side_boss,
    side_cut, snapshot, start_sketch, vertical_at)

VERSION = "v2"
PREFIX = f"avbay_{VERSION}_"

PARAMS = {
    "nose_clear": 3.0,  # to the nose cone inner surface where the part ends up
    "pass_clear": 1.5,  # to the narrowest point the part passes on the way in (the dia 120.3 ledge)
    # bulkhead: flange (bulkhead_thk) + ring (boss), as NOSE_v3.1_base; the O-ring sits in the
    # mold's groove and seals on the ring's outer face
    "bulkhead_dia": 132.8, "bulkhead_thk": 10.0,
    "boss": {"dia": 126.9, "in_dia": 119.0, "h": 6.0},
    "blind": 6.0, "rod_tap": 4.0, "foot_tap": 3.0,  # tapped holes drawn at the nominal size
    "oring": {"r": (63.45, 66.45), "z": (12.25, 15.75)},  # placeholder: cross-section about 3.5
    "screws": {"count": 6, "z": 5.0, "dia": 4.0, "depth": 9.0, "head": (7.0, 2.5),
               "wall_r": 73.45},  # outer surface of the glass layer at the screw station
    "pockets": {"r": (18.0, 48.0), "depth": 4.0, "at": ((0, 14), (180, 14), (270, 40))},
    "shield": {"dia": 128.0, "thk": 1.0},
    "eye_pos": (0.0, 0.0),
    "eyebolt": {"rod": 10.0, "ring_r": 17.5, "hole": 10.0, "nut": (17.0, 5.0), "nut_hole": 10.5,
                "washer": (24.0, 2.0, 10.5), "stick_out": 2.0},
    "wire_holes": ((-9.0, 13.0), (9.0, 13.0)), "wire_hole": 8.0,  # one per system, potted
    # board stack
    "pcb_dia": 116.0, "pcb_thk": 1.6, "pcb_count": 4,
    "stack_z0": 32.0,  # bottom board, 22 mm above the flange
    "rods": [(-40.0, -34.0), (40.0, -34.0), (-41.0, 32.0), (41.0, 32.0)],  # M4
    "rod_dia": 4.0, "rod_hole": 4.5,
    "spacer_od": 8.0, "spacer_len": 11.81,  # aluminium round standoffs
    "nut_thk": 3.2, "nut_af": 7.0,
    "slot_clear": 2.0, "slot_corner_r": 2.0, "tip_r": 2.0,
    # spine
    "pillar_c": (0.0, 5.0), "pillar_r": 21.0, "wall": 4.0,
    "web_r": 6.0,  # fillet between pillar and back plate
    "foot": {"x": 30.0, "y": (-22.0, 28.0), "thk": 4.0, "r": 6.0,
             "holes": [(-22.0, -14.0), (22.0, -14.0), (-22.0, 22.0), (22.0, 22.0)], "hole": 3.4},
    "divider": {"thk": 2.0, "z0": 18.0},  # above the eyebolt end (z 17)  # wall splitting the pillar bore (backup -X / main +X)
    "bore_windows": {"-X": (22.5, 32.0), "+X": (22.5, 32.0), "y": (-4.0, 14.0)},  # into the gap under the stack
    "flare_len": 22.0, "flare_gap": 0.7,  # flare starts this far above the frame
    "flare_sections": 7,
    "bay": {"x": (-35.0, 35.0), "y": (-31.0, 27.0), "r": 3.0, "top": 234.0, "floor": 3.0,
            "floor_hole": (18.0, 19.5, 6.5)},  # main leads, beside the tracker, over the +X side
    "window": {"y": 22.0, "z0": 10.0, "z1": 14.0},  # half width about the bay centre line
    "cover": {"thk": 3.0, "y": 27.0, "rim": 4.0, "screw_y": 24.5, "rows": 3, "hole": 2.9, "tap": 2.2},
    # battery channel and the two battery boxes (one 2S pack each)
    "rail": {"x_in": 24.0, "x_out": 27.0, "y": (24.0, 56.0)},
    "back_plate": {"y": (24.0, 28.0), "into_bay": 10.0},
    "pack": (37.5, 19.2, 68.0),  # 2S 18650 side by side, shrink-wrapped (estimate)
    "foam": 1.0,  # EVA liner on every face
    "box": {"x": 23.5, "y0": 28.3, "back": 1.5, "end": 4.0, "lid": 1.8, "gap": 0.5,
            "lid_half": 20.0, "lid_screw": (12.0, 2.4, 1.6, 8.0),  # x, hole, tap, depth (M2)
            "rail_screw": (40.0, 15.0, 3.4, 2.5),  # y, z from each end, rail hole, box tap (M3)
            "lead_hole": 8.0, "lead": ((-12.0, 12.0), (12.0, 12.0))},  # (x, z in box) per tier
    "tiers": 2, "rail_top_room": 1.0,
    # tracker (stock GPS tracker, size from the organiser's slides) and its cradle
    "tracker": {"size": (57.0, 36.0, 106.0), "x0": -28.0},
    "cradle": {"bands": (20.0, 80.0), "band_h": 10.0, "lip": 3.0},
    # antennas (C1 set, docs/rf_antenna_layout.md, sizes are placeholders)
    "qha": {"pos": (0.0, -9.0), "dia": 29.0, "len": 58.0, "feed_hole": 5.0},
    "tracker_whip": {"pos": (0.0, 19.5), "dia": 6.0, "len": 80.0, "sma": (8.0, 10.0), "hole": 6.5},
    "whip_433": {"dia": 10.0, "len": 115.0, "top": 222.0, "out": 16.0, "half": 6.0, "thk": 8.0},
    "whip_923": {"dia": 6.0, "len": 80.0, "top": 188.0, "out": 12.0, "half": 5.0, "thk": 8.0},
    "gnss_side": {"size": (30.0, 8.0, 45.0), "z": 176.0},
    "coax_hole": 5.0,
}

COLORS = dict(v1.COLORS)


# ------------------------------------------------------------------ layout values
# NOSE_v3.2 inner surface (z above the cone's open end, radius), measured on 2026-12-30 from the
# STL export of nose_v3_2/NOSE_v3.2.SLDASM (section minimum, so up to about 0.3 under the true
# surface): mold bore through the shoulder, dia 127 ring, O-ring groove, dia 120.3 ledge, chamfer,
# then the cone.
_S = 0.001
NOSE_V32_INNER = ([(-100.0, 66.49), (10.0, 66.49), (10.0 + _S, 63.49), (12.0, 63.49), (12.0 + _S, 66.49),
                   (16.0, 66.49), (16.0 + _S, 60.1), (20.0, 60.49), (20.72, 63.0), (22.02, 65.26),
                   (23.81, 67.16), (26.0, 68.58), (28.46, 69.45), (31.05, 69.71)]
                  + [(32, 69.63), (36, 69.42), (40, 69.39), (44, 69.38), (48, 69.17), (52, 68.98),
                     (56, 68.81), (60, 68.65), (70, 68.31), (80, 68.06), (90, 67.41), (100, 66.75),
                     (110, 66.17), (120, 65.67), (130, 64.85), (140, 63.94), (150, 63.1), (160, 62.34),
                     (170, 61.34), (180, 60.18), (190, 59.09), (200, 58.07), (210, 56.9), (220, 55.49),
                     (230, 54.15), (240, 52.87), (250, 51.51), (260, 49.86), (270, 48.26), (280, 46.73),
                     (290, 45.18), (300, 43.29), (310, 41.45), (320, 39.65), (330, 37.9), (340, 35.78),
                     (350, 33.69), (360, 31.63), (370, 29.62), (380, 27.34), (390, 25.0), (400, 22.68),
                     (410, 20.4), (420, 17.94), (430, 15.37), (440, 12.8), (448, 10.76), (455, 8.99)])


def nose_r(z):
    """Nose cone inner radius where a part at height z ends up."""
    return interp(NOSE_V32_INNER, z)


def pass_r(z):
    """Narrowest inner radius a part at height z passes while the avbay goes in from the shoulder."""
    return min([r for zz, r in NOSE_V32_INNER if zz <= z] + [nose_r(z)])


def room_r(p, z):
    """Largest radius allowed at height z above the bulkhead (final and passing clearance)."""
    return min(nose_r(z) - p["nose_clear"], pass_r(z) - p["pass_clear"])


def stack(p):
    base = p["bulkhead_thk"]
    pitch = p["pcb_thk"] + p["spacer_len"]
    pcb_z = [p["stack_z0"] + i * pitch for i in range(p["pcb_count"])]
    low = p["stack_z0"]  # no printed frames: standoffs go straight to the bottom board
    top = pcb_z[-1] + p["pcb_thk"]
    frame_top = top
    z0 = frame_top + p["flare_gap"]
    return {"base": base, "low_frame": low, "standoff": low - base, "pcb_z": pcb_z, "top": top,
            "frame_top": frame_top, "nut_top": frame_top + p["nut_thk"], "flare": (z0, z0 + p["flare_len"])}


def box_dims(p):
    """Battery box: inner pocket (pack + foam), outer size, height."""
    bx, (px, py, pz), fo = p["box"], p["pack"], p["foam"]
    ix, iy, iz = px / 2 + fo, py + 2 * fo, pz + 2 * fo
    y_in0 = bx["y0"] + bx["back"]
    return {"ix": ix, "y_in": (y_in0, y_in0 + iy), "h": iz + 2 * bx["end"],
            "y_lid": (y_in0 + iy, y_in0 + iy + bx["lid"])}


def bay_cy(p):
    return (p["bay"]["y"][0] + p["bay"]["y"][1]) / 2


def tiers(p):
    z = p["bulkhead_thk"] + p["box"]["gap"]
    out = []
    for _ in range(p["tiers"]):
        out.append(z)
        z += box_dims(p)["h"] + p["box"]["gap"]
    return out


def rail_top(p):
    return tiers(p)[-1] + box_dims(p)["h"] + p["rail_top_room"]


def rail_profile(p, step=2.0):
    """(y, z) outline of one rail: full depth low down, outer edge following the cone above."""
    r = p["rail"]
    z0, z1 = p["bulkhead_thk"], rail_top(p)

    def y_max(z):
        lim = room_r(p, z)
        if z < p["bulkhead_thk"] + p["boss"]["h"] + 0.5:  # inside the bulkhead ring
            lim = min(lim, p["boss"]["in_dia"] / 2 - 0.8)
        return min(r["y"][1], math.sqrt(max(0.0, lim * lim - r["x_out"] ** 2)))

    zs = [z0]
    while zs[-1] < z1:
        zs.append(min(z1, zs[-1] + step))
    edge = [(y_max(z), z) for z in zs]
    while len(edge) > 2 and edge[1][0] >= r["y"][1] - 1e-6:
        edge.pop(0)
    return [(r["y"][0], z0)] + ([(r["y"][1], z0)] if edge[0][1] > z0 else []) + edge + [(r["y"][0], z1)]


def web(p, clear):
    """Fillet between the pillar circle (grown by clear) and the plate face line (lowered by
    clear): returns fillet centre (x>0 side), fillet radius, tangent point on the circle, line y."""
    cx, cy = p["pillar_c"]
    rc = p["pillar_r"] + clear
    rf = p["web_r"] - clear
    yl = p["back_plate"]["y"][0] - clear
    # the fillet circle touches the plate face from below and the pillar from outside; offsetting
    # the outline by clear keeps the same centre and shrinks the radius
    fy = p["back_plate"]["y"][0] - p["web_r"]
    fx = math.sqrt((p["pillar_r"] + p["web_r"]) ** 2 - (fy - cy) ** 2)
    d = math.hypot(fx - cx, fy - cy)
    tx, ty = cx + rc * (fx - cx) / d, cy + rc * (fy - cy) / d
    return (fx, fy), rf, (tx, ty), yl


# ---------------------------------------------------------------- sketch tools
def ref_plane(model, dz):
    model.ClearSelection2(True)
    ref_planes(model)[0].Select2(False, 0)
    pl = model.FeatureManager.InsertRefPlane(8, dz * MM, 0, 0, 0, 0)
    if pl is None:
        raise RuntimeError(f"plane at z {dz} failed")
    return pl


def sketch_on(model, plane):
    model.ClearSelection2(True)
    plane.Select2(False, 0)
    sm = model.SketchManager
    sm.InsertSketch(True)
    sm.AddToDB = True
    return sm


def close_sketch(model):
    sm = model.SketchManager
    sm.AddToDB = False
    sm.InsertSketch(True)
    return model.FeatureByPositionReverse(0)


def P(x, y):
    return (x * MM, y * MM, 0.0)


def rrect(sm, x0, y0, x1, y1, r):
    cs = [((x1 - r, y0 + r), (x1 - r, y0), (x1, y0 + r)),
          ((x1 - r, y1 - r), (x1, y1 - r), (x1 - r, y1)),
          ((x0 + r, y1 - r), (x0 + r, y1), (x0, y1 - r)),
          ((x0 + r, y0 + r), (x0, y0 + r), (x0 + r, y0))]
    for i, (c, a, b) in enumerate(cs):
        sm.CreateArc(*P(*c), *P(*a), *P(*b), 1)
        sm.CreateLine(*P(*b), *P(*cs[(i + 1) % 4][1]))


def rrect_point(th, x0, y0, x1, y1, r):
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    dx, dy = math.cos(th), math.sin(th)
    t = min(hx / abs(dx) if abs(dx) > 1e-12 else 1e9, hy / abs(dy) if abs(dy) > 1e-12 else 1e9)
    x, y = dx * t, dy * t
    ix, iy = hx - r, hy - r
    if abs(x) > ix and abs(y) > iy:
        ccx, ccy = math.copysign(ix, x), math.copysign(iy, y)
        b = dx * ccx + dy * ccy
        t = b + math.sqrt(max(0.0, b * b - (ccx * ccx + ccy * ccy - r * r)))
        x, y = dx * t, dy * t
    return cx + x, cy + y


def spline(sm, pts):
    arr = []
    for x, y in pts + [pts[0]]:
        arr += [x * MM, y * MM, 0.0]
    if sm.CreateSpline2(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, arr), False) is None:
        raise RuntimeError("spline failed")


def checked(model, label, fn, *args):
    """Run a feature call and make sure the volume changed (COM calls can fail silently)."""
    v0 = v1.volume_cm3(model)
    fn(*args)
    v = v1.volume_cm3(model)
    if abs(v - v0) < 1e-4:
        raise RuntimeError(f"{label}: no change in volume")
    return v - v0


def hide_planes(model):
    feat, n = noarg(model, "FirstFeature"), 0
    while feat is not None:
        if noarg(feat, "GetTypeName2") == "RefPlane":
            n += 1
            if n > 3:
                model.ClearSelection2(True)
                feat.Select2(False, 0)
                noarg(model, "BlankRefGeom")
        feat = noarg(feat, "GetNextFeature")
    model.ClearSelection2(True)


def new_part(sw, tpl):
    return sw.NewDocument(tpl, 0, 0, 0)


def finish(model, path, color):
    v1.set_color(model, color)
    save(model, path)
    return model


# ----------------------------------------------------------------------- parts
def build_cyl(sw, tpl, path, od, length, color, hole=None):
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    circle(sm, 0, 0, od)
    if hole:
        circle(sm, 0, 0, hole)
    extrude(model, length)
    return finish(model, path, color)


def build_box(sw, tpl, path, sx, sy, sz, color, x0=None, y0=None):
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    x0 = -sx / 2 if x0 is None else x0
    y0 = -sy / 2 if y0 is None else y0
    v1.rect(sm, x0, y0, x0 + sx, y0 + sy)
    extrude(model, sz)
    return finish(model, path, color)


def screw_len(p):
    sc = p["screws"]
    return round(sc["wall_r"] - (p["bulkhead_dia"] / 2 - sc["depth"]), 2)


def build_bulkhead(sw, tpl, path, p):
    t, r = p["bulkhead_thk"], p["bulkhead_dia"] / 2
    ex, ey = p["eye_pos"]
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    circle(sm, 0, 0, p["bulkhead_dia"])
    circle(sm, ex, ey, p["eyebolt"]["hole"])
    for wx, wy in p["wire_holes"]:
        circle(sm, wx, wy, p["wire_hole"])
    extrude(model, t)
    bo = p["boss"]
    sm = start_sketch(model)  # ring on the flange: O-ring sealing face outside, stops on the ledge
    circle(sm, 0, 0, bo["dia"])
    circle(sm, 0, 0, bo["in_dia"])
    extrude(model, bo["h"], t)
    sm = start_sketch(model)  # blind tapped holes from the flange top face
    for x, y in p["rods"]:
        circle(sm, x, y, p["rod_tap"])
    for x, y in p["foot"]["holes"]:
        circle(sm, x, y, p["foot_tap"])
    cut(model, p["blind"], t - p["blind"])
    pk = p["pockets"]
    sm = start_sketch(model)  # weight pockets from the bottom face, clear of every hole
    for a, half in pk["at"]:
        sector(sm, pk["r"][0], pk["r"][1], a - half, a + half)
    cut(model, pk["depth"], 0.0)
    sc = p["screws"]
    hole = side_cut(model, 2, lambda sm: circle(sm, -sc["z"], 0.0, sc["dia"]), sc["depth"], r - sc["depth"])
    circular_pattern(model, hole, sc["count"])
    vol = v1.volume_cm3(model)
    print(f"  bulkhead: {vol:.1f} cm3, about {vol * 2.70:.0f} g in 6061")
    return finish(model, path, "alu")


def build_eyebolt(sw, tpl, path, p):
    eb = p["eyebolt"]
    shank = p["bulkhead_thk"] + eb["nut"][1] + eb["stick_out"] + eb["rod"] / 2 + below(p)
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    circle(sm, eb["ring_r"], 0.0, eb["rod"])
    sm.CreateCenterLine(0.0, -0.02, 0.0, 0.0, 0.02, 0.0)
    feat = model.FeatureManager.FeatureRevolve2(
        True, True, False, False, False, False, 0, 0, 2 * math.pi, 0.0, False, False, 0.0, 0.0,
        0, 0.0, 0.0, True, True, True)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("eyebolt ring failed")
    sm = start_sketch(model)
    circle(sm, 0.0, 0.0, eb["rod"])
    extrude(model, shank, eb["ring_r"])
    return finish(model, path, "steel")


def below(p):
    return p["shield"]["thk"] + p["eyebolt"]["washer"][1]


def build_hex(sw, tpl, path, af, thk, hole, color):
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    rr = af / math.sqrt(3)
    v1.polygon(sm, [(rr * math.cos(math.radians(30 + 60 * i)), rr * math.sin(math.radians(30 + 60 * i))) for i in range(6)])
    circle(sm, 0, 0, hole)
    extrude(model, thk)
    return finish(model, path, color)


def slot_outline(sm, p, clear, r_out):
    """Board / frame outline: outer arc, the channel slot and the pillar arc with tangent
    fillets into the slot's bottom line."""
    cx, cy = p["pillar_c"]
    half = p["rail"]["x_out"] + clear
    (fx, fy), rf, (tx, ty), yl = web(p, clear)
    y_edge = math.sqrt(r_out * r_out - half * half)
    sm.CreateArc(*P(0, 0), *P(-half, y_edge), *P(half, y_edge), 1)
    sm.CreateLine(*P(half, y_edge), *P(half, yl))
    sm.CreateLine(*P(half, yl), *P(fx, yl))
    if rf > 1e-6:  # fillet arc (centre (fx, fy)) from the line down to the pillar arc, clockwise
        sm.CreateArc(*P(fx, fy), *P(fx, yl), *P(tx, ty), 1)
        sm.CreateArc(*P(cx, cy), *P(-tx, ty), *P(tx, ty), 1)
        sm.CreateArc(*P(-fx, fy), *P(-tx, ty), *P(-fx, yl), 1)
    sm.CreateLine(*P(-fx, yl), *P(-half, yl))
    sm.CreateLine(*P(-half, yl), *P(-half, y_edge))
    return half, yl, y_edge


def build_pcb(sw, tpl, path, p):
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    half, yl, y_edge = slot_outline(sm, p, p["slot_clear"], p["pcb_dia"] / 2)
    for x, y in p["rods"]:
        circle(sm, x, y, p["rod_hole"])
    extrude(model, p["pcb_thk"])
    area = v1.volume_cm3(model) * 1000 / p["pcb_thk"]
    print(f"  pcb: {area:.0f} mm2")
    fillet(model, p["slot_corner_r"], vertical_at([(half, yl), (-half, yl)]), "slot corners")
    fillet(model, p["tip_r"], vertical_at([(half, y_edge), (-half, y_edge)]), "tips")
    finish(model, path, "pcb")
    return area


def build_spine(sw, tpl, path, p):
    st = stack(p)
    model = new_part(sw, tpl)
    base, w = st["base"], p["wall"]
    cx, cy = p["pillar_c"]
    pr = p["pillar_r"]
    z0, z1 = st["flare"]
    b = p["bay"]
    bx0, bx1, by0, by1 = *b["x"], *b["y"]
    f = p["foot"]
    # 1 pillar tube, bore open to the bulkhead
    sm = start_sketch(model)
    circle(sm, cx, cy, 2 * pr)
    circle(sm, cx, cy, 2 * (pr - w))
    extrude(model, z0 - base, base)
    # 2 filleted flare (outer), fillet law t = 1 - sqrt(1 - u^2)
    def flare(pr_, x0_, y0_, x1_, y1_, r_, cut_):
        k, n = p["flare_sections"], 64
        sks = []
        sm_ = sketch_on(model, ref_plane(model, z0))
        circle(sm_, cx, cy, 2 * pr_)
        sks.append(close_sketch(model))
        for i in range(1, k):
            u = i / k
            t = 1 - math.sqrt(max(0.0, 1 - u * u))
            pts = []
            for j in range(n):
                th = 2 * math.pi * j / n
                ax, ay = cx + pr_ * math.cos(th), cy + pr_ * math.sin(th)
                bx_, by_ = rrect_point(th, x0_, y0_, x1_, y1_, r_)
                pts.append((ax + (bx_ - ax) * t, ay + (by_ - ay) * t))
            sm_ = sketch_on(model, ref_plane(model, z0 + (z1 - z0) * u))
            spline(sm_, pts)
            sks.append(close_sketch(model))
        sm_ = sketch_on(model, ref_plane(model, z1))
        rrect(sm_, x0_, y0_, x1_, y1_, r_)
        sks.append(close_sketch(model))
        model.ClearSelection2(True)
        sel = noarg(model.SelectionManager, "CreateSelectData")
        sel.Mark = 1
        for s_ in sks:
            s_.Select4(True, sel)
        fm = model.FeatureManager
        if cut_:
            fm._FlagAsMethod("InsertCutBlend")
            feat = fm.InsertCutBlend(False, True, False, 1.0, 0, 0, False, 0.0, 0.0, 0, True, True)
        else:
            feat = fm.InsertProtrusionBlend2(False, True, False, 1.0, 0, 0, 1.0, 1.0, True, True,
                                             False, 0.0, 0.0, 0, True, True, True, 0)
        model.ClearSelection2(True)
        if feat is None:
            raise RuntimeError("flare " + ("cut" if cut_ else "loft") + " failed")
    flare(pr, bx0, by0, bx1, by1, b["r"], False)
    # 3 bay box (hollowed at the end)
    sm = start_sketch(model)
    rrect(sm, bx0, by0, bx1, by1, b["r"])
    extrude(model, b["top"] - z1, z1)
    # 4 foot
    sm = start_sketch(model)
    rrect(sm, -f["x"], f["y"][0], f["x"], f["y"][1], f["r"])
    circle(sm, cx, cy, 2 * (pr - w))
    for x, y in f["holes"]:
        circle(sm, x, y, f["hole"])
    extrude(model, f["thk"], base)
    # 5 back plate and the R6 webs that join it to the pillar (no notch)
    r = p["rail"]
    bp = p["back_plate"]
    sm = start_sketch(model)
    v1.rect(sm, -r["x_out"], bp["y"][0], r["x_out"], bp["y"][1])
    extrude(model, z1 + bp["into_bay"] - base, base)
    (fx, fy), rf, (tx, ty), yl = web(p, 0.0)
    ri = pr - 1.0  # overlap into the pillar wall
    for sx in (1, -1):
        d = math.hypot(fx - cx, fy - cy)
        ix, iy = cx + ri * (fx - cx) / d, cy + ri * (fy - cy) / d  # inner end of the radial edge
        ax = math.sqrt(ri * ri - (yl + 1.0 - cy) ** 2)  # inner arc meets the overlap line
        sm = start_sketch(model)
        sm.CreateLine(*P(sx * ax, yl + 1.0), *P(sx * fx, yl + 1.0))
        sm.CreateLine(*P(sx * fx, yl + 1.0), *P(sx * fx, yl))
        sm.CreateArc(*P(sx * fx, fy), *P(sx * fx, yl), *P(sx * tx, ty), 1 if sx > 0 else -1)
        sm.CreateLine(*P(sx * tx, ty), *P(sx * ix, iy))
        sm.CreateArc(*P(cx, cy), *P(sx * ix, iy), *P(sx * ax, yl + 1.0), 1 if sx > 0 else -1)
        extrude(model, z1 - base - f["thk"], base + f["thk"])
    # 6 rails
    prof = rail_profile(p)
    rail = lambda sm: v1.polygon(sm, [(-z, y) for y, z in prof])  # noqa: E731
    side_boss(model, 2, rail, r["x_out"] - r["x_in"], r["x_in"], False)
    side_boss(model, 2, rail, r["x_out"] - r["x_in"], r["x_in"], True)
    # 7 antenna brackets on -X and -Y
    a4, a9 = p["whip_433"], p["whip_923"]
    sm = start_sketch(model)
    yc = bay_cy(p)
    v1.rect(sm, bx0 - a4["out"], yc - a4["half"], bx0 + 1.0, yc + a4["half"])
    xw = bx0 - a4["out"] / 2
    circle(sm, xw, yc, a4["dia"] * 0.65)
    extrude(model, a4["thk"], a4["top"] - a4["thk"])
    sm = start_sketch(model)
    v1.rect(sm, -a9["half"], by0 - a9["out"], a9["half"], by0 + 1.0)
    yw = by0 - a9["out"] / 2 - 1.0
    circle(sm, 0.0, yw, a9["dia"] * 1.08)
    extrude(model, a9["thk"], a9["top"] - a9["thk"])
    # 8 hollow the flare (inside 4 mm), the bay (4 mm walls, roof), then the floor
    flare(pr - w, bx0 + w, by0 + w, bx1 - w, by1 - w, 1.0, True)
    sm = start_sketch(model)
    rrect(sm, bx0 + w, by0 + w, bx1 - w, by1 - w, 1.0)
    cut(model, b["top"] - w - z1, z1)
    hx, hy, hd = b["floor_hole"]
    sm = start_sketch(model)
    rrect(sm, bx0 + w, by0 + w, bx1 - w, by1 - w, 1.0)
    circle(sm, hx, hy, hd)
    extrude(model, b["floor"], z1)
    # 9 holes: roof (QHA feed, tracker SMA), side window, cover screws, coax
    q, tw = p["qha"], p["tracker_whip"]
    sm = start_sketch(model)
    circle(sm, *q["pos"], q["feed_hole"])
    circle(sm, *tw["pos"], tw["hole"])
    cut(model, w + 2.0, b["top"] - w - 1.0)
    wn, cv = p["window"], p["cover"]
    fz0, fz1 = z1 + b["floor"] + wn["z0"], b["top"] - wn["z1"]
    side_cut(model, 2, lambda sm: v1.rect(sm, -fz1, yc - wn["y"], -fz0, yc + wn["y"]), 10.0, bx1 - w - 1.0)
    rows = [fz0 + (fz1 - fz0) * i / (cv["rows"] - 1) for i in range(cv["rows"])]
    side_cut(model, 2, lambda sm: [circle(sm, -z, yc + sy * cv["screw_y"], cv["tap"]) for z in rows for sy in (1, -1)],
             w, bx1 - w)
    ch = p["coax_hole"]
    side_cut(model, 2, lambda sm: circle(sm, -(a4["top"] - a4["thk"] - 6.0), yc, ch), w + 2.0, -(abs(bx0) + 1.0))
    # Top plane sketch (x, y) -> model (X, -Z), normal +Y; a negative offset starts at -Y
    side_cut(model, 1, lambda sm: [circle(sm, 0.0, -(a9["top"] - a9["thk"] - 6.0), ch)], w + 2.0, -(abs(by0) + 1.0))
    gs = p["gnss_side"]
    side_cut(model, 1, lambda sm: circle(sm, 0.0, -(gs["z"] - 4.0), ch), w + 2.0, by1 - w - 1.0)
    # 10 battery boxes: rail screws, lead exits; bore divider and windows to the board stack
    bx = p["box"]
    h = box_dims(p)["h"]
    ys, ze, rh, _ = bx["rail_screw"]
    zs = [t + z for t in tiers(p) for z in (ze, h - ze)]
    side_cut(model, 2, lambda sm: [circle(sm, -z, ys, rh) for z in zs], 2 * r["x_out"] + 2.0, -(r["x_out"] + 1.0))
    (lx0, lz0), (lx1, lz1) = bx["lead"]
    t0, t1 = tiers(p)
    # backup (lower) leads: box back -> back plate -> pillar wall -> -X half of the bore
    side_cut(model, 1, lambda sm: circle(sm, lx0, -(t0 + lz0), bx["lead_hole"]), bx["y0"] + 2.0 - (cy + 12.0), cy + 12.0)
    # main (upper) leads: box back -> back plate -> bay +Y wall -> bay
    side_cut(model, 1, lambda sm: circle(sm, lx1, -(t1 + lz1), bx["lead_hole"]), bx["y0"] + 2.0 - (by1 - w - 2.0), by1 - w - 2.0)
    dv = p["divider"]
    sm = start_sketch(model)
    v1.rect(sm, -dv["thk"] / 2, cy - (pr - w) - 0.5, dv["thk"] / 2, cy + (pr - w) + 0.5)
    extrude(model, z0 - dv["z0"], dv["z0"])
    bw = p["bore_windows"]
    wy0, wy1 = bw["y"]
    side_cut(model, 2, lambda sm: v1.rect(sm, -bw["-X"][1], wy0, -bw["-X"][0], wy1), w + 3.0, -(pr + 1.0))
    side_cut(model, 2, lambda sm: v1.rect(sm, -bw["+X"][1], wy0, -bw["+X"][0], wy1), w + 3.0, pr - w - 2.0)
    hide_planes(model)
    vol = v1.volume_cm3(model)
    print("  spine box", box_mm(model), f"volume {vol:.0f} cm3 (about {vol * 1.27:.0f} g solid PETG)")
    return finish(model, path, "print")


def build_battery_box(sw, tpl, path, p, lead):
    """Closed battery box for one 2S pack, z = 0 at its bottom: pocket for pack + foam, open
    front closed by the lid, M2 taps for the lid in the end walls, M3 taps for the rail screws,
    one lead hole in the back wall."""
    bx, d = p["box"], box_dims(p)
    h = d["h"]
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    v1.rect(sm, -bx["x"], bx["y0"], bx["x"], d["y_in"][1])
    extrude(model, h)
    sm = start_sketch(model)
    v1.rect(sm, -d["ix"], d["y_in"][0], d["ix"], d["y_in"][1] + 1.0)
    cut(model, h - 2 * bx["end"], bx["end"])
    lx, hole, tap, depth = bx["lid_screw"]
    # Top plane (x, y) -> (X, -Z): lid screw taps from the front face back into the end walls
    side_cut(model, 1, lambda sm: [circle(sm, sx * lx, -z, tap) for sx in (1, -1) for z in (bx["end"] / 2, h - bx["end"] / 2)],
             depth, d["y_in"][1] - depth)
    ys, ze, _, btap = bx["rail_screw"]
    side_cut(model, 2, lambda sm: [circle(sm, -z, ys, btap) for z in (ze, h - ze)], 2 * bx["x"] + 2.0, -(bx["x"] + 1.0))
    side_cut(model, 1, lambda sm: circle(sm, lead[0], -lead[1], bx["lead_hole"]), bx["back"] + 2.0, bx["y0"] - 1.0)
    return finish(model, path, "print")


def build_lid(sw, tpl, path, p):
    bx, d = p["box"], box_dims(p)
    h = d["h"]
    lx, hole, _, _ = bx["lid_screw"]
    y0, y1 = d["y_lid"]
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    v1.rect(sm, -bx["lid_half"], y0, bx["lid_half"], y1)
    extrude(model, h)
    side_cut(model, 1, lambda sm: [circle(sm, sx * lx, -z, hole) for sx in (1, -1) for z in (bx["end"] / 2, h - bx["end"] / 2)],
             y1 - y0 + 2.0, y0 - 1.0)
    return finish(model, path, "print")


def build_foam(sw, tpl, path, p):
    """EVA liner, z = 0 at the pocket bottom: a sleeve round the pack plus two end pads."""
    d, (px, py, pz), fo = box_dims(p), p["pack"], p["foam"]
    y0, y1 = d["y_in"]
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    v1.rect(sm, -d["ix"], y0, d["ix"], y1)
    v1.rect(sm, -px / 2, y0 + fo, px / 2, y1 - fo)
    extrude(model, pz, fo)
    for z0 in (0.0, pz + fo):
        sm = start_sketch(model)
        v1.rect(sm, -d["ix"], y0, d["ix"], y1)
        extrude(model, fo, z0)
    return finish(model, path, "spacer")


def build_pack(sw, tpl, path, p):
    """2S pack placeholder: two cells side by side under one shrink sleeve (a rounded block)."""
    d, (px, py, pz), fo = box_dims(p), p["pack"], p["foam"]
    y0 = d["y_in"][0] + fo
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    rrect(sm, -px / 2, y0, px / 2, y0 + py, py / 2 - 0.01)
    extrude(model, pz)
    return finish(model, path, "cell")


def build_cradle(sw, tpl, path, p):
    """Printed tracker cradle, z = 0 on the bay floor: two U bands open to +X with lips."""
    b, w, tr, cr = p["bay"], p["wall"], p["tracker"], p["cradle"]
    sx, sy, _ = tr["size"]
    x0, x1 = tr["x0"], tr["x0"] + sx
    yc = (b["y"][0] + b["y"][1]) / 2
    y0, y1 = yc - sy / 2, yc + sy / 2
    model = new_part(sw, tpl)
    for zb in cr["bands"]:
        sm = start_sketch(model)
        rrect(sm, b["x"][0] + w, b["y"][0] + w, b["x"][1] - w, b["y"][1] - w, 1.0)
        extrude(model, cr["band_h"], zb)
        sm = start_sketch(model)
        v1.rect(sm, x0, y0, x1, y1)
        cut(model, cr["band_h"] + 1.0, zb - 0.5)
        sm = start_sketch(model)
        v1.rect(sm, x1 - 1.0, y0 + cr["lip"], b["x"][1] + 1.0, y1 - cr["lip"])
        cut(model, cr["band_h"] + 1.0, zb - 0.5)
    return finish(model, path, "print")


def build_cover(sw, tpl, path, p, rows):
    c = p["cover"]
    st = stack(p)
    b = p["bay"]
    z0 = st["flare"][1] + b["floor"] + p["window"]["z0"] - c["rim"]
    z1 = b["top"] - p["window"]["z1"] + c["rim"]
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    v1.rect(sm, 0, -c["y"], c["thk"], c["y"])
    extrude(model, z1 - z0)
    side_cut(model, 2, lambda sm: [circle(sm, -(z - z0), s * c["screw_y"], c["hole"]) for z in rows for s in (1, -1)],
             c["thk"] + 2.0, -1.0)
    finish(model, path, "cover")
    return z0


def build_sma_whip(sw, tpl, path, sma, dia, length):
    model = new_part(sw, tpl)
    sm = start_sketch(model)
    circle(sm, 0, 0, sma[0])
    extrude(model, sma[1])
    sm = start_sketch(model)
    circle(sm, 0, 0, dia)
    extrude(model, length, sma[1])
    return finish(model, path, "conn")


# ------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--out", default=here)
    args = ap.parse_args()
    p = PARAMS
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    tpl = find_template("part 0251mm to 1000mm.prtdot")
    atpl = find_template("assembly 0251mm to 1000mm.asmdot")

    def f(name):
        return os.path.join(out, PREFIX + name)

    for n in os.listdir(out):
        if n.startswith(PREFIX) and n.split(".")[-1] in ("SLDPRT", "SLDASM", "STEP", "png"):
            os.remove(os.path.join(out, n))

    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")

    st = stack(p)
    base = st["base"]
    ts = tiers(p)
    eb, sc = p["eyebolt"], p["screws"]
    b = p["bay"]
    z1 = st["flare"][1]
    fz0, fz1 = z1 + b["floor"] + p["window"]["z0"], b["top"] - p["window"]["z1"]
    rows = [fz0 + (fz1 - fz0) * i / (p["cover"]["rows"] - 1) for i in range(p["cover"]["rows"])]
    hole = lambda d: (lambda sm: circle(sm, *p["eye_pos"], d))  # noqa: E731

    print("building parts ...")
    build_bulkhead(sw, tpl, f("bulkhead.SLDPRT"), p)
    v1.build_ring(sw, tpl, f("oring.SLDPRT"), *p["oring"]["r"], p["oring"]["z"][1] - p["oring"]["z"][0], 0.0, "conn")
    slen = screw_len(p)
    screw = build_cyl(sw, tpl, f("radial_screw_m4.SLDPRT"), sc["dia"], slen, "steel")
    sm = start_sketch(screw)
    circle(sm, 0, 0, sc["head"][0])
    extrude(screw, sc["head"][1], slen)
    save(screw, f("radial_screw_m4.SLDPRT"))
    model = new_part(sw, tpl)  # G10 shield
    sm = start_sketch(model)
    circle(sm, 0, 0, p["shield"]["dia"])
    circle(sm, *p["eye_pos"], eb["washer"][2])
    for wx, wy in p["wire_holes"]:
        circle(sm, wx, wy, p["wire_hole"])
    extrude(model, p["shield"]["thk"])
    finish(model, f("g10_shield.SLDPRT"), "g10")
    build_cyl(sw, tpl, f("eyebolt_washer.SLDPRT"), eb["washer"][0], eb["washer"][1], "steel", eb["washer"][2])
    build_eyebolt(sw, tpl, f("eyebolt_m10.SLDPRT"), p)
    build_hex(sw, tpl, f("eyebolt_nut.SLDPRT"), eb["nut"][0], eb["nut"][1], eb["nut_hole"], "steel")
    build_cyl(sw, tpl, f("wire_plug.SLDPRT"), p["wire_hole"], base, "conn")
    area = build_pcb(sw, tpl, f("pcb_outline.SLDPRT"), p)
    rod_z0 = base - p["blind"]
    rod_len = st["nut_top"] + 1.6 - rod_z0
    build_cyl(sw, tpl, f("rod_m4.SLDPRT"), p["rod_dia"], rod_len, "steel")
    build_cyl(sw, tpl, f("standoff_m4_long.SLDPRT"), p["spacer_od"], st["standoff"], "alu", p["rod_hole"])
    build_cyl(sw, tpl, f("spacer_m4_stack.SLDPRT"), p["spacer_od"], p["spacer_len"], "alu", p["rod_hole"])
    build_hex(sw, tpl, f("nut_m4.SLDPRT"), p["nut_af"], p["nut_thk"], p["rod_dia"], "steel")
    build_spine(sw, tpl, f("spine.SLDPRT"), p)
    cz0 = build_cover(sw, tpl, f("side_cover.SLDPRT"), p, rows)
    for i, lead in enumerate(p["box"]["lead"]):
        build_battery_box(sw, tpl, f(f"battery_box_{'backup' if i == 0 else 'main'}.SLDPRT"), p, lead)
    build_lid(sw, tpl, f("battery_lid.SLDPRT"), p)
    build_foam(sw, tpl, f("battery_foam.SLDPRT"), p)
    build_pack(sw, tpl, f("pack_2s_18650.SLDPRT"), p)
    tr = p["tracker"]
    build_box(sw, tpl, f("tracker.SLDPRT"), *tr["size"], "conn", x0=tr["x0"],
              y0=(b["y"][0] + b["y"][1]) / 2 - tr["size"][1] / 2)
    build_cradle(sw, tpl, f("tracker_cradle.SLDPRT"), p)
    q, tw, a4, a9, gs = p["qha"], p["tracker_whip"], p["whip_433"], p["whip_923"], p["gnss_side"]
    build_cyl(sw, tpl, f("qha_main.SLDPRT"), q["dia"], q["len"], "g10")
    build_sma_whip(sw, tpl, f("ant_tracker.SLDPRT"), tw["sma"], tw["dia"], tw["len"])
    build_cyl(sw, tpl, f("ant_433.SLDPRT"), a4["dia"], a4["len"], "conn")
    build_cyl(sw, tpl, f("ant_923.SLDPRT"), a9["dia"], a9["len"], "conn")
    build_box(sw, tpl, f("gnss_backup.SLDPRT"), gs["size"][0], gs["size"][1], gs["size"][2], "pcb",
              y0=0.0)

    print("assembling ...")
    asm = sw.NewDocument(atpl, 0, 0, 0)
    comps = []
    add = lambda name, z, x=0.0, y=0.0: comps.append(place(sw, asm, f(name), z, x, y))  # noqa: E731
    ex, ey = p["eye_pos"]
    add("bulkhead.SLDPRT", 0.0)
    add("oring.SLDPRT", p["oring"]["z"][0])
    add("g10_shield.SLDPRT", -p["shield"]["thk"])
    add("eyebolt_washer.SLDPRT", -below(p), ex, ey)
    add("eyebolt_m10.SLDPRT", -eb["ring_r"] - eb["rod"] / 2 - below(p), ex, ey)
    add("eyebolt_nut.SLDPRT", base, ex, ey)
    for wx, wy in p["wire_holes"]:
        add("wire_plug.SLDPRT", 0.0, wx, wy)
    for i in range(sc["count"]):
        a = 360.0 * i / sc["count"]
        comps.append(place_radial(sw, asm, f("radial_screw_m4.SLDPRT"), a,
                                  p["bulkhead_dia"] / 2 - sc["depth"], sc["z"]))
    add("spine.SLDPRT", 0.0)
    add("side_cover.SLDPRT", cz0, b["x"][1], bay_cy(p))
    for z in st["pcb_z"]:
        add("pcb_outline.SLDPRT", z)
    for x, y in p["rods"]:
        add("rod_m4.SLDPRT", rod_z0, x, y)
        add("standoff_m4_long.SLDPRT", base, x, y)
        for z in st["pcb_z"][:-1]:
            add("spacer_m4_stack.SLDPRT", z + p["pcb_thk"], x, y)
        add("nut_m4.SLDPRT", st["frame_top"], x, y)
    for i, t in enumerate(ts):
        add(f"battery_box_{'backup' if i == 0 else 'main'}.SLDPRT", t)
        add("battery_lid.SLDPRT", t)
        add("battery_foam.SLDPRT", t + p["box"]["end"])
        add("pack_2s_18650.SLDPRT", t + p["box"]["end"] + p["foam"])
    floor_top = z1 + b["floor"]
    add("tracker.SLDPRT", floor_top)
    add("tracker_cradle.SLDPRT", floor_top)
    add("qha_main.SLDPRT", b["top"], *q["pos"])
    add("ant_tracker.SLDPRT", b["top"], *tw["pos"])
    add("ant_433.SLDPRT", a4["top"] - a4["thk"] - a4["len"], b["x"][0] - a4["out"] / 2, bay_cy(p))
    add("ant_923.SLDPRT", a9["top"] - a9["thk"] - a9["len"], 0.0, b["y"][0] - a9["out"] / 2 - 1.0)
    add("gnss_backup.SLDPRT", gs["z"], 0.0, b["y"][1])
    noarg(asm, "EditRebuild3")

    mgr = asm.InterferenceDetectionManager
    mgr.TreatCoincidenceAsInterference = False
    for method in ("GetInterferences", "GetInterferenceCount", "Done"):
        mgr._FlagAsMethod(method)
    found = mgr.GetInterferences()
    count = mgr.GetInterferenceCount()
    print(f"interference check: {count} interfering pair(s)")
    for item in (found or []):
        print("  ", [noarg(c, "Name2") for c in item.Components], f"{item.Volume * 1e9:.2f} mm^3")
    mgr.Done()

    reach = max(math.hypot(*rrect_point(2 * math.pi * i / 360, b["x"][0], b["y"][0], b["x"][1], b["y"][1], b["r"]))
                for i in range(360))
    bxp, d = p["box"], box_dims(p)
    top_t = ts[-1] + d["h"]
    rows_c = [
        ("bulkhead flange edge", p["bulkhead_dia"] / 2, 0.0),
        ("bulkhead ring edge", p["boss"]["dia"] / 2, base + 0.5),
        ("bottom board edge", p["pcb_dia"] / 2, st["pcb_z"][0]),
        ("top board edge", p["pcb_dia"] / 2, st["top"]),
        ("upper battery box corner", math.hypot(bxp["x"], d["y_in"][1]), top_t),
        ("upper battery lid corner", math.hypot(bxp["lid_half"], d["y_lid"][1]), top_t),
        ("bay corner, top", reach, b["top"]),
        ("side cover corner, top", math.hypot(b["x"][1] + p["cover"]["thk"], abs(bay_cy(p)) + p["cover"]["y"]), fz1 + p["cover"]["rim"]),
        ("433 bracket corner", math.hypot(b["x"][0] - a4["out"], abs(bay_cy(p)) + a4["half"]), a4["top"]),
        ("923 bracket corner", math.hypot(a9["half"], b["y"][0] - a9["out"]), a9["top"]),
        ("backup GNSS board corner", math.hypot(gs["size"][0] / 2, b["y"][1] + gs["size"][1]), gs["z"] + gs["size"][2]),
        ("QHA top edge", math.hypot(*q["pos"]) + q["dia"] / 2, b["top"] + q["len"]),
        ("tracker whip tip", math.hypot(*tw["pos"]) + tw["dia"] / 2, b["top"] + tw["sma"][1] + tw["len"]),
    ]
    worst, worst_pass = 1e9, 1e9
    for y, z in rail_profile(p):
        if y > p["rail"]["y"][0]:
            worst = min(worst, nose_r(z) - math.hypot(p["rail"]["x_out"], y))
            worst_pass = min(worst_pass, pass_r(z) - math.hypot(p["rail"]["x_out"], y))
    print("radial clearance to the NOSE_v3.2 inner surface (bulkhead bottom at the cone's open end);")
    print("  final = where the part ends up, pass = narrowest point it passes on the way in")
    for label, rad, z in rows_c:
        print(f"  {label:26s} z={z:6.1f}  part r={rad:5.1f}  wall r={nose_r(z):5.1f}  final={nose_r(z) - rad:5.1f}"
              f"  pass={pass_r(z) - rad:5.1f}")
    print(f"  {'rail outer edge (min)':26s} final={worst:5.1f}  pass={worst_pass:5.1f}")
    print(f"board area: {area:.0f} mm^2 per board")
    print("stack z:", {k: (round(v, 2) if not isinstance(v, (list, tuple)) else [round(x, 2) for x in v]) for k, v in st.items()})
    print("battery boxes z:", [(round(t, 1), round(t + d["h"], 1)) for t in ts], " rail top", round(rail_top(p), 1),
          " pocket", round(2 * d["ix"], 1), "x", round(d["y_in"][1] - d["y_in"][0], 1))
    print("radial screw length", slen, " rod length", round(rod_len, 2))

    save(asm, f("assembly.SLDASM"))
    try:
        err = asm.SaveAs3(f("assembly.STEP"), 0, 1)
        print("STEP", "written" if not err else f"failed ({err})")
    except Exception as exc:
        print("  note: STEP not written:", exc)
    snapshot(asm, f("view_iso.png"), "*Isometric", 7)
    snapshot(asm, f("view_side.png"), "*Right", 4)
    snapshot(asm, f("view_battery_side.png"), "*Top", 5)
    snapshot(asm, f("view_antenna_side.png"), "*Bottom", 6)
    snapshot(asm, f("view_top.png"), "*Front", 1)
    snapshot(asm, f("view_base.png"), "*Back", 2)
    asm.ShowNamedView2("*Isometric", 7)
    noarg(asm, "ViewZoomtofit2")
    print("total components:", len(comps))
    print("written to", out)


if __name__ == "__main__":
    sys.exit(main())
