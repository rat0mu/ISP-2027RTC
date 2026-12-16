"""Generate the avionics bay concept model (avbay v1.9) in SOLIDWORKS.

v1.9: v1.8 C1 with the structural changes of the 2026-12-12 review (see the v1.9 PARAMS block).


v1.8 C1 antenna layout (latest; the v0.12 arrangement moved to v1.8 stations, sizes are placeholders):
- Cap: main GNSS QHA 29 x 58 at the centre; tracker LoRa whip (80) on an SMA jack at (0, +24).
  Cap screws back at (0, +-38); the cap holes now go through the lip as well.
- -X face: 433 MHz loaded whip (10 x 115) hanging from a bracket at (-38, 0), feed z 210.
- -Y face: 923 MHz telemetry whip (80) hanging from a bracket at (-2, -45), feed z 182.
- +Y face: backup GNSS board (L76K, 30 x 8 x 45, patch facing +Y) on the bosses, z 155..200,
  without the zip-tie posts of row z 168; 923 MHz recovery helical (10 x 14) out of the face at x -2, z 112.

v1.8 (from v1.5, docs/rf_antenna_layout.md; v1.6 and v1.7 were plans only):
- Both GNSS QHAs stand side by side directly on the cap, no mast and no seats: main (28 dia)
  at (0, -20), a smaller backup (22 dia placeholder) at (0, +25), both 50 tall, centres 45 apart.
- The tracker whip hanging from the -Y bracket is 71 long, so its tip stays 25 above the bay floor.
- (revised) all antennas and their mounts are removed for now: no GNSS QHAs, 433 MHz helical,
  recovery antennas, tracker whip, SMA jacks, -X shelf, +Y and -X antenna blocks, -Y bracket or
  coax holes. The last layout is kept in ANTENNAS_REMOVED below.
- (before that, in v1.8) the backup QHA moved off the cap to the -X face: an 18 x 35 placeholder at
  (-40, 0), z 153..188, on a printed shelf above the recovery antennas; its coax enters the bay
  through a hole in the -X wall. The main QHA stays on the cap at (0, -20).

v1.5 (from v1.4, RF layout from the team's PDR antenna spec):
- GNSS: two active quadrifilar helical antennas (QHA), receivers on the board stack. Main on a
  printed mast on the axis (the highest part of the bay), backup on a low seat off axis toward
  +Y, so the backup top is below the main base (staggered, centres > 45 mm apart). Each has its
  own printed seat; the cap GNSS board of v1.4 is gone.
- 433 MHz: a short helical across the +Y face near the bay floor, perpendicular to the axis.
- 920 MHz main telemetry: the two radial recovery helicals on the -X face (RF switch); the
  hanging 920 MHz whip is gone and the tracker's whip hangs from its -Y face bracket instead.

v1.4 (from v1.2, RF layout "B": cap ground plane + sideways GNSS diversity):
- The cap carries a 1.6 mm FR4 board of the cap's outline with a solid ground: it is the main
  GNSS board (u-blox MAX-M10S + 25 x 25 x 4 passive patch, facing the tip) and the ground
  (counterpoise) for the 433 MHz whip. The patch sits at (0, +26), away from the 433 whip on
  the axis; the cap screws move to (+17, +38) and (-17, -38) to clear it.
- The backup GNSS (Seeed L76K antenna and board) is removed from the model; where the backup
  system gets its position is to be decided later (not drawn).
- The tracker whip moves to (0, -20); the 920 MHz whip bracket moves up to z 206..214 so the
  whip tip stays about 26 mm above the cells.

v1.2 (from v1.1): the commercial altimeter, its battery, battery pocket and switch are removed;
the bulkhead becomes a 3D printed base plate held by radial screws through the nose cone and
shoulder walls, with a load plate (paper phenolic or aluminium) on top and an eyebolt for the
recovery harness through both plates. The battery channel is 1 mm wider each way than in v1.1
and has 10 mm above the cells for the 2S pack leads, which leave through a 16 x 10 notch at the
top of the side cover; the bay floor closes the channel, so the bay is 2 mm higher.

v1.1 is a new layout (not a revision of v0.12):
- The bay starts where the nose cone flares out: the bulkhead bottom face sits at nose cone
  station 80 (the former NOSE_v2_base position) instead of the shoulder's open end, so the
  shoulder is left free for the recovery system. How the bulkhead is held is not decided;
  no twist lock or screws are modelled.
- All four 18650 cells stand in one tier inside the board slot (2 x 2), so the equipment bay
  above the boards is about 48 mm shorter; the boards grow from 110 to 120 mm to keep the
  usable board area after the wider slot.
- The custom GPS board moves inside the bay next to the tracker; the 433 MHz whip is a full
  quarter wave (165 mm).
- It assumes a nose cone 60 mm longer than NOSE_v2 (ogive stretched along the axis); the
  clearance report uses that assumed profile.

Layout
- Bulkhead plate at the nose cone base carries everything.
- Horseshoe boards are clamped on four M3 threaded rods with spacers, the
  way a stack of round boards is normally held; nothing screws into the
  printed spine.
- A 3D printed spine stands on the bulkhead inside the board slot. Its
  lower part is an open channel holding four 18650 cells standing upright:
  two welded pairs, each pair one behind the other along X so the channel
  (and the board slot) stays narrow, with about 1 mm of sleeve room around
  them. A pair slides out through the open (+X) side, which is closed by a
  printed cover held with eight M3 screws.
- Above the boards the spine widens (filleted neck) into one hollow
  equipment bay of constant section. The competition's stock GPS tracker
  stands inside it and slides in and out through the open +X side. The
  other three faces carry screw bosses for small modules and zip-tie posts
  for cables; a separate printed cap closes the top and carries the 433 MHz
  and tracker antennas and the two GNSS modules. The 920 MHz antenna hangs down
  along the -Y face from a small printed bracket.

Drives a running SOLIDWORKS session through its COM API and writes native
SLDPRT / SLDASM files plus preview images next to this script. All
dimensions live in PARAMS (mm).

Requirements: Windows, SOLIDWORKS 2018 or later, Python 3.10+, pywin32.
Usage:        python mechanical/cad/build_avbay.py [--out DIR]

The nose cone itself is not part of the output; the inner profile of the
structures team's NOSE_v3 (measured, NOSE_V3 below) is used for the printed
clearance report, the centering ring radius and the radial screw length, and
build_rocket.py places the result inside NOSE_v3. Nothing here is a strength,
thermal or manufacturing check.
"""

from __future__ import annotations

import argparse
import glob
import math
import os
import sys

import pythoncom
import win32com.client
from win32com.client import VARIANT

# v1.9 = v1.8 C1 plus the structural changes of the 2026-12-12 review (see the v1.9 block below).
# Only v1.9 is kept; the files of v1.8 and earlier were removed (2026-12-16) and stay in git history.
VERSION = "v1_9"
PREFIX = f"avbay_{VERSION}_"

# ---------------------------------------------------------------- parameters
PARAMS = {
    # boards
    "pcb_dia": 120.0,  # v1.1: larger boards keep the usable area after the 2 x 2 cell slot
    "pcb_thk": 1.6,
    "pcb_count": 5,  # 1 backup, 2 power, 3 main, 4 reserved, 5 comms
    "rod_pcd": 108.0,  # pitch circle of the threaded rods
    "rod_angles": (45, 135, 225, 315),
    "rod_hole": 3.2,  # M3 clearance
    "rod_dia": 3.0,
    "nut_dia": 6.0,
    "nut_thk": 2.4,
    "spacer_od": 5.5,
    "spacer_base_len": 10.0,  # bulkhead -> first board
    "spacer_len": 11.81,  # between boards = mated height of Samtec SFM/TFM, lead style -32
    "slot_clear": 1.0,  # board slot to spine wall
    "slot_corner_r": 6.0,
    "tip_r": 3.0,  # rounding of the two horseshoe tips
    # board-to-board stacking connector placeholders (Samtec SFM/TFM, 1.27 mm, two rows);
    # body sizes are estimates until samples are measured. x by y, centre at (x, +-y).
    "conn_main": (31.0, 6.0),  # 2x20 on the +Y arm, main system bus
    "conn_backup": (18.3, 6.0),  # 2x10 on the -Y arm, backup system bus
    "conn_pos": (13.0, 36.0),
    # bulkhead
    "bulkhead_dia": 133.5,  # printed base plate; slides up through the NOSE_v2 shoulder bore (134)
    "bulkhead_tab": None,  # no twist lock
    # v1.2 mounting: a 3D printed base plate (bulkhead_dia, printed_thk) held by radial screws
    # through the nose cone and shoulder walls into heat-set inserts in its rim, a load plate
    # (paper phenolic or aluminium) on top of it, and an M8 eyebolt for the recovery harness
    # through both plates, nut on top. bulkhead_thk is the height of the two plates together.
    "plates": {"printed_thk": 15.0, "load_dia": 128.0, "load_thk": 4.0,
               "screws": {"angles": (0, 90, 180, 270), "z": 7.5, "insert_dia": 5.6, "insert_depth": 10.0,
                          "dia": 4.0, "len": 17.0, "head": (8.0, 2.5)}},
    "eyebolt": {"rod": 8.0, "ring_r": 14.0, "hole": 8.5, "nut": (13.0, 5.0), "stick_out": 2.0},
    # nose cone station of the bulkhead bottom face (from the nose cone open end): where the
    # cone starts to flare out, i.e. where the deleted NOSE_v2_base disc was
    "mount_station": 80.0,
    "bulkhead_thk": 19.0,  # printed base plate 15 + load plate 4
    # tether eye for the line to the main harness, one piece with the bulkhead: a round bar
    # bent in a half circle in the YZ plane under the plate. Bar diameter, centre-line radius
    # of the bend, straight length between the plate and the bend
    "eye": {"rod": 10.0, "radius": 15.0, "straight": 6.0},
    "wire_hole": 10.0,  # deployment harness pass-through
    "wire_hole_x": -40.0,
    # spine: battery channel (U section, open toward +X)
    "cell_dia": 18.5,
    "cell_len": 65.0,
    "cavity_x": (-21.0, 21.0),  # two cells one behind the other along X, 1.75 mm per side for wrap and print tolerance
    "cavity_half_y": 21.5,  # two 2S packs side by side along Y, 2.25 mm per side, 1.5 mm between the packs
    "cell_tiers": 1,  # v1.1: all four cells in one tier inside the board slot (2 x 2)
    "spine_wall": 3.0,
    "spine_corner_r": 5.0,  # rounding of the two back corners
    "foot_x": (-27.0, 24.0),
    "foot_half_y": 32.0,  # wider than the channel so the screws clear its walls
    "foot_thk": 4.0,
    "foot_holes": [(-21.0, 28.5), (-21.0, -28.5), (18.0, 28.5), (18.0, -28.5)],  # M4 heads clear the 24.5 channel wall
    "foot_hole": 4.3,  # M4 clearance
    "floor_thk": 3.0,
    "cell_gap": 2.0,  # contact space under each cell tier
    # room above the cells for the pack leads (they leave the top end of each 2S pack and go out
    # through the notch at the top of the side cover); the bay floor is the channel roof
    "lead_space": 10.0,
    # screwed side cover over the open (+X) face of the battery channel; lugs on
    # the outside of the channel walls sit between the boards (rows are stations)
    "cover": {"thk": 3.0, "end_gap": 0.5, "lug_len": 8.0, "lug_out": 6.0, "lug_tall": 8.0,
              "rows_z": (36.5, 76.7, 90.5), "pilot": 2.5, "screw_hole": 3.4,
              "wire_half": 8.0, "wire_tall": 10.0, "floor_clear": 0.5},  # lead notch at the top of the cover, 16 x 10
    # spine: equipment bays (hollow, rounded boxes centred on the axis)
    "bay_wall": 4.0,
    "bay_z": (100.0, 226.0),  # stations of the bay floor and top
    "bay_half": (30.0, 40.0),  # half size in x and y, constant over the height
    "bay_corner_r": 10.0,
    "neck_fillet": 8.0,  # channel walls into the bay 1 floor
    "bay_bottom_fillet": 6.0,
    "bay_top_fillet": 5.0,
    "window_z": (104.0, 218.0),  # opening in the +X wall for the tracker and the GPS board
    "window_half_y": 34.0,
    # stock GPS tracker (RTC 2027 Rocket Beacon): a 106 x 57 board with LoRa, GNSS and MCU on
    # one side (11 mm tall with the right-angle SMA) and an 18650 holder on the other (23 mm);
    # size from the organiser's PCB layout slide, thickness = 11 + 1.6 board + 23, rounded up
    "tracker": {"size": (36.0, 57.0, 106.0), "z": 108.0, "x": 3.0},  # x, y, z extents; moved +X to leave room for the GPS board
    # v1.5 antennas: nothing but the two GNSS helicals stands on the cap. The tracker's own LoRa
    # antenna (TW band) hangs from the -Y face bracket (the 920 MHz whip's place in v1.4); the main
    # 920 MHz telemetry uses the two radial recovery helicals below (RF switch).
    "ant_side": {"pos": (-2.0, -45.0), "dia": 6.0, "len": 71.0,  # v1.8: tip >= 25 above the bay floor
                 "mount": {"z": (206.0, 214.0), "half_x": 5.0, "out": 10.0, "hole": 6.5}},  # bracket on the -Y face; SMA and whip hang below it
    # 433 MHz short helical (backup telemetry) across the +Y face, perpendicular to the
    # axis, as low as the face allows (far from the GNSS antennas): printed block (x span, z span,
    # from the face out to block_y) with the SMA jack on its +X face; antenna along +X on the line
    # (axis_y, z); cable hole along X into the block, then along Y through the +Y wall. Sizes estimated.
    "ant_433": {"axis_y": 46.0, "z": 111.0, "block_x": (-20.0, -8.0), "block_z": (103.0, 119.0),
                "block_y": 52.0, "hole": 6.5, "sma": (8.0, 6.0), "whip": (10.0, 36.0)},
    "sma_base": {"dia": 8.0, "len": 10.0},  # SMA jack under each antenna
    # recovery antennas: two 920 MHz antennas on the outside of the -X face (empty otherwise),
    # pointing +Y and -Y, so one points up out of the water whichever of those two sides the
    # floating nose cone lies on. They are staggered along the axis: each stands on its own
    # printed block on the opposite side of the axis and runs across the face, so it can be
    # about as long as the cone allows. Per unit: axis station z, direction along Y, block y
    # and z span (x from the face out to block_x); SMA jack on the block face (diameter,
    # length), antenna (diameter, length); a hole along X from the jack into the bay for the
    # cable. Sizes estimated.
    "ant_recovery": {"axis_x": -36.0, "block_x": -42.0, "hole": 6.5,
                     "sma": (8.0, 6.0), "whip": (10.0, 53.0),
                     "units": ({"z": 112.0, "dir": 1, "block_y": (-28.0, -16.0), "block_z": (104.0, 120.0)},
                               {"z": 132.0, "dir": -1, "block_y": (16.0, 28.0), "block_z": (124.0, 140.0)})},
    # GNSS modules on the cap (provisional): each sits on 1 mm of foam tape in a printed cup on
    # the cap top and is held down by a 1 mm printed lid screwed to two ears of the cup (M2);
    # GNSS passes through the plastic lid. (x, y) centre, module size (x, y, height), hole in
    # the cap under it for the cable. main: Matek M10Q-5883 (u-blox M10, patch on top, 20 x 20
    # x 12.4 from a retailer listing, not measured). backup: the active GNSS antenna of the Seeed
    # L76K module for XIAO; its size is not published, 18 x 18 x 6.5 assumed. The L76K board
    # itself was the gps_board placeholder in the bay.
    # v1.4 and later: no GNSS cups on the cap (v1.5: see qha and gps_qha)
    "gps_mounts": (),
    "gps_mount": {"clear": 0.3, "wall": 2.0, "foam": 1.0, "lid": 1.0, "ear": (6.0, 5.0),
                  "pilot": 1.6, "screw_hole": 2.2},
    # v1.5 GNSS: two active quadrifilar helical antennas (QHA, pre/post SAW + LNA), receivers on the
    # board stack (coax down through the cap). Placeholder size from the embedded Tallysman HC871E
    # (27.5 dia x 49.6, rounded up) for the main; the antennas to buy are not chosen. The cap has a
    # coax hole under each.
    # v1.8: both stand directly on the cap side by side (no mast, no seat); the backup is smaller
    # (22 dia placeholder, size not chosen). (x, y) centre, diameter, length.
    "qha": {"coax_hole": 5.0},
    # mount "side": on a printed shelf on the -X face (x from the face out to shelf_x, +-half_y,
    # shelf_thk below z0); coax through the shelf, then into the bay through a hole in the -X
    # wall at wall_hole_z. The backup is kept above the -X recovery antennas (block top z 140)
    # and below the station where the nose cone wall comes within 10 of it.
    "gps_qha": ({"name": "main", "pos": (0.0, -20.0), "dia": 28.0, "len": 50.0},
                {"name": "backup", "pos": (-40.0, 0.0), "dia": 18.0, "len": 35.0, "mount": "side",
                 "z0": 153.0, "shelf_x": -49.0, "half_y": 9.0, "shelf_thk": 5.0, "wall_hole_z": 144.0}),
    # removable top cap: plate on the wall tops, lip inside the walls, two screws into the Y walls
    # (v1.4: off centre, so the patch on the +Y half of the cap clears the +Y screw)
    "cap": {"thk": 4.0, "lip": 3.0, "lip_clear": 0.3, "screw_hole": 2.7, "screw_y": 38.0, "ant_hole": 6.5,
            "screws": ((17.0, 38.0), (-17.0, -38.0))},
    # mounting bosses on the -X, +Y and -Y faces (M3 self-tapping), rows are stations
    "boss": {"dia": 6.0, "hole": 2.5, "height": 3.0, "rows_z": (123.0, 163.0, 203.0),
             "y_face_x": (-12.5, 12.5),
             # -X face: (y, z) of each boss; v1.2 has nothing on the -X face
             "x_face": []},
    # zip-tie posts on the +Y and -Y faces: two 2.5 mm posts with a 4 mm gap, 8 mm tall
    "clip": {"post": 2.5, "gap": 4.0, "tall": 8.0, "out": 6.0, "x": 10.0, "rows_z": (128.0, 168.0, 208.0)},
    # backup GNSS receiver board placeholder (v1.2: Seeed L76K module for XIAO, size (x, y, z), "z", "x");
    # v1.4: removed, None
    "gps_board": None,
    # v1.2: no commercial altimeter, altimeter battery or switch
    "altimeter": None,
    "alt_batt": None,
    "alt_switch": None,
    # assumed nose cone: NOSE_v2 (shoulder bore 134 up to station 100) with its ogive stretched
    # along the axis by this many mm; used for the clearance report and by build_nose_assumed.py
    "nose_stretch": 60.0,
    # proposed nose cone (overrides nose_stretch for the clearance report, build_nose_assumed.py
    # and build_rocket.py when set): an LV-Haack (C = 1/3) cone from station 80 to the tip,
    # outer base radius as NOSE_v2, constant radial wall; the NOSE_v2 shoulder (r 70 / 67,
    # stations 0..100) is kept. Not from the structures team: a proposal for more room at the
    # GNSS antennas (docs/rf_antenna_layout.md).
    "nose_haack": {"C": 1.0 / 3.0, "len": 480.0, "base_r": 74.8, "wall": 4.8},
}

# NOSE_v1.SLDPRT inner surface of the ogive (station from the open end, inner radius), measured;
# NOSE_v2 has the same ogive. Stretched by PARAMS["nose_stretch"] in nose_profile().
OGIVE_V1 = [(80.01, 70.0), (100.0, 69.8), (115.0, 69.3), (135.0, 68.5), (155.0, 67.4), (170.0, 66.0),
            (190.0, 64.3), (205.0, 62.3), (225.0, 60.0), (240.0, 57.4), (260.0, 54.5), (280.0, 51.3),
            (295.0, 47.8), (315.0, 44.0), (330.0, 39.9), (350.0, 35.5), (370.0, 30.7), (385.0, 25.7),
            (405.0, 20.3), (425.0, 14.6), (440.0, 8.6), (460.0, 2.3), (465.0, 0.0)]


def interp(prof, z):
    for (z0, r0), (z1, r1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.0


def nose_profile(stretch):
    """Assumed nose cone inner surface (station, radius): NOSE_v2 shoulder bore r 67 up to
    station 100 (the shoulder reaches 20 mm into the cone), then the ogive stretched along the axis."""
    k = (385.0 + stretch) / 385.0
    cone = [(80.0 + (z - 80.0) * k, r) for z, r in OGIVE_V1]
    return [(0.0, 67.0), (100.0, 67.0), (100.01, interp(cone, 100.01))] + [(z, r) for z, r in cone if z > 100.01]



def haack_radius(x, length, base_r, c):
    """Haack series outer radius at distance x from the tip (C = 0: Von Karman, 1/3: LV-Haack)."""
    if x <= 0.0:
        return 0.0
    if x >= length:
        return base_r
    th = math.acos(1.0 - 2.0 * x / length)
    return base_r / math.sqrt(math.pi) * math.sqrt(th - math.sin(2.0 * th) / 2.0 + c * math.sin(th) ** 3)


def haack_outer(h, step=2.5):
    """Outer surface (station, radius) of the Haack cone, base at station 80, tip last."""
    n = int(h["len"] / step)
    return [(80.0 + i * step, haack_radius(h["len"] - i * step, h["len"], h["base_r"], h["C"])) for i in range(n)]         + [(80.0 + h["len"], 0.0)]


def haack_profile(h):
    """Inner surface (station, radius): NOSE_v2 shoulder bore r 67 up to station 100, then the
    Haack outer surface less the wall, ending where the inner radius reaches 0."""
    prof = [(0.0, 67.0), (100.0, 67.0)]
    for z, r in haack_outer(h):
        if z <= 100.0:
            continue
        if r - h["wall"] <= 0.0:
            break
        prof.append((z, r - h["wall"]))
    z0, r0 = prof[-1]
    z1 = z0 + 2.5  # close to zero inside the next step
    prof.append((z1, 0.0))
    return prof


# NOSE_v3 (structures team, mechanical/cad/nose_v3/), measured from the part files on 2026-12-16:
# (distance from the cone's open end toward the tip, radius). Outer = glass layer
# (NOSE_v3_玻纖層, 3.5 thick at the base); inner = the printed mold left inside it (NOSE_vx3_模具,
# 1.5 thick at the base). The cone is 500 long including the tip (NOSE_vx3_tip, 44.3); it has no
# shoulder, so NOSE_v2's shoulder (bore r 67 up to station 100) is kept for now and the cone's
# open end is put at station 80, where the NOSE_v2 cone started.
NOSE_V3_OUTER = [(0.0, 73.5), (13.2, 73.45), (26.5, 73.29), (39.7, 73.04), (52.9, 72.68), (66.1, 72.21),
                 (79.3, 71.65), (92.5, 70.98), (105.7, 70.21), (118.9, 69.35), (132.0, 68.38),
                 (145.1, 67.31), (158.2, 66.14), (171.3, 64.87), (184.4, 63.51), (197.4, 62.05),
                 (210.4, 60.49), (223.3, 58.84), (236.3, 57.09), (249.1, 55.25), (262.0, 53.32),
                 (274.8, 51.30), (287.6, 49.18), (300.3, 46.98), (313.0, 44.70), (325.7, 42.32),
                 (338.3, 39.86), (350.8, 37.32), (363.3, 34.69), (375.8, 31.98), (388.2, 29.20)]
NOSE_V3_INNER = [(0.0, 68.5), (10.0, 68.5), (20.8, 68.37), (31.3, 68.21), (41.7, 67.99), (52.1, 67.70),
                 (62.5, 67.35), (72.9, 66.93), (83.3, 66.46), (93.6, 65.91), (104.0, 65.31), (114.4, 64.64),
                 (124.7, 63.91), (135.0, 63.12), (145.3, 62.27), (155.6, 61.36), (165.9, 60.38),
                 (176.2, 59.35), (186.4, 58.25), (196.6, 57.10), (206.8, 55.89), (217.0, 54.62),
                 (227.1, 53.29), (237.3, 51.90), (247.4, 50.46), (257.4, 48.96), (267.5, 47.40),
                 (277.5, 45.79), (287.5, 44.13), (297.4, 42.41), (307.4, 40.64), (317.3, 38.82),
                 (327.1, 36.95), (337.0, 35.02), (346.8, 33.05), (356.5, 31.02), (366.3, 28.95),
                 (375.9, 26.83), (385.6, 24.66), (395.2, 22.44), (404.8, 20.18), (414.4, 17.87),
                 (423.9, 15.52), (433.4, 13.13), (442.8, 10.69), (452.2, 8.21), (455.7, 7.27), (455.71, 0.0)]
NOSE_V3_BASE = 80.0  # station of the cone's open end (see above)


def nose_v3_profile():
    """Inner surface (station, radius): NOSE_v2 shoulder bore r 67 up to station 100, then NOSE_v3."""
    cone = [(NOSE_V3_BASE + s, r) for s, r in NOSE_V3_INNER]
    return [(0.0, 67.0), (100.0, 67.0), (100.01, interp(cone, 100.01))] + [(z, r) for z, r in cone if z > 100.01]


def nose_name(p):
    """File stem of the nose cone used for checks, and a label for reports."""
    if p.get("nose_v3"):
        return "NOSE_v3", "NOSE_v3 (structures team)"
    h = p.get("nose_haack")
    if h:
        kind = "lvhaack" if abs(h["C"] - 1.0 / 3.0) < 1e-6 else ("vonkarman" if h["C"] == 0 else f"haack{h['C']:.2f}")
        return f"nose_{kind}_{h['len']:.0f}{p.get('nose_suffix', '')}", f"{kind} cone, length {h['len']:.0f}"
    return f"nose_assumed_v2_plus{p['nose_stretch']:.0f}", f"NOSE_v2 +{p['nose_stretch']:.0f} mm"


# v1.8 (revised): every antenna and antenna mount is taken out of the model for now; the last
# layout (docs/rf_antenna_layout.md) is kept here so it can be put back by restoring these keys.
ANTENNAS_REMOVED = {k: PARAMS[k] for k in ("ant_side", "ant_433", "ant_recovery", "gps_qha")}
PARAMS.update(ant_side=None, ant_433=None, ant_recovery=None, gps_qha=())

# v1.8 C1 antenna layout (docs/rf_antenna_layout.md): the v0.12 arrangement moved to v1.8 stations.
# Antenna sizes are placeholders; none of them is measured.
PARAMS.update(
    # (4) main GNSS QHA on the cap centre, RHCP, coax down through a hole under it
    gps_qha=({"name": "main", "pos": (0.0, 0.0), "dia": 29.0, "len": 58.0},),
    # (2) tracker LoRa soft antenna on the cap: SMA jack (dia, length) on the cap, whip above it
    cap_whips=({"name": "tracker", "pos": (0.0, 24.0), "dia": 6.0, "len": 80.0, "sma": (8.0, 10.0)},),
    # whips hanging from a printed bracket on a side face; feed_z = bracket underside = top of
    # the antenna (the SMA jack sits in the bracket hole); bracket thk along z, half width,
    # reach from the face, SMA hole
    side_whips=(
        # (1) 433 MHz backup: loaded antenna <= 115 so its end stays above z 95 (board stack top z 84)
        {"name": "433", "face": "-X", "pos": (-38.0, 0.0), "dia": 10.0, "len": 115.0, "feed_z": 210.0,
         "bracket": {"thk": 8.0, "half": 6.0, "out": 14.0, "hole": 6.5}},
        # (3) 923 MHz main telemetry
        {"name": "920", "face": "-Y", "pos": (-2.0, -45.0), "dia": 6.0, "len": 80.0, "feed_z": 182.0,
         "bracket": {"thk": 8.0, "half": 5.0, "out": 10.0, "hole": 6.5}}),
    # (6) 923 MHz recovery helical standing out of the +Y face (v0.12 sizes): (x, z) of its axis,
    # round pad (dia, thk) for the jack nut, hole through pad and wall, SMA jack, helical (dia, len);
    # the v0.12 helical (18 long) would reach 1.1 mm into the LV-Haack wall here, so 14 (about 3 clear)
    radial_helical={"pos": (-2.0, 112.0), "pad": (12.0, 2.0), "hole": 6.5, "sma": (8.0, 6.0), "whip": (10.0, 14.0)},
    # (5) backup GNSS (L76K board with its patch facing +Y), v0.12 placeholder (x, y, z) on the
    # +Y face bosses; the zip-tie posts of the rows behind it are left out
    gnss_side={"size": (30.0, 8.0, 45.0), "z": 155.0, "x": 0.0, "skip_clip_rows": (168.0,)},
)
PARAMS["cap"] = dict(PARAMS["cap"], screws=None)  # cap screws back at (0, +-38)

# v1.9 structure (review of 2026-12-12, decisions S1, S2, S3, S4, X2, X4): sizes are first
# estimates, nothing here is a strength check.
# - Bulkhead: one 6061-T6 plate (10 thick) instead of the printed plate + load plate; six M4
#   radial screws 60 deg apart tapped into its rim at nose cone station 92 (12 = 3 d above the
#   cone base, was 7.5); O-ring groove below the screws; blind tapped holes for the rods and the
#   spine foot; six pockets from below; a 1 mm G10 heat shield under it; the harness hole potted.
# - Recovery attachment: M10 eyebolt screwed into the plate (collar under a washer, G10 shield
#   between) and locked by a thin M10 nut on top: a full-height nut would reach the cells, which
#   stand 8 above the plate. The tether eye cast into the plate is gone (one quick link on the eyebolt).
# - Board stack: a printed horseshoe frame on the top board, clamped by the rod nuts and closed
#   around the battery channel (no clearance), so the rods and the spine brace each other.
# - Cells: 4 mm contact space below, a printed pad with a lead slot fills the 10 mm above.
# - Equipment bay: a printed centering ring at its top against the nose cone wall; a printed
#   cradle (two U bands with snap lips at +X and a floor pad) holds the tracker.
# - Nose cone: four vent holes (static ports) at station 135.
# Everything above the bulkhead moves 7 mm down in the bay (-9 thinner plate, +2 contact space)
# while the bulkhead moves 5 mm up in the cone; antennas keep their places on the bay.
if VERSION == "v1_9":
    D = -7.0
    PARAMS.update(
        plates=None,
        metal_bulkhead={"thk": 10.0, "blind": 5.0, "rod_hole": 3.0, "foot_hole": 4.0,
                        "groove": {"z": (1.2, 4.4), "depth": 2.0},
                        "screws": {"count": 6, "z": 7.0, "dia": 4.0, "depth": 9.0, "len": 15.9, "head": (7.0, 2.5)},
                        "pockets": {"r": (18.0, 48.0), "half_deg": 20.0, "depth": 4.0, "at": (30, 90, 150, 210, 270, 330)},
                        "shield": {"dia": 128.0, "thk": 1.0},
                        "oring": {"r": (64.75, 67.0), "z": (1.55, 4.05)}},
        bulkhead_thk=10.0, mount_station=85.0, eye=None,
        # DIN 580 M10 placeholder: ring centre-line radius, threaded into the plate; washer
        # (dia, thk, hole) under the collar; thin lock nut (DIN 439 M10, 17 x 5) on top
        eyebolt={"rod": 10.0, "ring_r": 17.5, "hole": 10.0, "nut": (17.0, 5.0), "nut_hole": 10.5,
                 "washer": (24.0, 2.0, 10.5), "stick_out": 2.0},
        cell_gap=4.0,
        bay_z=(93.0, 219.0), window_z=(97.0, 211.0),
        cover=dict(PARAMS["cover"], rows_z=(27.5, 67.7, 85.5)),
        boss=dict(PARAMS["boss"], rows_z=tuple(z + D for z in PARAMS["boss"]["rows_z"])),
        clip=dict(PARAMS["clip"], rows_z=tuple(z + D for z in PARAMS["clip"]["rows_z"])),
        tracker=dict(PARAMS["tracker"], z=PARAMS["tracker"]["z"] + D),
        side_whips=tuple(dict(wp, feed_z=wp["feed_z"] + D) for wp in PARAMS["side_whips"]),
        radial_helical=dict(PARAMS["radial_helical"], pos=(PARAMS["radial_helical"]["pos"][0],
                                                           PARAMS["radial_helical"]["pos"][1] + D)),
        gnss_side=dict(PARAMS["gnss_side"], z=PARAMS["gnss_side"]["z"] + D,
                       skip_clip_rows=tuple(z + D for z in PARAMS["gnss_side"]["skip_clip_rows"])),
        stack_frame={"thk": 4.0, "dia": 116.0, "lighten": ((0.0, 40.0), (0.0, -40.0), (-40.0, 0.0)), "lighten_dia": 22.0},
        cell_pad={"slot_half": 8.0},
        tracker_cradle={"bands": (115.0, 185.0), "band_h": 12.0, "pad": 4.0, "lip": 3.0},
        centering_ring={"thk": 6.0, "z_top": 217.0, "gap": 0.5},
        vents={"station": 135.0, "dia": 4.8},  # four, at 0 / 90 / 180 / 270 deg
        # 2026-12-16: the structures team's NOSE_v3 replaces the proposed LV-Haack cone; the screw
        # and vent holes are cut into it by build_nose_v3.py
        nose_v3=True,
    )
    # screw length: from the bottom of its tapped hole to the cone's outer surface at its station
    _sc = PARAMS["metal_bulkhead"]["screws"]
    _st = PARAMS["mount_station"] + _sc["z"] - NOSE_V3_BASE  # above the cone's open end
    _sc["len"] = round(interp(NOSE_V3_OUTER, _st) - (PARAMS["bulkhead_dia"] / 2 - _sc["depth"]), 2)

PARAMS["nose_profile"] = (nose_v3_profile() if PARAMS.get("nose_v3")
                          else haack_profile(PARAMS["nose_haack"]) if PARAMS.get("nose_haack")
                          else nose_profile(PARAMS["nose_stretch"]))

MM = 1e-3
TOL = 0.02  # mm, for matching edge end points
COLORS = {  # r, g, b, transparency
    "bulkhead": (0.75, 0.76, 0.78, 0.0),
    "pcb": (0.05, 0.45, 0.2, 0.0),
    "spacer": (0.85, 0.7, 0.3, 0.0),
    "steel": (0.6, 0.62, 0.65, 0.0),
    "conn": (0.08, 0.08, 0.08, 0.0),
    "spine": (0.36, 0.37, 0.4, 0.0),
    "cell": (0.15, 0.4, 0.85, 0.0),
    "cover": (0.85, 0.45, 0.1, 0.35),
    "alu": (0.82, 0.84, 0.88, 0.0),
    "g10": (0.78, 0.74, 0.42, 0.0),
    "print": (0.95, 0.55, 0.15, 0.0),
}


# ------------------------------------------------------------------ helpers
def noarg(obj, name):
    """Late-bound COM exposes some zero-argument methods as properties."""
    value = getattr(obj, name)
    if value is None or isinstance(value, win32com.client.CDispatch):
        return value  # already the returned COM object
    return value() if callable(value) else value


def find_template(pattern: str) -> str:
    roots = [
        r"C:\ProgramData\SolidWorks\SOLIDWORKS *\templates",
        r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS *\templates",
    ]
    for root in roots:
        hits = sorted(glob.glob(os.path.join(root, "**", pattern), recursive=True))
        if hits:
            return hits[0]
    raise SystemExit(f"no SOLIDWORKS template matching {pattern!r}; pass it explicitly")


def ref_planes(model):
    """Return the default planes in creation order: front (XY), top, right."""
    planes = []
    feat = noarg(model, "FirstFeature")
    while feat is not None and len(planes) < 3:
        if noarg(feat, "GetTypeName2") == "RefPlane":
            planes.append(feat)
        feat = noarg(feat, "GetNextFeature")
    return planes


def start_sketch(model, plane_index=0):
    model.ClearSelection2(True)
    ref_planes(model)[plane_index].Select2(False, 0)
    sm = model.SketchManager
    sm.InsertSketch(True)
    sm.AddToDB = True  # no snapping / inference while adding entities
    return sm


def extrude(model, depth_mm, offset_mm=0.0):
    """Blind boss toward +Z, optionally starting offset_mm above the plane."""
    start = 3 if offset_mm else 0  # swStartOffset / swStartSketchPlane
    feat = model.FeatureManager.FeatureExtrusion2(
        True, False, False, 0, 0, depth_mm * MM, 0.0, False, False, False, False,
        0.0, 0.0, False, False, False, False, True, True, True,
        start, offset_mm * MM, False)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("extrusion failed")
    return feat


def side_boss(model, plane_index, sketch, depth_mm, offset_mm, negative):
    """Boss standing on a face parallel to the Top plane (index 1, faces at
    y = +-offset) or the Right plane (index 2, faces at x = +-offset).

    Sketch mapping measured on this SOLIDWORKS: Top plane (x, y) -> model
    (X, -Z), extrudes along +Y; Right plane (x, y) -> model (-Z, Y), extrudes
    along +X. `negative` flips both the start offset and the direction, which
    puts the boss on the -Y / -X face.
    """
    sm = start_sketch(model, plane_index)
    sketch(sm)
    feat = model.FeatureManager.FeatureExtrusion2(
        True, False, negative, 0, 0, depth_mm * MM, 0.0, False, False, False, False,
        0.0, 0.0, False, False, False, False, True, True, True, 3, offset_mm * MM, negative)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("side boss failed")
    return feat


def cut(model, depth_mm, offset_mm):
    """Blind cut toward +Z starting offset_mm above the sketch plane.

    The third argument (Dir) must be True: a cut runs toward -Z by default,
    the opposite of a boss.
    """
    feat = model.FeatureManager.FeatureCut3(
        True, False, True, 0, 0, depth_mm * MM, 0.0, False, False, False, False,
        0.0, 0.0, False, False, False, False, False, True, True, True, True, False,
        3, offset_mm * MM, False)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("cut failed")
    return feat


def edge_ends(model):
    """Yield (edge, start, end) with end points in mm; skips closed edges."""
    for body in model.GetBodies2(0, False):
        for edge in body.GetEdges():
            v0, v1 = noarg(edge, "GetStartVertex"), noarg(edge, "GetEndVertex")
            if v0 is None or v1 is None:
                continue
            yield (edge, [v / MM for v in noarg(v0, "GetPoint")],
                   [v / MM for v in noarg(v1, "GetPoint")])


def fillet(model, radius_mm, pred, label):
    """Constant radius fillet on every edge whose two end points satisfy pred."""
    model.ClearSelection2(True)
    sel = noarg(model.SelectionManager, "CreateSelectData")
    sel.Mark = 1
    count = 0
    for edge, p0, p1 in edge_ends(model):
        if pred(p0, p1):
            edge.Select4(True, sel)
            count += 1
    if count == 0:
        raise RuntimeError(f"fillet '{label}': no edge matched")
    empty = lambda: VARIANT(pythoncom.VT_EMPTY, None)  # noqa: E731
    feat = model.FeatureManager.FeatureFillet3(
        195, radius_mm * MM, 0.0, 0.0, 0, 0, 0, empty(), empty(), empty(), empty(), empty())
    model.ClearSelection2(True)
    if feat is None:
        raise RuntimeError(f"fillet '{label}' failed on {count} edge(s)")
    print(f"    fillet {label}: R{radius_mm:g} on {count} edge(s)")
    return feat


def near(a, b):
    return abs(a - b) < TOL


def vertical_at(points):
    """Predicate: a vertical edge standing on one of the given (x, y) points."""
    def pred(p0, p1):
        return (near(p0[0], p1[0]) and near(p0[1], p1[1]) and not near(p0[2], p1[2])
                and any(near(p0[0], x) and near(p0[1], y) for x, y in points))
    return pred


def loop_at(z_part, on_outline):
    """Predicate: an edge lying at height z_part with both ends on an outline."""
    def pred(p0, p1):
        return (near(p0[2], z_part) and near(p1[2], z_part)
                and on_outline(p0[0], p0[1]) and on_outline(p1[0], p1[1]))
    return pred


def on_box(hx, hy):
    """Outline test for a rounded box of half size hx by hy centred on the axis."""
    def test(x, y):
        return ((near(abs(x), hx) and abs(y) <= hy + TOL)
                or (near(abs(y), hy) and abs(x) <= hx + TOL))
    return test


def circle(sm, x, y, dia):
    sm.CreateCircleByRadius(x * MM, y * MM, 0.0, dia / 2 * MM)


def polygon(sm, pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        sm.CreateLine(x0 * MM, y0 * MM, 0.0, x1 * MM, y1 * MM, 0.0)


def rect(sm, x0, y0, x1, y1):
    polygon(sm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def rounded_rect(sm, hx, hy, r):
    """Rounded rectangle of half size hx by hy centred on the origin."""
    corners = [  # centre, arc start, arc end (counter-clockwise)
        ((hx - r, -hy + r), (hx - r, -hy), (hx, -hy + r)),
        ((hx - r, hy - r), (hx, hy - r), (hx - r, hy)),
        ((-hx + r, hy - r), (-hx + r, hy), (-hx, hy - r)),
        ((-hx + r, -hy + r), (-hx, -hy + r), (-hx + r, -hy)),
    ]
    for i, (c, a, b) in enumerate(corners):
        sm.CreateArc(c[0] * MM, c[1] * MM, 0.0, a[0] * MM, a[1] * MM, 0.0, b[0] * MM, b[1] * MM, 0.0, 1)
        nxt = corners[(i + 1) % 4][1]
        sm.CreateLine(b[0] * MM, b[1] * MM, 0.0, nxt[0] * MM, nxt[1] * MM, 0.0)


def polar(pcd, angles):
    return [(pcd / 2 * math.cos(math.radians(a)), pcd / 2 * math.sin(math.radians(a))) for a in angles]


def set_color(model, key):
    r, g, b, transparency = COLORS[key]
    try:
        model.MaterialPropertyValues = VARIANT(
            pythoncom.VT_ARRAY | pythoncom.VT_R8,
            [r, g, b, 1.0, 1.0, 0.3, 0.3, transparency, 0.0])
    except Exception as exc:  # appearance only
        print("  note: could not set colour:", exc)


def save(model, path):
    noarg(model, "EditRebuild3")
    err = model.SaveAs3(path, 0, 1)
    if err:
        raise RuntimeError(f"SaveAs3 failed ({err}) for {path}")


def box_mm(model):
    return [round(v / MM, 2) for v in model.GetPartBox(True)]


# ----------------------------------------------------------------- geometry
def cap_screws(p):
    """(x, y) of the cap screws (into the Y wall tops)."""
    cap = p["cap"]
    return cap.get("screws") or ((0.0, cap["screw_y"]), (0.0, -cap["screw_y"]))


def spine_dims(p):
    cx0, cx1 = p["cavity_x"]
    wall = p["spine_wall"]
    return {
        "x_back": cx0 - wall,  # outer face of the back wall
        "x_front": cx1,  # open face
        "half_y": p["cavity_half_y"] + wall,  # outer face of the side walls
    }


# -------------------------------------------------------------------- parts
def build_disc(sw, tpl, path, dia, thk, holes, color):
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    circle(sm, 0, 0, dia)
    for add in holes:
        add(sm)
    extrude(model, thk)
    set_color(model, color)
    save(model, path)
    return model


def sector(sm, r0, r1, a0, a1, n=8):
    """Annular sector from angle a0 to a1 (degrees), arcs approximated by n chords."""
    angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    pts = [(r1 * math.cos(a), r1 * math.sin(a)) for a in angs]
    pts += [(r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(angs)]
    polygon(sm, pts)


def nose_lock_offset(p):
    """Nose cone station of the bulkhead bottom face (v0.12: above the twist-lock lugs)."""
    if p.get("mount_station") is not None:
        return p["mount_station"]
    return p["nose_lock"]["lug_thk"] + p["nose_lock"]["gap_z"]


def build_bulkhead(sw, tpl, path, p, holes):
    """Aluminium bulkhead: round plate, with twist-lock tabs on the rim if PARAMS has them."""
    tab = p["bulkhead_tab"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    circle(sm, 0, 0, p["bulkhead_dia"])
    for add in holes:
        add(sm)
    extrude(model, p["bulkhead_thk"])
    if tab:
        step = 360.0 / tab["count"]
        sm = start_sketch(model)
        for k in range(tab["count"]):
            sector(sm, p["bulkhead_dia"] / 2 - 0.5, tab["r"], tab["span"][0] + k * step, tab["span"][1] + k * step)
        extrude(model, p["bulkhead_thk"])
    # tether eye under the plate, merged into the same body: two short legs, then a half torus
    eye = p["eye"]
    sm = start_sketch(model)
    circle(sm, 0, eye["radius"], eye["rod"])
    circle(sm, 0, -eye["radius"], eye["rod"])
    feat = model.FeatureManager.FeatureExtrusion2(  # toward -Z, from the plate's bottom face
        True, False, True, 0, 0, eye["straight"] * MM, 0.0, False, False, False, False,
        0.0, 0.0, False, False, False, False, True, True, True, 0, 0.0, False)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("tether eye legs failed")
    # Top plane sketch (x, y) -> model (X, -Z): the bar section at the bottom of the bend,
    # revolved 90 degrees each way about a line parallel to X through the bend centre
    sm = start_sketch(model, 1)
    circle(sm, 0, eye["straight"] + eye["radius"], eye["rod"])
    sm.CreateCenterLine(-0.02, eye["straight"] * MM, 0.0, 0.02, eye["straight"] * MM, 0.0)
    feat = model.FeatureManager.FeatureRevolve2(
        False, True, False, False, False, False, 0, 0, math.pi / 2, math.pi / 2, False, False, 0.0, 0.0,
        0, 0.0, 0.0, True, True, True)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("tether eye bend failed")
    bodies = model.GetBodies2(0, False)
    want_zmin = -(eye["straight"] + eye["radius"] + eye["rod"] / 2)
    if len(bodies) != 1 or abs(box_mm(model)[2] - want_zmin) > 0.05:
        raise RuntimeError(f"tether eye is wrong: {len(bodies)} bodies, box {box_mm(model)}")
    set_color(model, "bulkhead")
    save(model, path)
    return model


def build_nose_lock(sw, tpl, path, p):
    """Features printed inside the nose cone shoulder, in nose cone coordinates:
    seat ring, lugs and rotation stops (separate bodies joined by the nose wall)."""
    nl, count = p["nose_lock"], p["bulkhead_tab"]["count"]
    step = 360.0 / count
    z_tab = nose_lock_offset(p)
    z_seat = z_tab + p["bulkhead_thk"] + nl["gasket_thk"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)  # seat ring
    circle(sm, 0, 0, 2 * nl["wall_r"])
    circle(sm, 0, 0, 2 * nl["seat_r"])
    extrude(model, nl["seat_thk"], z_seat)
    sm = start_sketch(model)  # lugs
    for k in range(count):
        sector(sm, nl["lug_r"], nl["wall_r"], nl["lug_span"][0] + k * step, nl["lug_span"][1] + k * step)
    extrude(model, nl["lug_thk"])
    sm = start_sketch(model)  # rotation stops on top of the lugs, at the level of the tabs
    for k in range(count):
        sector(sm, nl["lug_r"], nl["wall_r"], nl["stop_span"][0] + k * step, nl["stop_span"][1] + k * step, 4)
    extrude(model, z_tab + p["bulkhead_thk"] - nl["lug_thk"], nl["lug_thk"])
    set_color(model, "cover")
    save(model, path)
    return model


def build_nose_keys(sw, tpl, path, p):
    """Two anti-rotation keys that drop into gaps between the lugs after the turn."""
    nl = p["nose_lock"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    for a in nl["key_at"]:
        sector(sm, nl["key_r"][0], nl["key_r"][1], nl["key_span"][0] + a, nl["key_span"][1] + a)
    extrude(model, p["bulkhead_thk"], nose_lock_offset(p))
    set_color(model, "steel")
    save(model, path)
    return model


def build_printed_plate(sw, tpl, path, p, holes):
    """v1.2 base plate (3D printed): disc with the rod, foot and centre holes and radial
    heat-set insert holes in the rim for the screws through the nose cone wall."""
    pl, sc = p["plates"], p["plates"]["screws"]
    r = p["bulkhead_dia"] / 2
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    circle(sm, 0, 0, p["bulkhead_dia"])
    for add in holes:
        add(sm)
    extrude(model, pl["printed_thk"])
    for a in sc["angles"]:  # Top plane: (x, y) -> (X, -Z), normal +Y; Right plane: (x, y) -> (-Z, Y), normal +X
        a = a % 360
        if a in (90, 270):
            off = r - sc["insert_depth"] if a == 90 else -r
            side_cut(model, 1, lambda sm: circle(sm, 0.0, -sc["z"], sc["insert_dia"]), sc["insert_depth"], off)
        elif a in (0, 180):
            off = r - sc["insert_depth"] if a == 0 else -r
            side_cut(model, 2, lambda sm: circle(sm, -sc["z"], 0.0, sc["insert_dia"]), sc["insert_depth"], off)
        else:
            raise ValueError("screw angles must be multiples of 90 degrees")
    set_color(model, "cover")
    save(model, path)
    return model


def below_plate(p):
    """v1.9: G10 shield and eyebolt washer under the bulkhead (the eyebolt ring hangs below them)."""
    mb = p.get("metal_bulkhead")
    return mb["shield"]["thk"] + p["eyebolt"]["washer"][1] if mb else 0.0


def build_eyebolt(sw, tpl, path, p):
    """M8 eyebolt placeholder: ring in the XZ plane centred on the origin, shank up along +Z."""
    eb = p["eyebolt"]
    shank = p["bulkhead_thk"] + eb["nut"][1] + eb["stick_out"] + eb["rod"] / 2 + below_plate(p)
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)  # Front plane: tube section at (ring_r, 0), revolved about the Y axis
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
    set_color(model, "steel")
    save(model, path)
    return model


def place_radial(sw, asm, path, angle_deg, r_mm, z_mm):
    """Insert a part built along +Z so that it points outward along angle_deg (from +X toward
    +Y), its z = 0 end at radius r_mm and station z_mm."""
    comp = place(sw, asm, path, 0.0)
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)
    math_util = noarg(sw, "GetMathUtility")
    math_util._FlagAsMethod("CreateTransform")
    comp.Select2(False, 0)
    noarg(asm, "UnfixComponent")
    comp.Transform2 = math_util.CreateTransform(VARIANT(  # rows: where the part's x, y, z axes go
        pythoncom.VT_ARRAY | pythoncom.VT_R8,
        [0, 0, 1, dy, -dx, 0, dx, dy, 0, dx * r_mm * MM, dy * r_mm * MM, z_mm * MM, 1, 0, 0, 0]))
    comp.Select2(False, 0)
    noarg(asm, "FixComponent")
    asm.ClearSelection2(True)
    return comp


def build_ring(sw, tpl, path, r_in, r_out, thk, z, color):
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    circle(sm, 0, 0, 2 * r_out)
    circle(sm, 0, 0, 2 * r_in)
    extrude(model, thk, z)
    set_color(model, color)
    save(model, path)
    return model


def side_cut(model, plane_index, sketch, depth_mm, offset_mm):
    """Blind cut through a side wall: sketch on a default plane, start offset_mm along its
    normal, cut depth_mm further along the normal (+Y for the Top plane, +X for the Right)."""
    sm = start_sketch(model, plane_index)
    sketch(sm)
    feat = model.FeatureManager.FeatureCut3(
        True, False, True, 0, 0, depth_mm * MM, 0.0, False, False, False, False,
        0.0, 0.0, False, False, False, False, False, True, True, True, True, False,
        3, abs(offset_mm) * MM, offset_mm < 0)  # a negative offset starts on the -normal side
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("side cut failed")
    return feat


def place_along_y(sw, asm, path, x_mm, y_mm, z_mm, sign=1):
    """Insert a part built along +Z so that it runs along +Y (sign -1: along -Y) from y_mm,
    centred on (x_mm, z_mm). The rotation convention of Transform2 is checked against the
    component box."""
    comp = place(sw, asm, path, 0.0)
    math_util = noarg(sw, "GetMathUtility")
    math_util._FlagAsMethod("CreateTransform")
    for rot in ([1, 0, 0, 0, 0, 1, 0, -1, 0], [1, 0, 0, 0, 0, -1, 0, 1, 0]):
        comp.Select2(False, 0)
        noarg(asm, "UnfixComponent")
        comp.Transform2 = math_util.CreateTransform(VARIANT(
            pythoncom.VT_ARRAY | pythoncom.VT_R8, rot + [x_mm * MM, y_mm * MM, z_mm * MM, 1, 0, 0, 0]))
        comp.Select2(False, 0)
        noarg(asm, "FixComponent")
        asm.ClearSelection2(True)
        box = comp.GetBox(False, False)
        if sign > 0 and abs(box[1] / MM - y_mm) < 0.05 and box[4] / MM > y_mm + 0.05:
            return comp
        if sign < 0 and abs(box[4] / MM - y_mm) < 0.05 and box[1] / MM < y_mm - 0.05:
            return comp
    raise RuntimeError(f"could not orient {path} along {'+' if sign > 0 else '-'}Y")


def add_axis(model):
    """Reference axis along Z (intersection of the Top and Right planes); returns its name."""
    planes = ref_planes(model)
    model.ClearSelection2(True)
    planes[1].Select2(False, 0)
    planes[2].Select2(True, 0)
    model.InsertAxis2(True)
    model.ClearSelection2(True)
    name = None
    feat = noarg(model, "FirstFeature")
    while feat is not None:
        if noarg(feat, "GetTypeName2") == "RefAxis":
            name = feat.Name
        feat = noarg(feat, "GetNextFeature")
    if name is None:
        raise RuntimeError("reference axis was not created")
    return name


def build_block(sw, tpl, path, size_x, size_y, height, color):
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    rect(sm, -size_x / 2, -size_y / 2, size_x / 2, size_y / 2)
    extrude(model, height)
    set_color(model, color)
    save(model, path)
    return model


def build_pcb(sw, tpl, path, p):
    """Horseshoe board: disc with a slot from behind the spine to the +X edge."""
    s = spine_dims(p)
    c = p["slot_clear"]
    r = p["pcb_dia"] / 2
    half = s["half_y"] + c
    x_in = s["x_back"] - c
    x_edge = math.sqrt(r * r - half * half)
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    sm.CreateArc(0.0, 0.0, 0.0, x_edge * MM, half * MM, 0.0, x_edge * MM, -half * MM, 0.0, 1)
    sm.CreateLine(x_edge * MM, -half * MM, 0.0, x_in * MM, -half * MM, 0.0)
    sm.CreateLine(x_in * MM, -half * MM, 0.0, x_in * MM, half * MM, 0.0)
    sm.CreateLine(x_in * MM, half * MM, 0.0, x_edge * MM, half * MM, 0.0)
    for x, y in polar(p["rod_pcd"], p["rod_angles"]):
        circle(sm, x, y, p["rod_hole"])
    extrude(model, p["pcb_thk"])
    print("  pcb_outline")
    fillet(model, p["slot_corner_r"], vertical_at([(x_in, half), (x_in, -half)]), "slot corners")
    fillet(model, p["tip_r"], vertical_at([(x_edge, half), (x_edge, -half)]), "horseshoe tips")
    set_color(model, "pcb")
    save(model, path)
    return model


def build_spine(sw, tpl, path, p, tiers):
    """Spine: foot, battery channel, two filleted equipment bays.

    Part origin sits on the bulkhead top face; stations in PARAMS and tiers
    are measured from the nose cone base, hence the `- base` everywhere.
    """
    s = spine_dims(p)
    base = p["bulkhead_thk"]
    cx0, cx1 = p["cavity_x"]
    hy_in, hy_out = p["cavity_half_y"], s["half_y"]
    xb, xf = s["x_back"], s["x_front"]
    cap = p["cell_gap"] + 1.0  # air above a cell tier before its floor
    channel_top = tiers[-1][1] + cap + p["floor_thk"]
    if p.get("lead_space"):  # no floor of its own: the bay floor closes the channel
        channel_top = p["bay_z"][0]
        if abs(tiers[-1][1] + p["lead_space"] - channel_top) > 0.01:
            raise ValueError("bay_z[0] must equal the cell top plus lead_space")
    w = p["bay_wall"]
    (bz0, bz1), (bx, by), br = p["bay_z"], p["bay_half"], p["bay_corner_r"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    print("  spine")

    sm = start_sketch(model)  # battery channel walls, up to the cap of the top tier
    polygon(sm, [(xb, -hy_out), (xf, -hy_out), (xf, -hy_in), (cx0, -hy_in),
                 (cx0, hy_in), (xf, hy_in), (xf, hy_out), (xb, hy_out)])
    extrude(model, max(channel_top, bz0 + w) - base)  # v1.1: the single tier ends below the bay floor
    fillet(model, p["spine_corner_r"], vertical_at([(xb, hy_out), (xb, -hy_out)]), "channel back corners")

    sm = start_sketch(model)  # foot
    rect(sm, p["foot_x"][0], -p["foot_half_y"], p["foot_x"][1], p["foot_half_y"])
    for x, y in p["foot_holes"]:
        circle(sm, x, y, p["foot_hole"])
    if p.get("eyebolt"):  # clearance for the eyebolt nut on the load plate
        circle(sm, 0, 0, p["eyebolt"]["nut"][0] + 3.0)
    extrude(model, p["foot_thk"])

    for _, z_top in ([] if p.get("lead_space") else tiers):  # floor above each cell tier
        sm = start_sketch(model)
        rect(sm, cx0 - 0.5, -hy_in - 0.5, cx1, hy_in + 0.5)
        extrude(model, p["floor_thk"], z_top + cap - base)

    sm = start_sketch(model)  # bay floor
    rounded_rect(sm, bx, by, br)
    extrude(model, w, bz0 - base)
    sm = start_sketch(model)  # bay walls
    rounded_rect(sm, bx, by, br)
    rounded_rect(sm, bx - w, by - w, br - w)
    extrude(model, bz1 - bz0 - 2 * w, bz0 + w - base)

    def on_channel(x, y):  # outer faces of the channel: back and both sides
        return ((near(abs(y), hy_out) and xb - TOL <= x <= xf + TOL)
                or (near(x, xb) and abs(y) <= hy_out + TOL))

    fillet(model, p["neck_fillet"], loop_at(bz0 - base, on_channel), "channel into bay floor")
    fillet(model, p["bay_bottom_fillet"], loop_at(bz0 - base, on_box(bx, by)), "bay bottom edge")

    cv = p["cover"]
    if channel_top > bz0:  # cells reach into the bay (v0.12): reopen the channel and pass the cover
        z0, z1 = tiers[-1][0] - p["cell_gap"], tiers[-1][1] + cap
        sm = start_sketch(model)
        rect(sm, cx0, -hy_in, bx + 5.0, hy_in)
        cut(model, z1 - z0, z0 - base)
        sm = start_sketch(model)
        rect(sm, xf, -hy_out - cv["floor_clear"], bx + 5.0, hy_out + cv["floor_clear"])
        cut(model, w + 1.5, bz0 - 1.0 - base)
    # one opening in the +X wall: cell access below, tracker access above
    wz0, wz1 = p["window_z"]
    sm = start_sketch(model)
    rect(sm, bx - w - 2.0, -p["window_half_y"], bx + 5.0, p["window_half_y"])
    cut(model, wz1 - wz0, wz0 - base)
    # cap screw holes down into the +Y / -Y wall tops
    cap = p["cap"]
    wall_top = bz1 - cap["thk"]
    sm = start_sketch(model)
    for x, y in cap_screws(p):
        circle(sm, x, y, cap["screw_hole"] - 0.4)  # pilot for a self-tapping screw
    cut(model, 8.0, wall_top - 8.0 - base)

    # mounting bosses: +Y and -Y faces (Top plane: sketch y = -(z - base)), -X face (Right plane: sketch x = -(z - base))
    bo = p["boss"]
    for negative in (False, True):
        def bosses_y(sm, negative=negative):
            for x in bo["y_face_x"]:
                for z in bo["rows_z"]:
                    circle(sm, x, -(z - base), bo["dia"])
                    circle(sm, x, -(z - base), bo["hole"])
        side_boss(model, 1, bosses_y, bo["height"], by, negative)
    def bosses_x(sm):
        for y, z in bo["x_face"]:
            circle(sm, -(z - base), y, bo["dia"])
            circle(sm, -(z - base), y, bo["hole"])
    if bo["x_face"]:
        side_boss(model, 2, bosses_x, bo["height"], bx, True)

    # cover screw lugs on the outside of the channel walls (Right plane, extruded along +X)
    def lugs(sm):
        for z in cv["rows_z"]:
            for sign in (1, -1):
                y0, y1 = sorted((sign * (hy_out - 0.5), sign * (hy_out + cv["lug_out"])))
                rect(sm, -(z + cv["lug_tall"] / 2 - base), y0, -(z - cv["lug_tall"] / 2 - base), y1)
                circle(sm, -(z - base), sign * (hy_out + cv["lug_out"] / 2), cv["pilot"])
    side_boss(model, 2, lugs, cv["lug_len"], xf - cv["lug_len"], False)

    # bracket for the side-mounted 920 MHz antenna on the -Y face, with a vertical hole for the SMA jack
    a9 = p["ant_side"]
    if a9:
        mz0, mz1 = a9["mount"]["z"]
        mx, mh = a9["pos"][0], a9["mount"]["half_x"]
        side_boss(model, 1, lambda sm: rect(sm, mx - mh, -(mz0 - base), mx + mh, -(mz1 - base)),
                  a9["mount"]["out"], by, True)
        sm = start_sketch(model)
        circle(sm, *a9["pos"], a9["mount"]["hole"])
        cut(model, mz1 - mz0 + 2.0, mz0 - 1.0 - base)

    # C1: brackets for the hanging whips on the -X and -Y faces, each with a vertical SMA hole
    for wp in p.get("side_whips", ()):
        bk, (px, py) = wp["bracket"], wp["pos"]
        mz0, mz1 = wp["feed_z"], wp["feed_z"] + bk["thk"]
        if wp["face"] == "-Y":  # Top plane: (x, y) -> (X, -Z)
            side_boss(model, 1, lambda sm: rect(sm, px - bk["half"], -(mz0 - base), px + bk["half"], -(mz1 - base)),
                      bk["out"], by, True)
        else:  # -X, Right plane: (x, y) -> (-Z, Y)
            side_boss(model, 2, lambda sm: rect(sm, -(mz1 - base), py - bk["half"], -(mz0 - base), py + bk["half"]),
                      bk["out"], bx, True)
        sm = start_sketch(model)
        circle(sm, px, py, bk["hole"])
        cut(model, bk["thk"] + 2.0, mz0 - 1.0 - base)

    # C1: recovery helical on the +Y face: round pad for the SMA jack nut, hole through pad and wall
    rh = p.get("radial_helical")
    if rh:
        hx_, hz_ = rh["pos"]
        side_boss(model, 1, lambda sm: circle(sm, hx_, -(hz_ - base), rh["pad"][0]), rh["pad"][1], by, False)
        side_cut(model, 1, lambda sm: circle(sm, hx_, -(hz_ - base), rh["hole"]), w + rh["pad"][1] + 2.0, by - w - 1.0)

    # recovery antenna on the +Y face: a round pad for the SMA jack nut, and a hole through
    # pad and wall (Top plane: sketch (x, y) -> model (X, -Z), normal +Y)
    # recovery antenna block on the -X face (Right plane: sketch (x, y) -> model (-Z, Y), normal +X)
    ar = p["ant_recovery"]
    ax = ar["axis_x"] if ar else 0.0
    for u in (ar["units"] if ar else ()):
        (y0, y1), (bz0_, bz1_), az = u["block_y"], u["block_z"], u["z"]
        yc = (y0 + y1) / 2
        side_boss(model, 2, lambda sm: rect(sm, -(bz1_ - base), y0, -(bz0_ - base), y1), -ar["block_x"] - bx, bx, True)
        # cable hole along Y from the jack face to the block middle (Top plane) ...
        face = y1 if u["dir"] > 0 else y0
        half = abs(face - yc) + 1.0
        side_cut(model, 1, lambda sm: circle(sm, ax, -(az - base), ar["hole"]), half + 1.0, min(face, yc) - 1.0)
        # ... and along X from there through the -X wall into the bay
        side_cut(model, 2, lambda sm: circle(sm, -(az - base), yc, ar["hole"]), -ax - (bx - w) + 1.0, ax)

    # v1.5 433 MHz helical block on the +Y face (Top plane: (x, y) -> (X, -Z), extruded along +Y)
    a4 = p.get("ant_433")
    if a4 and "axis_y" in a4:
        (x0, x1), (z0, z1), ay, az = a4["block_x"], a4["block_z"], a4["axis_y"], a4["z"]
        side_boss(model, 1, lambda sm: rect(sm, x0, -(z1 - base), x1, -(z0 - base)), a4["block_y"] - by, by, False)
        xm = (x0 + x1) / 2
        # cable hole along X from the jack face to the block middle (Right plane: (x, y) -> (-Z, Y)) ...
        side_cut(model, 2, lambda sm: circle(sm, -(az - base), ay, a4["hole"]), x1 - xm + 2.0, xm - 1.0)
        # ... and along Y from there through the +Y wall into the bay
        side_cut(model, 1, lambda sm: circle(sm, xm, -(az - base), a4["hole"]), ay - (by - w) + 1.0, by - w - 1.0)

    # v1.8 side-mounted GNSS QHA: shelf on the -X face, coax hole through it and through the wall
    for q in p.get("gps_qha", ()):
        if q.get("mount") != "side":
            continue
        qx, qy = q["pos"]
        z1s = q["z0"]
        z0s = z1s - q["shelf_thk"]
        side_boss(model, 2, lambda sm: rect(sm, -(z1s - base), qy - q["half_y"], -(z0s - base), qy + q["half_y"]),
                  -q["shelf_x"] - bx, bx, True)
        sm = start_sketch(model)
        circle(sm, qx, qy, p["qha"]["coax_hole"])
        cut(model, q["shelf_thk"] + 2.0, z0s - base - 1.0)
        hz = q["wall_hole_z"]
        side_cut(model, 2, lambda sm: circle(sm, -(hz - base), qy, p["qha"]["coax_hole"] + 1.5), bx + 1.0 - (bx - w) + 6.0, -bx - 6.0)

    # zip-tie posts on the +Y and -Y faces
    cl = p["clip"]
    skip_pos_y = (p.get("gnss_side") or {}).get("skip_clip_rows", ())
    for negative in (False, True):
        def posts(sm, negative=negative):
            for z in cl["rows_z"]:
                if not negative and z in skip_pos_y:
                    continue
                for x0 in (cl["x"] - cl["gap"] / 2 - cl["post"], cl["x"] + cl["gap"] / 2):
                    rect(sm, x0, -(z - base), x0 + cl["post"], -(z + cl["tall"] - base))
        side_boss(model, 1, posts, cl["out"], by, negative)

    # pocket for the altimeter battery on the back of the channel: floor, roof and two side walls
    ab = p["alt_batt"]
    if not ab:
        set_color(model, "spine")
        save(model, path)
        return model
    px0, px1 = xb - ab["depth"], xb + 2.5  # runs 2.5 mm into the channel wall so it merges
    phy = ab["size"][1] / 2 + ab["side_clear"]
    pz0 = ab["z"]
    pz1 = pz0 + ab["size"][2] + ab["top_clear"]
    sm = start_sketch(model)
    rect(sm, px0, -phy - ab["wall"], px1, phy + ab["wall"])
    extrude(model, ab["floor"], pz0 - ab["floor"] - base)
    sm = start_sketch(model)
    rect(sm, px0, -phy - ab["wall"], px1, phy + ab["wall"])
    extrude(model, ab["roof"], pz1 - base)
    sm = start_sketch(model)
    for sign in (1, -1):
        y0, y1 = sorted((sign * phy, sign * (phy + ab["wall"])))
        rect(sm, px0, y0, px1, y1)
    extrude(model, pz1 - pz0, pz0 - base)

    set_color(model, "spine")
    save(model, path)
    return model


def gps_cup_outline(hx, hy, ear):
    """Outline of a GNSS cup or lid (half size hx, hy) with an ear (width, length) on +Y and -Y."""
    ew, el = ear[0] / 2, ear[1]
    return [(-hx, -hy), (-ew, -hy), (-ew, -hy - el), (ew, -hy - el), (ew, -hy), (hx, -hy),
            (hx, hy), (ew, hy), (ew, hy + el), (-ew, hy + el), (-ew, hy), (-hx, hy)]


def cap_holes(sm, p):
    """Screw holes and the coax holes under the GNSS antenna seats."""
    cap = p["cap"]
    for x, y in cap_screws(p):
        circle(sm, x, y, cap["screw_hole"])
    for q in p.get("gps_qha", ()):
        if q.get("mount", "cap") == "cap":
            circle(sm, *q["pos"], p["qha"]["coax_hole"])
    for wp in p.get("cap_whips", ()):
        circle(sm, *wp["pos"], cap["ant_hole"])


def place_along_x(sw, asm, path, x_mm, y_mm, z_mm, sign=1):
    """Insert a part built along +Z so that it runs along +X (sign -1: along -X) from x_mm,
    centred on (y_mm, z_mm). The rotation convention is checked against the component box."""
    comp = place(sw, asm, path, 0.0)
    math_util = noarg(sw, "GetMathUtility")
    math_util._FlagAsMethod("CreateTransform")
    for rot in ([0, 0, -1, 0, 1, 0, 1, 0, 0], [0, 0, 1, 0, 1, 0, -1, 0, 0]):
        comp.Select2(False, 0)
        noarg(asm, "UnfixComponent")
        comp.Transform2 = math_util.CreateTransform(VARIANT(
            pythoncom.VT_ARRAY | pythoncom.VT_R8, rot + [x_mm * MM, y_mm * MM, z_mm * MM, 1, 0, 0, 0]))
        comp.Select2(False, 0)
        noarg(asm, "FixComponent")
        asm.ClearSelection2(True)
        box = comp.GetBox(False, False)
        if sign > 0 and abs(box[0] / MM - x_mm) < 0.05 and box[3] / MM > x_mm + 0.05:
            return comp
        if sign < 0 and abs(box[3] / MM - x_mm) < 0.05 and box[0] / MM < x_mm - 0.05:
            return comp
    raise RuntimeError(f"could not orient {path} along {'+' if sign > 0 else '-'}X")


def build_cap(sw, tpl, path, p):
    """Removable top cap: lip (z 0..lip) that sits inside the bay walls, then
    the plate with antenna and screw holes; top edge filleted."""
    (bx, by), br, w, cap = p["bay_half"], p["bay_corner_r"], p["bay_wall"], p["cap"]
    c = w + cap["lip_clear"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)  # lip
    rounded_rect(sm, bx - c, by - c, br - c)
    extrude(model, cap["lip"])
    sm = start_sketch(model)  # plate
    rounded_rect(sm, bx, by, br)
    extrude(model, cap["thk"], cap["lip"])
    print("  cap")
    fillet(model, p["bay_top_fillet"], loop_at(cap["lip"] + cap["thk"], on_box(bx, by)), "cap top edge")
    top = cap["lip"] + cap["thk"]
    sm = start_sketch(model)  # screw and cable holes through plate and lip
    cap_holes(sm, p)
    cut(model, top, 0.0)
    gm = p.get("gps_mount")
    for m in p.get("gps_mounts", ()):
        (cx, cy), (sx, sy, sz) = m["pos"], m["size"]
        hx, hy = sx / 2 + gm["clear"], sy / 2 + gm["clear"]
        sm = start_sketch(model)  # cup: outer outline with two ears (+-Y), pocket inside
        polygon(sm, [(cx + x, cy + y) for x, y in gps_cup_outline(hx + gm["wall"], hy + gm["wall"], gm["ear"])])
        rect(sm, cx - hx, cy - hy, cx + hx, cy + hy)
        extrude(model, gm["foam"] + sz, top)
        sm = start_sketch(model)  # M2 pilots in the ears, cable hole through the cap
        for s in (1, -1):
            circle(sm, cx, cy + s * (hy + gm["wall"] + gm["ear"][1] / 2), gm["pilot"])
        cut(model, gm["foam"] + sz, top)
        sm = start_sketch(model)
        circle(sm, cx, cy, m["cable_hole"])
        cut(model, top, 0.0)
    set_color(model, "spine")
    save(model, path)
    return model


def cover_span(p, tiers):
    """Stations of the side cover: just above the foot to the top of the channel."""
    z0 = p["bulkhead_thk"] + p["foot_thk"] + p["cover"]["end_gap"]
    if p.get("lead_space"):  # up to the bay floor
        return z0, p["bay_z"][0] - p["cover"]["end_gap"]
    z1 = tiers[-1][1] + p["cell_gap"] + 1.0 + p["floor_thk"] - p["cover"]["end_gap"]
    return z0, z1


def build_cover(sw, tpl, path, p, tiers):
    """Side cover of the battery channel, modelled in assembly coordinates
    (stations from the nose cone base): a plate on the open face with an ear
    and a screw hole at each lug and a notch for the pack leads: at the top edge when PARAMS has
    lead_space (v1.2), else at the bottom with a window above the middle floor (v0.12)."""
    s, cv = spine_dims(p), p["cover"]
    hw, he = s["half_y"], s["half_y"] + cv["lug_out"]
    z0, z1 = cover_span(p, tiers)
    t2 = cv["lug_tall"] / 2
    right = [(hw, z0)]
    for z in cv["rows_z"]:
        right += [(hw, z - t2), (he, z - t2), (he, z + t2), (hw, z + t2)]
    right.append((hw, z1))
    left = [(-y, z) for y, z in reversed(right)]
    wh, wt = cv["wire_half"], cv["wire_tall"]
    if p.get("lead_space"):  # lead notch at the top edge
        outline = right + [(wh, z1), (wh, z1 - wt), (-wh, z1 - wt), (-wh, z1)] + left
    else:  # v0.12: notch at the bottom for the backup pack leads
        outline = right + left + [(-wh, z0), (-wh, z0 + wt), (wh, z0 + wt), (wh, z0)]
    main_z = tiers[-1][0] - p["cell_gap"]  # bottom of the main pack's contact space
    model = sw.NewDocument(tpl, 0, 0, 0)

    def sketch(sm):  # Right plane: sketch (x, y) -> model (-Z, Y)
        polygon(sm, [(-z, y) for y, z in outline])
        if len(tiers) > 1:
            rect(sm, -(main_z + wt), -wh, -main_z, wh)
        for z in cv["rows_z"]:
            for sign in (1, -1):
                circle(sm, -z, sign * (hw + cv["lug_out"] / 2), cv["screw_hole"])
    side_boss(model, 2, sketch, cv["thk"], s["x_front"], False)
    print("  cell_cover")
    set_color(model, "cover")
    save(model, path)
    return model


# ------------------------------------------------------------- v1.9 parts
def axis_from_planes(model, i, j):
    """Reference axis where default planes i and j meet (1, 2: Z; 0, 2: Y); returns the feature."""
    planes = ref_planes(model)
    model.ClearSelection2(True)
    planes[i].Select2(False, 0)
    planes[j].Select2(True, 0)
    model.InsertAxis2(True)
    model.ClearSelection2(True)
    axis = None
    feat = noarg(model, "FirstFeature")
    while feat is not None:
        if noarg(feat, "GetTypeName2") == "RefAxis":
            axis = feat
        feat = noarg(feat, "GetNextFeature")
    if axis is None:
        raise RuntimeError("reference axis was not created")
    return axis


def circular_pattern(model, feat, count, planes=(1, 2)):
    """Pattern feat count times, equally spaced over 360 deg, about the axis where two default planes meet."""
    axis = axis_from_planes(model, *planes)
    model.ClearSelection2(True)
    axis.Select2(False, 1)
    feat.Select2(True, 4)
    pat = model.FeatureManager.FeatureCircularPattern4(count, 2 * math.pi, False, "NULL", False, True, False)
    model.ClearSelection2(True)
    if pat is None:
        raise RuntimeError("circular pattern failed")
    return pat


def volume_cm3(model):
    return noarg(model.Extension, "CreateMassProperty").Volume * 1e6


def build_metal_bulkhead(sw, tpl, path, p, rods):
    """v1.9 aluminium bulkhead: blind tapped holes for the rods and the spine foot, a tapped
    centre hole for the eyebolt, the potted harness hole, an O-ring groove round the rim, six
    radial tapped holes for the nose cone screws and six weight pockets from below."""
    mb, sc, pk = p["metal_bulkhead"], p["metal_bulkhead"]["screws"], p["metal_bulkhead"]["pockets"]
    t, r = mb["thk"], p["bulkhead_dia"] / 2
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    circle(sm, 0, 0, p["bulkhead_dia"])
    circle(sm, 0, 0, p["eyebolt"]["hole"])
    circle(sm, p["wire_hole_x"], 0, p["wire_hole"])
    extrude(model, t)
    sm = start_sketch(model)  # blind tapped holes from the top face
    for x, y in rods:
        circle(sm, x, y, mb["rod_hole"])
    for x, y in p["foot_holes"]:
        circle(sm, x, y, mb["foot_hole"])
    cut(model, mb["blind"], t - mb["blind"])
    sm = start_sketch(model)  # pockets from the bottom face
    for a in pk["at"]:
        sector(sm, pk["r"][0], pk["r"][1], a - pk["half_deg"], a + pk["half_deg"])
    cut(model, pk["depth"], 0.0)
    g = mb["groove"]  # O-ring groove: annulus cut round the rim
    sm = start_sketch(model)
    circle(sm, 0, 0, p["bulkhead_dia"] + 4.0)
    circle(sm, 0, 0, p["bulkhead_dia"] - 2 * g["depth"])
    cut(model, g["z"][1] - g["z"][0], g["z"][0])
    # one radial tapped hole along +X (Right plane: (x, y) -> (-Z, Y), normal +X), then patterned
    hole = side_cut(model, 2, lambda sm: circle(sm, -sc["z"], 0.0, sc["dia"]), sc["depth"], r - sc["depth"])
    circular_pattern(model, hole, sc["count"])
    vol = volume_cm3(model)
    print(f"  metal bulkhead: {vol:.1f} cm3, about {vol * 2.70:.0f} g in 6061")
    set_color(model, "alu")
    save(model, path)
    return model


def build_stack_frame(sw, tpl, path, p, rods):
    """Horseshoe frame on the top board: outline as a board but closed round the battery
    channel with no clearance, rod holes, three lightening holes."""
    s, fr = spine_dims(p), p["stack_frame"]
    r, half, x_in = fr["dia"] / 2, s["half_y"], s["x_back"]
    x_edge = math.sqrt(r * r - half * half)
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    sm.CreateArc(0.0, 0.0, 0.0, x_edge * MM, half * MM, 0.0, x_edge * MM, -half * MM, 0.0, 1)
    sm.CreateLine(x_edge * MM, -half * MM, 0.0, x_in * MM, -half * MM, 0.0)
    sm.CreateLine(x_in * MM, -half * MM, 0.0, x_in * MM, half * MM, 0.0)
    sm.CreateLine(x_in * MM, half * MM, 0.0, x_edge * MM, half * MM, 0.0)
    for x, y in rods:
        circle(sm, x, y, p["rod_hole"])
    for x, y in fr["lighten"]:
        circle(sm, x, y, fr["lighten_dia"])
    extrude(model, fr["thk"])
    print("  stack_frame")
    fillet(model, p["spine_corner_r"], vertical_at([(x_in, half), (x_in, -half)]), "frame slot corners")
    fillet(model, p["tip_r"], vertical_at([(x_edge, half), (x_edge, -half)]), "frame tips")
    set_color(model, "print")
    save(model, path)
    return model


def build_cell_pad(sw, tpl, path, p):
    """Printed pad filling the lead space above the cells, with a lead slot along X in the middle."""
    cx0, cx1 = p["cavity_x"]
    hy, sl = p["cavity_half_y"], p["cell_pad"]["slot_half"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    rect(sm, cx0, sl, cx1, hy)
    rect(sm, cx0, -hy, cx1, -sl)
    extrude(model, p["lead_space"])
    set_color(model, "print")
    save(model, path)
    return model


def build_tracker_cradle(sw, tpl, path, p):
    """Printed tracker cradle, origin on the bay floor (inside): a pad under the tracker and two
    U bands against the bay walls, open at +X, with snap lips over the tracker's front corners."""
    (bx, by), w, br = p["bay_half"], p["bay_wall"], p["bay_corner_r"]
    tc, trk = p["tracker_cradle"], p["tracker"]
    sx, sy, _ = trk["size"]
    tx0, tx1, ty = trk.get("x", 0.0) - sx / 2, trk.get("x", 0.0) + sx / 2, sy / 2
    floor_in = p["bay_z"][0] + w
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)  # pad under the tracker
    rect(sm, tx0, -ty, tx1, ty)
    extrude(model, trk["z"] - floor_in)
    for zb in tc["bands"]:
        z0 = zb - floor_in
        sm = start_sketch(model)
        rounded_rect(sm, bx - w, by - w, br - w)
        extrude(model, tc["band_h"], z0)
        sm = start_sketch(model)  # opening at +X, narrower than the tracker by the lips
        rect(sm, tx0, -(ty - tc["lip"]), bx + 5.0, ty - tc["lip"])
        cut(model, tc["band_h"], z0)
        sm = start_sketch(model)  # the tracker's own room
        rect(sm, tx0, -ty, tx1, ty)
        cut(model, tc["band_h"], z0)
    set_color(model, "print")
    save(model, path)
    return model


def build_centering_ring(sw, tpl, path, p, r_out):
    """Printed ring round the top of the equipment bay, out to just inside the nose cone wall."""
    (bx, by), br, cr = p["bay_half"], p["bay_corner_r"], p["centering_ring"]
    model = sw.NewDocument(tpl, 0, 0, 0)
    sm = start_sketch(model)
    circle(sm, 0, 0, 2 * r_out)
    rounded_rect(sm, bx, by, br)
    extrude(model, cr["thk"])
    set_color(model, "print")
    save(model, path)
    return model


# ----------------------------------------------------------------- assembly
def place(sw, asm, path, z_mm, x_mm=0.0, y_mm=0.0):
    comp = asm.AddComponent5(path, 0, "", False, "", 0.0, 0.0, 0.0)
    if comp is None:
        raise RuntimeError(f"could not insert {path}")
    math_util = noarg(sw, "GetMathUtility")
    math_util._FlagAsMethod("CreateTransform")  # late binding would read it as a property
    xform = math_util.CreateTransform(VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8,
        [1, 0, 0, 0, 1, 0, 0, 0, 1, x_mm * MM, y_mm * MM, z_mm * MM, 1, 0, 0, 0]))
    comp.Select2(False, 0)
    noarg(asm, "UnfixComponent")
    comp.Transform2 = xform
    comp.Select2(False, 0)
    noarg(asm, "FixComponent")
    asm.ClearSelection2(True)
    return comp


def snapshot(asm, path, view_name, view_id):
    """Save the graphics area as an image."""
    try:
        asm.ShowNamedView2(view_name, view_id)
        noarg(asm, "ViewZoomtofit2")
        asm.SaveAs3(path, 0, 1)
    except Exception as exc:
        print(f"  note: image {os.path.basename(path)} not written:", exc)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--out", default=here, help="output folder (default: this folder)")
    ap.add_argument("--part-template", default=None)
    ap.add_argument("--asm-template", default=None)
    args = ap.parse_args()

    p = PARAMS
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    part_tpl = args.part_template or find_template("part 0251mm to 1000mm.prtdot")
    asm_tpl = args.asm_template or find_template("assembly 0251mm to 1000mm.asmdot")

    def f(name):
        return os.path.join(out, PREFIX + name)

    names = ["bulkhead.SLDPRT", "pcb_outline.SLDPRT", "spacer_m3_10.SLDPRT", "spacer_m3_stack.SLDPRT",
             "rod_m3.SLDPRT", "nut_m3.SLDPRT", "stack_connector_2x20.SLDPRT", "stack_connector_2x10.SLDPRT",
             "spine.SLDPRT",
             "cell_18650.SLDPRT", "ant_433.SLDPRT", "ant_920.SLDPRT", "ant_tracker.SLDPRT",
             "sma_base.SLDPRT", "gnss_patch.SLDPRT", "gps_main.SLDPRT", "gps_backup.SLDPRT",
             "gps_lid_main.SLDPRT", "gps_lid_backup.SLDPRT", "tracker.SLDPRT", "cap.SLDPRT", "gps_board.SLDPRT",
             "cell_cover.SLDPRT", "altimeter.SLDPRT", "alt_battery.SLDPRT", "alt_battery_cover.SLDPRT",
             "alt_switch.SLDPRT", "ubolt.SLDPRT", "sma_recovery.SLDPRT", "ant_recovery.SLDPRT", "nose_lock.SLDPRT", "nose_lock_key.SLDPRT", "nose_gasket.SLDPRT",
             "nose_centering_ring.SLDPRT", "load_plate.SLDPRT", "eyebolt_m8.SLDPRT", "eyebolt_nut.SLDPRT",
             "radial_screw.SLDPRT", "gnss_board.SLDPRT", "gnss_module.SLDPRT", "gps_side_mount.SLDPRT",
             "qha_main.SLDPRT", "qha_backup.SLDPRT", "sma_tracker.SLDPRT", "gnss_backup.SLDPRT",
             "eyebolt_m10.SLDPRT", "eyebolt_washer.SLDPRT", "g10_shield.SLDPRT", "oring.SLDPRT",
             "wire_plug.SLDPRT", "stack_frame.SLDPRT", "cell_pad.SLDPRT", "tracker_cradle.SLDPRT",
             "centering_ring.SLDPRT",
             "assembly.SLDASM", "view_iso.png", "view_antenna_side.png",
             "view_open_side.png", "view_side.png", "view_cap.png", "view_base.png"]
    for n in names:
        if os.path.exists(f(n)):
            os.remove(f(n))

    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")

    # stations (mm from the nose cone base, +Z toward the tip)
    base = p["bulkhead_thk"]
    z_first = base + p["spacer_base_len"]
    pitch = p["pcb_thk"] + p["spacer_len"]
    pcb_z = [z_first + i * pitch for i in range(p["pcb_count"])]
    stack_top = pcb_z[-1] + p["pcb_thk"]
    frame_thk = p["stack_frame"]["thk"] if p.get("stack_frame") else 0.0
    mb = p.get("metal_bulkhead")
    rod_z0 = mb["thk"] - mb["blind"] if mb else 0.0  # v1.9: rods in blind tapped holes
    rod_len = stack_top + frame_thk + p["nut_thk"] + 1.6 - rod_z0
    tiers = []  # (z bottom, z top) of each cell tier: backup pair, then main pair
    z = base + p["foot_thk"] + p["cell_gap"]
    for _ in range(p.get("cell_tiers", 2)):
        tiers.append((z, z + p["cell_len"]))
        z += p["cell_len"] + p["cell_gap"] + 1.0 + p["floor_thk"] + p["cell_gap"]
    s = spine_dims(p)
    rods = polar(p["rod_pcd"], p["rod_angles"])
    hole = lambda dia: (lambda sm: circle(sm, 0, 0, dia))  # noqa: E731

    print("building parts ...")
    plate_holes = [
        lambda sm: [circle(sm, x, y, p["rod_hole"]) for x, y in rods],
        lambda sm: [circle(sm, x, y, p["foot_hole"]) for x, y in p["foot_holes"]],
        lambda sm: circle(sm, p["wire_hole_x"], 0, p["wire_hole"]),
    ]
    eb_name = f"eyebolt_m{p['eyebolt']['rod']:.0f}.SLDPRT"
    if mb:  # v1.9: aluminium bulkhead, M10 eyebolt, washer, thin nut, G10 shield, O-ring, potting
        eb, sc = p["eyebolt"], mb["screws"]
        bulkhead = build_metal_bulkhead(sw, part_tpl, f("bulkhead.SLDPRT"), p, rods)
        build_eyebolt(sw, part_tpl, f(eb_name), p)
        build_disc(sw, part_tpl, f("eyebolt_nut.SLDPRT"), eb["nut"][0], eb["nut"][1], [hole(eb["nut_hole"])], "steel")
        build_disc(sw, part_tpl, f("eyebolt_washer.SLDPRT"), eb["washer"][0], eb["washer"][1], [hole(eb["washer"][2])], "steel")
        build_disc(sw, part_tpl, f("g10_shield.SLDPRT"), mb["shield"]["dia"], mb["shield"]["thk"],
                   [hole(eb["washer"][2]), lambda sm: circle(sm, p["wire_hole_x"], 0, p["wire_hole"])], "g10")
        oz = mb["oring"]["z"]
        build_ring(sw, part_tpl, f("oring.SLDPRT"), *mb["oring"]["r"], oz[1] - oz[0], 0.0, "conn")
        build_disc(sw, part_tpl, f("wire_plug.SLDPRT"), p["wire_hole"], mb["thk"], [], "conn")
        screw = build_disc(sw, part_tpl, f("radial_screw.SLDPRT"), sc["dia"], sc["len"], [], "steel")
        sm = start_sketch(screw)  # head on the outer end
        circle(sm, 0, 0, sc["head"][0])
        extrude(screw, sc["head"][1], sc["len"])
        save(screw, f("radial_screw.SLDPRT"))
        build_stack_frame(sw, part_tpl, f("stack_frame.SLDPRT"), p, rods)
        build_cell_pad(sw, part_tpl, f("cell_pad.SLDPRT"), p)
        build_tracker_cradle(sw, part_tpl, f("tracker_cradle.SLDPRT"), p)
        cr = p["centering_ring"]
        ring_r = interp(p["nose_profile"], cr["z_top"] + nose_lock_offset(p)) - cr["gap"]
        build_centering_ring(sw, part_tpl, f("centering_ring.SLDPRT"), p, ring_r)
        print(f"  centering ring: outer r {ring_r:.1f} at z {cr['z_top'] - cr['thk']:.0f}..{cr['z_top']:.0f}")
    elif p.get("plates"):  # v1.2: printed base plate + load plate + eyebolt + radial screws
        pl, eb = p["plates"], p["eyebolt"]
        plate_holes.append(lambda sm: circle(sm, 0, 0, eb["hole"]))
        bulkhead = build_printed_plate(sw, part_tpl, f("bulkhead.SLDPRT"), p, plate_holes)
        build_disc(sw, part_tpl, f("load_plate.SLDPRT"), pl["load_dia"], pl["load_thk"], plate_holes, "bulkhead")
        build_eyebolt(sw, part_tpl, f(eb_name), p)
        build_disc(sw, part_tpl, f("eyebolt_nut.SLDPRT"), eb["nut"][0], eb["nut"][1], [hole(eb["hole"])], "steel")
        sc = pl["screws"]
        screw = build_disc(sw, part_tpl, f("radial_screw.SLDPRT"), sc["dia"], sc["len"], [], "steel")
        sm = start_sketch(screw)  # head on the outer end
        circle(sm, 0, 0, sc["head"][0])
        extrude(screw, sc["head"][1], sc["len"])
        save(screw, f("radial_screw.SLDPRT"))
    else:
        bulkhead = build_bulkhead(sw, part_tpl, f("bulkhead.SLDPRT"), p, plate_holes)
    pcb = build_pcb(sw, part_tpl, f("pcb_outline.SLDPRT"), p)
    sp10 = build_disc(sw, part_tpl, f("spacer_m3_10.SLDPRT"), p["spacer_od"], p["spacer_base_len"],
                      [hole(p["rod_hole"])], "spacer")
    sp15 = build_disc(sw, part_tpl, f("spacer_m3_stack.SLDPRT"), p["spacer_od"], p["spacer_len"],
                      [hole(p["rod_hole"])], "spacer")
    rod = build_disc(sw, part_tpl, f("rod_m3.SLDPRT"), p["rod_dia"], rod_len, [], "steel")
    nut = build_disc(sw, part_tpl, f("nut_m3.SLDPRT"), p["nut_dia"], p["nut_thk"], [hole(p["rod_hole"])], "steel")
    conn = build_block(sw, part_tpl, f("stack_connector_2x20.SLDPRT"), p["conn_main"][0], p["conn_main"][1],
                       p["spacer_len"], "conn")
    conn_b = build_block(sw, part_tpl, f("stack_connector_2x10.SLDPRT"), p["conn_backup"][0], p["conn_backup"][1],
                         p["spacer_len"], "conn")
    spine = build_spine(sw, part_tpl, f("spine.SLDPRT"), p, tiers)
    cell = build_disc(sw, part_tpl, f("cell_18650.SLDPRT"), p["cell_dia"], p["cell_len"], [], "cell")
    cover = build_cover(sw, part_tpl, f("cell_cover.SLDPRT"), p, tiers)
    a433, atrk = p["ant_433"], p["ant_side"]
    sma, trk = p["sma_base"], p["tracker"]
    ant_models = []  # v1.8 revised: none, all antennas removed
    if a433:
        ant_models.append(("ant_433", build_disc(sw, part_tpl, f("ant_433.SLDPRT"), *a433["whip"], [], "conn")))
    if atrk:
        ant_models.append(("sma_base", build_disc(sw, part_tpl, f("sma_base.SLDPRT"), sma["dia"], sma["len"], [], "spacer")))
    ar = p["ant_recovery"]
    if ar or a433:
        sr = (ar or a433)["sma"]
        build_disc(sw, part_tpl, f("sma_recovery.SLDPRT"), sr[0], sr[1], [], "spacer")
    if ar:
        build_disc(sw, part_tpl, f("ant_recovery.SLDPRT"), ar["whip"][0], ar["whip"][1], [], "conn")
    gm = p["gps_mount"]
    gps_models = []
    for m in p["gps_mounts"]:
        sx, sy, sz = m["size"]
        gps_models.append((f"gps_{m['name']}", build_block(sw, part_tpl, f(f"gps_{m['name']}.SLDPRT"), sx, sy, sz, "conn")))
        hx, hy = sx / 2 + gm["clear"] + gm["wall"], sy / 2 + gm["clear"] + gm["wall"]
        lid = sw.NewDocument(part_tpl, 0, 0, 0)
        sm = start_sketch(lid)
        polygon(sm, gps_cup_outline(hx, hy, gm["ear"]))
        for sgn in (1, -1):
            circle(sm, 0.0, sgn * (hy + gm["ear"][1] / 2), gm["screw_hole"])
        extrude(lid, gm["lid"])
        set_color(lid, "cover")
        save(lid, f(f"gps_lid_{m['name']}.SLDPRT"))
    for q in p["gps_qha"]:
        gps_models.append((f"qha_{q['name']}", build_disc(sw, part_tpl, f(f"qha_{q['name']}.SLDPRT"),
                                                         q["dia"], q["len"], [], "conn")))
    if atrk:
        ant_models.append(("ant_tracker", build_disc(sw, part_tpl, f("ant_tracker.SLDPRT"), atrk["dia"], atrk["len"], [], "conn")))
    # C1 antennas
    for wp in p.get("cap_whips", ()):
        ant_models.append((f"sma_{wp['name']}", build_disc(sw, part_tpl, f(f"sma_{wp['name']}.SLDPRT"), *wp["sma"], [], "spacer")))
        ant_models.append((f"ant_{wp['name']}", build_disc(sw, part_tpl, f(f"ant_{wp['name']}.SLDPRT"), wp["dia"], wp["len"], [], "conn")))
    for wp in p.get("side_whips", ()):
        ant_models.append((f"ant_{wp['name']}", build_disc(sw, part_tpl, f(f"ant_{wp['name']}.SLDPRT"), wp["dia"], wp["len"], [], "conn")))
    rh = p.get("radial_helical")
    if rh:
        ant_models.append(("sma_recovery", build_disc(sw, part_tpl, f("sma_recovery.SLDPRT"), *rh["sma"], [], "spacer")))
        ant_models.append(("ant_recovery", build_disc(sw, part_tpl, f("ant_recovery.SLDPRT"), *rh["whip"], [], "conn")))
    gs = p.get("gnss_side")
    if gs:
        gps_models.append(("gnss_backup", build_block(sw, part_tpl, f("gnss_backup.SLDPRT"), *gs["size"], "pcb")))
    tracker =build_block(sw, part_tpl, f("tracker.SLDPRT"), trk["size"][0], trk["size"][1], trk["size"][2], "conn")
    cap_part = build_cap(sw, part_tpl, f("cap.SLDPRT"), p)
    gb = p.get("gps_board")
    if gb:
        gps_models.append(("gps_board", build_block(sw, part_tpl, f("gps_board.SLDPRT"), *gb["size"], "pcb")))
    al, ab, asw = p["altimeter"], p["alt_batt"], p["alt_switch"]
    alt_models = []
    if al:
        ab_cover_y = ab["size"][1] + 2 * (ab["side_clear"] + ab["wall"])
        ab_cover_z = ab["floor"] + ab["size"][2] + ab["top_clear"] + ab["roof"]
        alt_models = [
            ("altimeter", build_block(sw, part_tpl, f("altimeter.SLDPRT"), *al["size"], "pcb")),
            ("alt_battery", build_block(sw, part_tpl, f("alt_battery.SLDPRT"), *ab["size"], "cell")),
            ("alt_battery_cover", build_block(sw, part_tpl, f("alt_battery_cover.SLDPRT"), ab["cover_thk"], ab_cover_y, ab_cover_z, "cover")),
            ("alt_switch", build_block(sw, part_tpl, f("alt_switch.SLDPRT"), *asw["size"], "conn"))]
    if p.get("nose_lock"):  # nose cone side of the twist lock (v0.12), placed by fitcheck_nose.py
        nl, off = p["nose_lock"], nose_lock_offset(p)
        build_nose_lock(sw, part_tpl, f("nose_lock.SLDPRT"), p)
        build_nose_keys(sw, part_tpl, f("nose_lock_key.SLDPRT"), p)
        build_ring(sw, part_tpl, f("nose_gasket.SLDPRT"), nl["gasket_r"][0], nl["gasket_r"][1], nl["gasket_thk"],
                   off + p["bulkhead_thk"], "conn")
        build_ring(sw, part_tpl, f("nose_centering_ring.SLDPRT"), nl["ring_r"][0], nl["ring_r"][1], nl["ring_thk"],
                   off + nl["ring_z"], "cover")

    for label, model in (("bulkhead", bulkhead), ("pcb_outline", pcb), ("spacer_m3_10", sp10),
                         ("spacer_m3_stack", sp15), ("rod_m3", rod), ("nut_m3", nut),
                         ("stack_connector_2x20", conn), ("stack_connector_2x10", conn_b), ("spine", spine), ("cell_18650", cell),
                         *ant_models, *gps_models, ("tracker", tracker),
                         ("cap", cap_part), ("cell_cover", cover), *alt_models):
        print(f"  {label:16s} box [xmin ymin zmin xmax ymax zmax] mm = {box_mm(model)}")
    sb = box_mm(spine)
    if sb[2] < -0.01 or abs(sb[5] - (p["bay_z"][1] - p["cap"]["thk"] - base)) > 0.01:
        raise RuntimeError("spine features were offset in the wrong direction")
    bodies = spine.GetBodies2(0, False)
    volume = noarg(spine.Extension, "CreateMassProperty").Volume * 1e6
    print(f"  spine: {len(bodies)} solid body, volume {volume:.0f} cm3")

    print("building assembly ...")
    asm = sw.NewDocument(asm_tpl, 0, 0, 0)
    comps = [("bulkhead", place(sw, asm, f("bulkhead.SLDPRT"), 0.0)),
             ("spine", place(sw, asm, f("spine.SLDPRT"), base))]
    if mb:
        eb, sc = p["eyebolt"], mb["screws"]
        below = below_plate(p)
        comps.append(("g10_shield", place(sw, asm, f("g10_shield.SLDPRT"), -mb["shield"]["thk"])))
        comps.append(("eyebolt_washer", place(sw, asm, f("eyebolt_washer.SLDPRT"), -below)))
        comps.append(("eyebolt", place(sw, asm, f(eb_name), -(eb["ring_r"] + eb["rod"] / 2) - below)))
        comps.append(("eyebolt_nut", place(sw, asm, f("eyebolt_nut.SLDPRT"), base)))
        comps.append(("oring", place(sw, asm, f("oring.SLDPRT"), mb["oring"]["z"][0])))
        comps.append(("wire_plug", place(sw, asm, f("wire_plug.SLDPRT"), 0.0, p["wire_hole_x"], 0.0)))
        r_tip = p["bulkhead_dia"] / 2 - sc["depth"]
        for k in range(sc["count"]):
            comps.append(("radial_screw", place_radial(sw, asm, f("radial_screw.SLDPRT"), 360.0 * k / sc["count"], r_tip, sc["z"])))
        comps.append(("stack_frame", place(sw, asm, f("stack_frame.SLDPRT"), stack_top)))
        comps.append(("cell_pad", place(sw, asm, f("cell_pad.SLDPRT"), p["bay_z"][0] - p["lead_space"])))
        comps.append(("tracker_cradle", place(sw, asm, f("tracker_cradle.SLDPRT"), p["bay_z"][0] + p["bay_wall"])))
        comps.append(("centering_ring", place(sw, asm, f("centering_ring.SLDPRT"),
                                              p["centering_ring"]["z_top"] - p["centering_ring"]["thk"])))
    if p.get("plates"):
        pl, eb, sc = p["plates"], p["eyebolt"], p["plates"]["screws"]
        comps.append(("load_plate", place(sw, asm, f("load_plate.SLDPRT"), pl["printed_thk"])))
        comps.append(("eyebolt", place(sw, asm, f(eb_name), -(eb["ring_r"] + eb["rod"] / 2))))
        comps.append(("eyebolt_nut", place(sw, asm, f("eyebolt_nut.SLDPRT"), base)))
        r_tip = p["bulkhead_dia"] / 2 - sc["insert_depth"] + 1.0
        for a in sc["angles"]:
            comps.append(("radial_screw", place_radial(sw, asm, f("radial_screw.SLDPRT"), a, r_tip, sc["z"])))
    for x, y in rods:
        comps.append(("rod", place(sw, asm, f("rod_m3.SLDPRT"), rod_z0, x, y)))
        comps.append(("spacer_base", place(sw, asm, f("spacer_m3_10.SLDPRT"), base, x, y)))
        comps.append(("nut", place(sw, asm, f("nut_m3.SLDPRT"), stack_top + frame_thk, x, y)))
    cx, cy = p["conn_pos"]
    for i, z in enumerate(pcb_z, start=1):
        comps.append((f"pcb_layer_{i}", place(sw, asm, f("pcb_outline.SLDPRT"), z)))
        if i < len(pcb_z):
            for x, y in rods:
                comps.append((f"spacer_above_{i}", place(sw, asm, f("spacer_m3_stack.SLDPRT"), z + p["pcb_thk"], x, y)))
            for part, y in (("stack_connector_2x20.SLDPRT", cy), ("stack_connector_2x10.SLDPRT", -cy)):
                comps.append((f"connector_above_{i}", place(sw, asm, f(part), z + p["pcb_thk"], cx, y)))
    cell_x = p["cell_dia"] / 2 + 0.75
    cell_ys = (0.0,) if len(tiers) > 1 else (cell_x, -cell_x)  # v1.1: 2 x 2 in one tier
    for i, (z0, _) in enumerate(tiers, start=1):
        for x in (cell_x, -cell_x):
            for y in cell_ys:
                comps.append((f"cell_tier_{i}", place(sw, asm, f("cell_18650.SLDPRT"), z0, x, y)))
    comps.append(("cell_cover", place(sw, asm, f("cell_cover.SLDPRT"), 0.0)))
    top2 = p["bay_z"][1]
    comps.append(("cap", place(sw, asm, f("cap.SLDPRT"), top2 - p["cap"]["thk"] - p["cap"]["lip"])))
    gb_points = []
    if gb:
        gb_x = gb["x"] if "x" in gb else -p["bay_half"][0] - p["boss"]["height"] - gb["size"][0] / 2
        comps.append(("gps_board", place(sw, asm, f("gps_board.SLDPRT"), gb["z"], gb_x, 0.0)))
        gb_points = [("GPS board outer edge", math.hypot(abs(gb_x) + gb["size"][0] / 2, gb["size"][1] / 2),
                      gb["z"] + gb["size"][2])]
    face_x = -p["bay_half"][0] - p["boss"]["height"]  # top of the -X face bosses
    alt_points = []
    if al:
        comps.append(("altimeter", place(sw, asm, f("altimeter.SLDPRT"), al["z"], face_x - al["size"][0] / 2, 0.0)))
        comps.append(("alt_battery", place(sw, asm, f("alt_battery.SLDPRT"), ab["z"],
                                           s["x_back"] - ab["pad"] - ab["size"][0] / 2, 0.0)))
        cover_x = s["x_back"] - ab["depth"] - ab["cover_thk"] / 2
        comps.append(("alt_battery_cover", place(sw, asm, f("alt_battery_cover.SLDPRT"), ab["z"] - ab["floor"], cover_x, 0.0)))
        sw_x = cover_x - ab["cover_thk"] / 2 - asw["size"][0] / 2
        sw_z = ab["z"] - ab["floor"] + (ab_cover_z - asw["size"][2]) / 2
        comps.append(("alt_switch", place(sw, asm, f("alt_switch.SLDPRT"), sw_z, sw_x, 0.0)))
        alt_points = [
            ("altimeter outer edge", math.hypot(-face_x + al["size"][0], al["size"][1] / 2), al["z"] + al["size"][2]),
            ("alt battery cover", math.hypot(-cover_x + ab["cover_thk"] / 2, ab_cover_y / 2), ab["z"] - ab["floor"] + ab_cover_z),
            ("alt switch", math.hypot(-sw_x + asw["size"][0] / 2, asw["size"][1] / 2), sw_z + asw["size"][2])]
    if atrk:
        z_sma = atrk["mount"]["z"][0] - sma["len"]  # side antenna hangs below its bracket
        comps.append(("ant_tracker_sma", place(sw, asm, f("sma_base.SLDPRT"), z_sma, *atrk["pos"])))
        comps.append(("ant_tracker", place(sw, asm, f("ant_tracker.SLDPRT"), z_sma - atrk["len"], *atrk["pos"])))
    gps_points = []
    for m in p["gps_mounts"]:
        sz = m["size"][2]
        comps.append((f"gps_{m['name']}", place(sw, asm, f(f"gps_{m['name']}.SLDPRT"), top2 + gm["foam"], *m["pos"])))
        comps.append((f"gps_lid_{m['name']}", place(sw, asm, f(f"gps_lid_{m['name']}.SLDPRT"),
                                                     top2 + gm["foam"] + sz, *m["pos"])))
        hx = m["size"][0] / 2 + gm["clear"] + gm["wall"]
        hy = m["size"][1] / 2 + gm["clear"] + gm["wall"]
        cx, cy = m["pos"]
        gps_points.append((f"GNSS {m['name']} lid corner", math.hypot(abs(cx) + hx, abs(cy) + hy),
                           top2 + gm["foam"] + sz + gm["lid"]))
    qha_pts = {}
    for q in p["gps_qha"]:  # v1.8: on the cap, or on its side shelf
        z0 = q.get("z0", top2)
        comps.append((f"qha_{q['name']}", place(sw, asm, f(f"qha_{q['name']}.SLDPRT"), z0, *q["pos"])))
        qha_pts[q["name"]] = (q["pos"], z0, z0 + q["len"])
        gps_points.append((f"QHA {q['name']} top edge", math.hypot(*q["pos"]) + q["dia"] / 2, z0 + q["len"]))
        if q.get("mount") == "side":
            gps_points.append((f"QHA {q['name']} shelf corner", math.hypot(q["shelf_x"], abs(q["pos"][1]) + q["half_y"]), q["z0"]))
    if "main" in qha_pts and "backup" in qha_pts:
        (pm, _, _), (pb, _, _) = qha_pts["main"], qha_pts["backup"]
        zc = {k: (v[1] + v[2]) / 2 for k, v in qha_pts.items()}
        rm, rb = (q["dia"] / 2 for q in p["gps_qha"])
        print(f"QHA centre distance: {math.dist((*pm, zc['main']), (*pb, zc['backup'])):.1f} mm; "
              f"edge gap {math.dist(pm, pb) - rm - rb:.1f} mm")
    ant_points = []
    if a433:  # 433 MHz helical: SMA jack on the block's +X face, antenna along +X
        ax4, az4, jx = a433["axis_y"], a433["z"], a433["block_x"][1]
        comps.append(("ant_433_sma", place_along_x(sw, asm, f("sma_recovery.SLDPRT"), jx, ax4, az4, 1)))
        comps.append(("ant_433", place_along_x(sw, asm, f("ant_433.SLDPRT"), jx + a433["sma"][1], ax4, az4, 1)))
        tip433 = jx + a433["sma"][1] + a433["whip"][1]
        ant_points += [("433 helical tip", math.hypot(tip433, ax4 + a433["whip"][0] / 2), az4 + a433["whip"][0] / 2),
                       ("433 block corner", math.hypot(max(map(abs, a433["block_x"])), a433["block_y"]), a433["block_z"][1])]
    if atrk:
        ant_points += [("side bracket, top", math.hypot(abs(atrk["pos"][0]) + atrk["mount"]["half_x"],
                                                        p["bay_half"][1] + atrk["mount"]["out"]), atrk["mount"]["z"][1]),
                       ("side SMA jack", math.hypot(*atrk["pos"]) + sma["dia"] / 2, atrk["mount"]["z"][0])]
    comps.append(("tracker", place(sw, asm, f("tracker.SLDPRT"), trk["z"], trk.get("x", 0.0))))
    rec_points = []
    for u in (ar["units"] if ar else ()):  # SMA jack on the block face, antenna across the -X face
        ax = ar["axis_x"]
        d, az = u["dir"], u["z"]
        face = u["block_y"][1] if d > 0 else u["block_y"][0]
        comps.append(("sma_recovery", place_along_y(sw, asm, f("sma_recovery.SLDPRT"), ax, face, az, d)))
        comps.append(("ant_recovery", place_along_y(sw, asm, f("ant_recovery.SLDPRT"), ax, face + d * ar["sma"][1], az, d)))
        tip = abs(face + d * (ar["sma"][1] + ar["whip"][1]))
        rec_points += [(f"recovery antenna {'+' if d > 0 else '-'}Y tip", math.hypot(abs(ax) + ar["whip"][0] / 2, tip),
                        az + ar["whip"][0] / 2),
                       (f"recovery block {'+' if d > 0 else '-'}Y", math.hypot(-ar["block_x"], max(map(abs, u["block_y"]))),
                        u["block_z"][1])]
    # C1 antennas
    for wp in p.get("cap_whips", ()):  # SMA jack on the cap, whip above it
        sz_ = wp["sma"][1]
        comps.append((f"sma_{wp['name']}", place(sw, asm, f(f"sma_{wp['name']}.SLDPRT"), top2, *wp["pos"])))
        comps.append((f"ant_{wp['name']}", place(sw, asm, f(f"ant_{wp['name']}.SLDPRT"), top2 + sz_, *wp["pos"])))
        ant_points.append((f"{wp['name']} whip tip", math.hypot(*wp["pos"]) + wp["dia"] / 2, top2 + sz_ + wp["len"]))
        for q in p["gps_qha"]:
            gap = math.dist(wp["pos"], q["pos"]) - q["dia"] / 2
            print(f"{wp['name']} whip to QHA {q['name']}: centres {math.dist(wp['pos'], q['pos']):.1f}, "
                  f"edge gap {gap - wp['dia'] / 2:.1f} (whip), {gap - wp['sma'][0] / 2:.1f} (SMA jack) mm")
    for wp in p.get("side_whips", ()):  # hangs below its bracket
        bk, (px, py) = wp["bracket"], wp["pos"]
        comps.append((f"ant_{wp['name']}", place(sw, asm, f(f"ant_{wp['name']}.SLDPRT"), wp["feed_z"] - wp["len"], px, py)))
        if wp["face"] == "-Y":
            corner = math.hypot(abs(px) + bk["half"], p["bay_half"][1] + bk["out"])
        else:
            corner = math.hypot(p["bay_half"][0] + bk["out"], abs(py) + bk["half"])
        ant_points += [(f"{wp['name']} bracket, top", corner, wp["feed_z"] + bk["thk"]),
                       (f"{wp['name']} whip, side", math.hypot(px, py) + wp["dia"] / 2, wp["feed_z"])]
        print(f"{wp['name']} whip: z {wp['feed_z'] - wp['len']:.1f} .. {wp['feed_z']:.1f}")
    if rh:  # SMA jack on the +Y pad, helical along +Y
        hx_, hz_ = rh["pos"]
        y_pad = p["bay_half"][1] + rh["pad"][1]
        comps.append(("sma_recovery", place_along_y(sw, asm, f("sma_recovery.SLDPRT"), hx_, y_pad, hz_, 1)))
        comps.append(("ant_recovery", place_along_y(sw, asm, f("ant_recovery.SLDPRT"), hx_, y_pad + rh["sma"][1], hz_, 1)))
        tip = y_pad + rh["sma"][1] + rh["whip"][1]
        ant_points.append(("recovery helical tip", math.hypot(abs(hx_) + rh["whip"][0] / 2, tip), hz_ + rh["whip"][0] / 2))
    if gs:  # on the +Y face bosses
        gy = p["bay_half"][1] + p["boss"]["height"] + gs["size"][1] / 2
        comps.append(("gnss_backup", place(sw, asm, f("gnss_backup.SLDPRT"), gs["z"], gs["x"], gy)))
        gps_points.append(("backup GNSS board corner", math.hypot(abs(gs["x"]) + gs["size"][0] / 2, gy + gs["size"][1] / 2),
                           gs["z"] + gs["size"][2]))
    noarg(asm, "EditRebuild3")

    print("component stations (z min .. z max, mm):")
    seen = set()
    for label, comp in comps:
        b = comp.GetBox(False, False)
        key = (label, round(b[2] / MM, 1))
        if key in seen:
            continue
        seen.add(key)
        print(f"  {label:20s} {b[2] / MM:7.1f} .. {b[5] / MM:7.1f}")

    mgr = asm.InterferenceDetectionManager
    mgr.TreatCoincidenceAsInterference = False
    for method in ("GetInterferences", "GetInterferenceCount", "Done"):
        mgr._FlagAsMethod(method)  # late binding would read these as properties
    found = mgr.GetInterferences()
    count = mgr.GetInterferenceCount()
    print(f"interference check: {count} interfering pair(s)")
    for item in (found or []):
        names_ = [noarg(c, "Name2") for c in item.Components]
        print(f"  {names_} volume {item.Volume * 1e9:.2f} mm^3")
    mgr.Done()

    def inner_radius(z):  # avbay station -> nose cone station
        return interp(p["nose_profile"], z + nose_lock_offset(p))

    def reach(hx, hy, r):  # farthest point of a rounded box from the axis
        return math.hypot(hx - r, hy - r) + r

    print(f"radial clearance to the nose cone ({nose_name(p)[1]}) inner surface (mm):")
    for label, radius, z in (
            ("bulkhead edge", p["bulkhead_tab"]["r"] if p["bulkhead_tab"] else p["bulkhead_dia"] / 2, 0.0),
            ("bulkhead edge, top", p["bulkhead_dia"] / 2, base - (p["plates"]["load_thk"] if p.get("plates") else 0)),
            ("top board edge", p["pcb_dia"] / 2, stack_top),
            ("bay corner, bottom", reach(*p["bay_half"], p["bay_corner_r"]), p["bay_z"][0]),
            ("bay corner, top", reach(*p["bay_half"], p["bay_corner_r"]), top2),
            *ant_points,
            ("zip-tie post, top row", math.hypot(p["clip"]["x"] + p["clip"]["gap"] / 2 + p["clip"]["post"],
                                                 p["bay_half"][1] + p["clip"]["out"]), p["clip"]["rows_z"][-1] + p["clip"]["tall"]),
            *gb_points,
            *alt_points,
            *([("load plate edge", p["plates"]["load_dia"] / 2, base)] if p.get("plates") else []),
            *rec_points, *gps_points):
        print(f"  {label:22s} z={z:6.1f}  part r={radius:5.1f}  cone r={inner_radius(z):5.1f}"
              f"  clearance={inner_radius(z) - radius:5.1f}")

    r_pcb = p["pcb_dia"] / 2
    slot_half = s["half_y"] + p["slot_clear"]
    slot_area = (slot_half * 2) * (math.sqrt(r_pcb ** 2 - slot_half ** 2) - (s["x_back"] - p["slot_clear"]))
    print(f"board area kept after the slot: about {100 * (1 - slot_area / (math.pi * r_pcb ** 2)):.0f} %")

    print("reference axis for mates:", add_axis(asm))
    save(asm, f("assembly.SLDASM"))
    snapshot(asm, f("view_iso.png"), "*Isometric", 7)
    snapshot(asm, f("view_open_side.png"), "*Right", 4)
    snapshot(asm, f("view_side.png"), "*Top", 5)
    snapshot(asm, f("view_antenna_side.png"), "*Bottom", 6)  # the -Y face with the tracker antenna
    snapshot(asm, f("view_cap.png"), "*Front", 1)  # looking down on the cap from the tip
    if mb:
        snapshot(asm, f("view_base.png"), "*Back", 2)  # the bulkhead from below (shoulder side)
    asm.ShowNamedView2("*Isometric", 7)
    noarg(asm, "ViewZoomtofit2")

    cz0, cz1 = cover_span(p, tiers)
    print(f"side cover: x {s['x_front']:.1f}..{s['x_front'] + p['cover']['thk']:.1f}, z {cz0:.1f}..{cz1:.1f}, "
          f"lug rows {p['cover']['rows_z']}")
    print(f"board slot: width {2 * slot_half:.1f}, from x = {s['x_back'] - p['slot_clear']:.1f}")
    print("total components:", len(comps))
    print("cell tiers (z):", [(round(a, 1), round(b, 1)) for a, b in tiers])
    print("written to", out)


if __name__ == "__main__":
    sys.exit(main())
