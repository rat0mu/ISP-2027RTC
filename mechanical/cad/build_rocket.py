"""Put the avionics bay into the airframe assembly and save a whole-rocket assembly.

Builds rocket_<airframe>_<avbay>[_NOSE_v3].SLDASM in this folder holding:
- the airframe parts from the structures team (airframe/溯芎v1.SLDASM), each inserted at its
  position in that assembly; the motor is left out (it is supplied by the organiser),
- the structures team's NOSE_v3 cone (nose_v3/: glass layer, mold and tip, with the holes from
  build_nose_v3.py) in place of the NOSE_v2 cone; NOSE_v2's shoulder is kept, because NOSE_v3
  has none, and NOSE_v3's own base and bakelite plate are left out, because the avbay's aluminium
  bulkhead takes their place (decided 2026-12-16; both wait for the structures team),
- the avionics bay assembly (avbay_<version>_assembly.SLDASM),
- the twist-lock parts printed inside the nose shoulder, if this avbay version has them,
then runs the SOLIDWORKS interference check and saves three preview images.

Usage:  python mechanical/cad/build_rocket.py [--airframe airframe/溯芎v1.SLDASM] [--nose-name NOSE_v2]
                                             [--no-nose-v3]

The airframe is read, never written. Its nose cone component (--nose-name) gives the rocket
axis and the station of the nose cone open end; the airframe must be modelled along X with
the nose tip toward -X (as 溯芎v1 is). The avbay is placed with its bulkhead
bottom face raised above the open end by the twist-lock lugs, +Z toward the tip. Its roll
angle about the axis is not defined by anything yet: the avbay +X (open side) is put toward
the airframe's +Z.
Requires a running SOLIDWORKS with no documents open.
"""

from __future__ import annotations

import argparse
import os
import sys

import pythoncom
import win32com.client
from win32com.client import VARIANT

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_avbay as b  # noqa: E402

MM = b.MM
noarg = b.noarg
NOSE_V3_PARTS = ("NOSE_v3_玻纖層.SLDPRT", "NOSE_vx3_模具.SLDPRT", "NOSE_vx3_tip.SLDPRT")
NOSE_V3_OPEN_X = 500.0  # x of the open end in the NOSE_v3 part files (tip toward -X)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--airframe", default=os.path.join(here, "airframe", "溯芎v1.SLDASM"))
    ap.add_argument("--nose-name", default="NOSE_v2", help="file stem of the nose cone component in the airframe")
    ap.add_argument("--avbay", default=os.path.join(here, b.PREFIX + "assembly.SLDASM"),
                    help="avbay assembly, e.g. avbay_v2_assembly.SLDASM (default: v1.9)")
    ap.add_argument("--no-nose-v3", action="store_true", help="keep the airframe's own nose cone")
    args = ap.parse_args()
    airframe_path, avbay_path = os.path.abspath(args.airframe), os.path.abspath(args.avbay)
    v3_parts = [] if args.no_nose_v3 else [os.path.join(here, "nose_v3", n) for n in NOSE_V3_PARTS]
    nose_part = bool(v3_parts)
    stem = (f"rocket_{os.path.splitext(os.path.basename(airframe_path))[0]}"
            f"_{os.path.splitext(os.path.basename(avbay_path))[0].replace('_assembly', '')}"
            + ("_NOSE_v3" if v3_parts else ""))
    out = os.path.join(here, stem + ".SLDASM")

    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")

    airframe = sw.OpenDoc(airframe_path, 2)
    if airframe is None:
        raise SystemExit(f"could not open {airframe_path}")
    nose = [c for c in airframe.GetComponents(True)
            if os.path.splitext(os.path.basename(c.GetPathName))[0].lower() == args.nose_name.lower()]
    if len(nose) != 1:
        raise SystemExit(f"expected one {args.nose_name} component in the airframe, found {len(nose)}")
    nb = [v / MM for v in nose[0].GetBox(False, False)]
    ab = [v / MM for v in airframe.GetBox(0)]
    x_open, yc, zc = nb[3], (nb[1] + nb[4]) / 2, (nb[2] + nb[5]) / 2
    if abs(nb[0] - ab[0]) > 1.0:
        raise SystemExit("the nose cone is not at the -X end of the airframe; this script expects the tip toward -X")
    print(f"airframe: X {ab[0]:.1f} to {ab[3]:.1f} (length {ab[3] - ab[0]:.1f} mm)")
    print(f"nose cone {args.nose_name}: tip x = {nb[0]:.1f}, open end x = {x_open:.1f}, "
          f"axis at y = {yc:.1f}, z = {zc:.1f}, outer dia ~ {nb[4] - nb[1]:.1f}")

    if sw.OpenDoc(avbay_path, 2) is None:  # an assembly must be loaded before it can be inserted
        raise SystemExit(f"could not open {avbay_path}")
    prefix = os.path.basename(avbay_path).replace("assembly.SLDASM", "")  # e.g. avbay_v2_
    lock_parts = [os.path.join(here, prefix + name + ".SLDPRT")
                  for name in ("nose_lock", "nose_lock_key", "nose_gasket", "nose_centering_ring")]
    lock_parts = [x for x in lock_parts if os.path.exists(x)]  # v1.1 and v2 have no twist lock
    for path in v3_parts:
        if sw.OpenDoc(path, 1) is None:
            raise SystemExit(f"could not open {path}")
    for path in lock_parts:
        if sw.OpenDoc(path, 1) is None:
            raise SystemExit(f"could not open {path}")

    if os.path.exists(out):
        os.remove(out)
    asm = sw.NewDocument(b.find_template("assembly 0251mm to 1000mm.asmdot"), 0, 0, 0)
    mu = noarg(sw, "GetMathUtility")
    mu._FlagAsMethod("CreateTransform")

    def add(path, matrix):
        comp = asm.AddComponent5(path, 0, "", False, "", 0.0, 0.0, 0.0)
        if comp is None:
            raise RuntimeError(f"could not insert {path}")
        comp.Select2(False, 0)
        noarg(asm, "UnfixComponent")
        comp.Transform2 = mu.CreateTransform(VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, matrix))
        comp.Select2(False, 0)
        noarg(asm, "FixComponent")
        asm.ClearSelection2(True)
        return comp

    # airframe parts one by one at their positions in the airframe assembly; no motor (supplied
    # by the organiser), and no NOSE_v2 parts when an assumed nose cone replaces it
    def leaves(c):
        kids = list(c.GetChildren or [])
        if not kids:
            yield c
        for k in kids:
            yield from leaves(k)
    shells = []
    skipped = []
    for top in airframe.GetComponents(True):
        for c in leaves(top):
            name = noarg(c, "Name2")
            if "pioneer" in name.lower() or (nose_part and args.nose_name.lower() in name.lower()
                                             and "shoulder" not in name.lower()):
                skipped.append(name.split("/")[-1])
                continue
            comp = add(c.GetPathName, list(c.Transform2.ArrayData))
            if any(k in name for k in ("NOSE_v2", "上段箭身", "下段箭身")):
                shells.append(comp)
    print("left out:", ", ".join(skipped) or "nothing")

    def nose_frame(station):
        """Nose cone station frame (z from the open end toward the tip) -> airframe.
        Rows are where the component's x, y, z axes go: x -> +Z, y -> +Y, z -> -X."""
        return [0, 0, 1, 0, 1, 0, -1, 0, 0, (x_open - station) * MM, yc * MM, zc * MM, 1, 0, 0, 0]

    if nose_part:  # NOSE_v3 parts are along +X with the open end at x = 500: shift only
        x0 = x_open - b.NOSE_V3_BASE - NOSE_V3_OPEN_X
        for path in v3_parts:
            shells.append(add(path, [1, 0, 0, 0, 1, 0, 0, 0, 1, x0 * MM, yc * MM, zc * MM, 1, 0, 0, 0]))
        nose_len = b.NOSE_V3_BASE + NOSE_V3_OPEN_X
        print(f"NOSE_v3: open end at x = {x_open - b.NOSE_V3_BASE:.1f}, tip at about x = {x_open - nose_len:.1f}")
    else:
        nose_len = x_open - nb[0]
    if prefix == "avbay_v2_":  # v2 has its own PARAMS (build_avbay_v2.py)
        import build_avbay_v2 as v2  # noqa: E402
        off = v2.PARAMS["mount_station"]
    else:
        off = b.nose_lock_offset(b.PARAMS)
    add(avbay_path, nose_frame(off))
    for path in lock_parts:
        add(path, nose_frame(0.0))
    noarg(asm, "EditRebuild3")
    print(f"avbay bulkhead bottom at x = {x_open - off:.1f} ({off:.1f} mm above the nose cone open end)")

    mgr = asm.InterferenceDetectionManager
    mgr.TreatCoincidenceAsInterference = False
    mgr.TreatSubAssembliesAsComponents = False
    for method in ("GetInterferences", "GetInterferenceCount", "Done"):
        mgr._FlagAsMethod(method)
    found = mgr.GetInterferences()
    print("interference check:", mgr.GetInterferenceCount(), "interfering pair(s)")
    for item in (found or []):
        print("  ", [noarg(c, "Name2") for c in item.Components], f"volume {item.Volume * 1e9:.1f} mm^3")
    mgr.Done()

    # appearance only: see-through nose cone and body tubes so the avbay shows
    for c in shells:
        try:
            c.MaterialPropertyValues = VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8, [0.55, 0.7, 0.95, 1, 1, 0.3, 0.3, 0.7, 0])
        except Exception as exc:
            print("  note: could not make", noarg(c, "Name2"), "transparent:", exc)
    asm.Extension.SetUserPreferenceToggle(198, 0, True)  # swViewDisplayHideAllTypes: no planes in the images
    noarg(asm, "GraphicsRedraw2")

    err = asm.SaveAs3(out, 0, 1)
    if err:
        raise RuntimeError(f"SaveAs3 failed ({err})")
    for name, view, vid in (("iso", "*Isometric", 7), ("side", "*Front", 1)):
        asm.ShowNamedView2(view, vid)
        noarg(asm, "ViewZoomtofit2")
        asm.SaveAs3(os.path.join(here, f"{stem}_{name}.png"), 0, 1)
    asm.ShowNamedView2("*Front", 1)  # close-up of the nose cone with the avbay inside
    asm.ViewZoomTo2((x_open - nose_len - 20) * MM, (yc - 120) * MM, zc * MM, (x_open + 60) * MM, (yc + 120) * MM, zc * MM)
    asm.SaveAs3(os.path.join(here, f"{stem}_nose.png"), 0, 1)
    asm.Extension.SetUserPreferenceToggle(198, 0, False)
    asm.ShowNamedView2("*Isometric", 7)
    noarg(asm, "ViewZoomtofit2")
    print("written:", out)


if __name__ == "__main__":
    sys.exit(main())
