"""Cut the avbay radial screw holes and the static vent holes into NOSE_v3 (in place).

NOSE_v3 is the structures team's nose cone (nose_v3/, received 2026-12-16). Its glass layer
(NOSE_v3_玻纖層) and the printed mold left inside it (NOSE_vx3_模具) are both modelled along +X,
tip near x = 0, open end at x = 500. This script cuts, through both walls of both parts:
- the avbay v1.9 radial screw holes: metal_bulkhead screw count (6), 60 deg apart, two of them
  on +-Z, dia screw + 0.4, at the screw station (build_avbay.PARAMS);
- four static vent holes (PARAMS["vents"]) at 0 / 90 / 180 / 270 deg (+-Y, +-Z).
Stations follow build_avbay.py: the cone's open end is station NOSE_V3_BASE (80).
The holes are features named 螺絲孔 and 氣壓孔; a part that already has them is left alone.
NOSE_vx3_base and NOSE_vx3_電木板 are not changed: the avbay's aluminium bulkhead takes their place
in the rocket assembly (build_rocket.py).

Usage:  python mechanical/cad/build_nose_v3.py
Requires a running SOLIDWORKS with no documents open.
"""

from __future__ import annotations

import os
import sys

import win32com.client

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_avbay as b  # noqa: E402

MM, noarg = b.MM, b.noarg
OPEN_X = 500.0  # x of the open end in the NOSE_v3 part files
PARTS = ("NOSE_v3_玻纖層.SLDPRT", "NOSE_vx3_模具.SLDPRT")


def feature_names(model):
    names = []
    f = noarg(model, "FirstFeature")
    while f is not None:
        names.append(noarg(f, "Name"))
        f = noarg(f, "GetNextFeature")
    return names


def cut_through(model, plane, x_mm, dia):
    """Hole through both walls: Front plane (0) -> along Z, Top plane (1) -> along Y."""
    sm = b.start_sketch(model, plane)
    b.circle(sm, x_mm, 0.0, dia)
    cut = model.FeatureManager.FeatureCut3(
        False, False, False, 1, 1, 0.01, 0.01, False, False, False, False,
        0.0, 0.0, False, False, False, False, False, True, True, True, True, False, 0, 0.0, False)
    model.SketchManager.AddToDB = False
    if cut is None:
        raise RuntimeError("hole cut failed")
    return cut


def main():
    p = b.PARAMS
    sc, v = p["metal_bulkhead"]["screws"], p["vents"]
    screw_st = p["mount_station"] + sc["z"]  # station of the screw axis
    x_screw = OPEN_X - (screw_st - b.NOSE_V3_BASE)
    x_vent = OPEN_X - (v["station"] - b.NOSE_V3_BASE)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nose_v3")
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")
    for name in PARTS:
        path = os.path.join(here, name)
        model = sw.OpenDoc(path, 1)
        if model is None:
            raise SystemExit(f"could not open {path}")
        print(f"{name}: saved by {list(noarg(model, 'VersionHistory') or [])[-1:]}")
        if "螺絲孔" in feature_names(model):
            print("  holes already there, left alone")
            sw.CloseDoc(noarg(model, "GetTitle"))
            continue
        before = b.volume_cm3(model)
        pair = cut_through(model, 0, x_screw, sc["dia"] + 0.4)
        pat = b.circular_pattern(model, pair, sc["count"] // 2, planes=(0, 1))
        pair.Name, pat.Name = "螺絲孔", "螺絲孔陣列"
        v1 = cut_through(model, 0, x_vent, v["dia"])
        v2 = cut_through(model, 1, x_vent, v["dia"])
        v1.Name, v2.Name = "氣壓孔", "氣壓孔2"
        print(f"  {sc['count']} screw holes dia {sc['dia'] + 0.4} at x {x_screw:.1f} "
              f"({screw_st - b.NOSE_V3_BASE:.1f} from the open end), 4 vents dia {v['dia']} at x {x_vent:.1f} "
              f"({v['station'] - b.NOSE_V3_BASE:.1f} from the open end); "
              f"volume {before:.2f} -> {b.volume_cm3(model):.2f} cm3")
        b.save(model, path)
        sw.CloseDoc(noarg(model, "GetTitle"))
    print("done")


if __name__ == "__main__":
    sys.exit(main())
