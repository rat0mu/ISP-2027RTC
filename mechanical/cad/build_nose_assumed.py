"""Build an assumed, lengthened nose cone for fit checks (not a design).

NOSE_v2 is the structures team's nose cone. avbay v1.1 needs it about 60 mm longer; until
the team supplies the new nose cone this script makes a stand-in: one solid of revolution
with the NOSE_v2 shoulder (outer radius 70, bore 67, stations 0 to 100) and the measured
ogive stretched along the axis by PARAMS["nose_stretch"] (build_avbay.py). The outer
surface is the inner surface plus a 4.8 mm radial wall, ending 15 mm beyond the inner tip. If the avbay
version has a screwed base plate, four radial screw holes are cut at its station.

The part's axis is +Y, station 0 (the open end of the shoulder) at the origin.
If PARAMS["nose_haack"] is set, the cone is that Haack series shape instead (outer surface
from the formula, inner surface = outer less the radial wall), with the same NOSE_v2 shoulder.

Output: nose_assumed_v2_plus<stretch>.SLDPRT, or nose_<kind>_<length>.SLDPRT for a Haack
cone, next to this script.
Requires a running SOLIDWORKS with no documents open.
"""

from __future__ import annotations

import os
import sys

import win32com.client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_avbay as b  # noqa: E402

MM, noarg = b.MM, b.noarg
WALL, TIP_EXTRA = 4.8, 15.0


def outline(stretch):
    prof = b.nose_profile(stretch)
    cone = [(z, r) for z, r in prof if z > 100.0]
    tip_in = cone[-1][0]
    outer = [(z, r + WALL) for z, r in cone[:-1]]
    pts = [(67.0, 0.0), (70.0, 0.0), (70.0, 80.0), (74.8, 80.0)]
    pts += [(r, z) for z, r in outer if z > 80.0]
    pts += [(0.0, tip_in + TIP_EXTRA), (0.0, tip_in)]
    pts += [(r, z) for z, r in reversed(cone[:-1])]
    pts += [(67.0, 100.0)]
    return pts, tip_in + TIP_EXTRA


def outline_haack(h):
    """Closed outline (radius, station) of a Haack cone with the NOSE_v2 shoulder."""
    outer = [(z, r) for z, r in b.haack_outer(h) if z > 80.0]
    inner = [(z, r) for z, r in b.haack_profile(h) if z > 100.0]
    pts = [(67.0, 0.0), (70.0, 0.0), (70.0, 80.0), (h["base_r"], 80.0)]
    pts += [(r, z) for z, r in outer]  # ends at the tip (0, 80 + len)
    tip_in = inner[-1][0]
    pts += [(0.0, tip_in)]
    pts += [(r, z) for z, r in reversed(inner[:-1])]
    pts += [(67.0, 100.0)]
    return pts, 80.0 + h["len"]


def main():
    stretch = b.PARAMS["nose_stretch"]
    here = os.path.dirname(os.path.abspath(__file__))
    stem, label = b.nose_name(b.PARAMS)
    out = os.path.join(here, stem + ".SLDPRT")
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")
    model = sw.NewDocument(b.find_template("part 0251mm to 1000mm.prtdot"), 0, 0, 0)
    h = b.PARAMS.get("nose_haack")
    pts, length = outline_haack(h) if h else outline(stretch)
    sm = b.start_sketch(model)  # Front plane: x = radius, y = station
    b.polygon(sm, pts)
    sm.CreateCenterLine(0.0, -0.01, 0.0, 0.0, (length + 10) * MM, 0.0)
    feat = model.FeatureManager.FeatureRevolve2(
        True, True, False, False, False, False, 0, 0, 2 * 3.141592653589793, 0.0, False, False, 0.0, 0.0,
        0, 0.0, 0.0, True, True, True)
    model.SketchManager.AddToDB = False
    if feat is None:
        raise RuntimeError("revolve failed")
    # radial screw holes for the avbay base plate (v1.2): through both walls along the part's
    # X axis (Right plane sketch) and Z axis (Front plane sketch), at the screw station
    def cut_through(plane, centre, dia):  # through both walls, both directions
        sm = b.start_sketch(model, plane)  # Front: (x, y) -> (X, Y); Right: (x, y) -> (-Z, Y)
        b.circle(sm, *centre, dia)
        cut = model.FeatureManager.FeatureCut3(
            False, False, False, 1, 1, 0.01, 0.01, False, False, False, False,
            0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False)
        model.SketchManager.AddToDB = False
        if cut is None:
            raise RuntimeError("hole cut failed")
        return cut

    pl = b.PARAMS.get("plates")
    mb = b.PARAMS.get("metal_bulkhead")
    if mb:  # v1.9: six radial screws 60 deg apart (a 0/180 pair patterned 3 times about the Y axis)
        sc = mb["screws"]
        station = b.nose_lock_offset(b.PARAMS) + sc["z"]
        pair = cut_through(2, (0.0, station), sc["dia"] + 0.4)
        b.circular_pattern(model, pair, sc["count"] // 2, planes=(0, 2))
        print(f"  {sc['count']} radial screw holes at station {station:.1f}")
        v = b.PARAMS["vents"]  # four static ports
        cut_through(2, (0.0, v["station"]), v["dia"])
        cut_through(0, (0.0, v["station"]), v["dia"])
        print(f"  4 vent holes dia {v['dia']} at station {v['station']:.1f}")
    elif pl:
        station = b.nose_lock_offset(b.PARAMS) + pl["screws"]["z"]
        for plane, centre in ((0, (0.0, station)), (2, (0.0, station))):
            sm = b.start_sketch(model, plane)  # Front: (x, y) -> (X, Y); Right: (x, y) -> (-Z, Y)
            b.circle(sm, *centre, pl["screws"]["dia"] + 0.4)
            cut = model.FeatureManager.FeatureCut3(
                False, False, False, 1, 1, 0.01, 0.01, False, False, False, False,
                0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False)
            model.SketchManager.AddToDB = False
            if cut is None:
                raise RuntimeError("screw hole cut failed")
        print(f"  4 radial screw holes at station {station:.1f}")
    b.set_color(model, "bulkhead")
    print(f"nose cone: {label}, length {length:.1f} mm, box {b.box_mm(model)}")
    b.save(model, out)
    sw.CloseAllDocuments(True)
    print("written:", out)


if __name__ == "__main__":
    sys.exit(main())
