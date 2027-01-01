"""Put avbay v2 into the structures team's NOSE_v3.2 and check the fit (nose cone only, no airframe).

Builds avbay_v2_nose_v3_2.SLDASM in this folder holding:
- NOSE_v3.2 (nose_v3_2/, received 2026-12-30): glass layer, printed mold, glass-fibre shoulder
  and tip, each at its position in NOSE_v3.2.SLDASM; NOSE_v3.1_base is left out, because the
  avbay's aluminium bulkhead is put in its seat (see below),
- avbay_v2_assembly.SLDASM (build_avbay_v2.py),
then runs the SOLIDWORKS interference check, writes the components as STL into the scratch
folder given by --stl (for the clearance check, optional).

NOSE_v3.2 is modelled along +X with the tip near x = 0, the cone's open end at x = 500 and the
shoulder from x = 500 to 600. NOSE_v3.1_base (x 484 to 500: dia 133 for 10 mm, then dia 127)
sits against a ledge on the inside of the mold (x 480 to 484, inner dia about 120). The avbay
is placed with its bulkhead bottom face where the base's aft face is (x = AVBAY_X0), +Z toward
the tip (-X). Its roll angle is not fixed by anything yet: avbay +X is put toward +Z, as in
build_rocket.py. NOSE_v3.2 has no screw or vent holes yet.
This is a fit check only: nothing here is a strength, thermal or RF check.

Usage:  python mechanical/cad/build_avbay_v2_nose.py [--stl DIR]
Requires a running SOLIDWORKS with no documents open. The NOSE_v3.2 files are read, never written.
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

MM, noarg = b.MM, b.noarg
NOSE_DIR = "nose_v3_2"
NOSE_ASM = "NOSE_v3.2.SLDASM"
LEFT_OUT = ("NOSE_v3.1_base",)  # the avbay bulkhead takes its place
AVBAY_X0 = 500.0  # x of the avbay bulkhead bottom face = aft face of NOSE_v3.1_base = cone open end


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--avbay", default=os.path.join(here, "avbay_v2_assembly.SLDASM"))
    ap.add_argument("--stl", default=None, help="folder to write the components as STL into")
    args = ap.parse_args()
    out = os.path.join(here, "avbay_v2_nose_v3_2.SLDASM")

    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")

    nose = sw.OpenDoc(os.path.join(here, NOSE_DIR, NOSE_ASM), 2)
    if nose is None:
        raise SystemExit(f"could not open {NOSE_ASM}")
    parts = []
    for c in nose.GetComponents(True):
        stem = os.path.splitext(os.path.basename(c.GetPathName))[0]
        if stem in LEFT_OUT:
            print("left out:", stem)
            continue
        parts.append((c.GetPathName, list(c.Transform2.ArrayData)))
    if sw.OpenDoc(os.path.abspath(args.avbay), 2) is None:
        raise SystemExit(f"could not open {args.avbay}")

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

    for path, m in parts:
        add(path, m)
    # avbay x -> +Z, y -> +Y, z -> -X (toward the tip), origin on the axis at x = AVBAY_X0
    add(os.path.abspath(args.avbay), [0, 0, 1, 0, 1, 0, -1, 0, 0, AVBAY_X0 * MM, 0, 0, 1, 0, 0, 0])
    noarg(asm, "EditRebuild3")

    mgr = asm.InterferenceDetectionManager
    mgr.TreatCoincidenceAsInterference = False
    mgr.TreatSubAssembliesAsComponents = False
    for method in ("GetInterferences", "GetInterferenceCount", "Done"):
        mgr._FlagAsMethod(method)
    found = mgr.GetInterferences()
    print("interference check:", mgr.GetInterferenceCount(), "interfering pair(s)")
    for item in (found or []):
        print("  ", " / ".join(noarg(c, "Name2") for c in item.Components), f"{item.Volume * 1e9:.1f} mm^3")
    mgr.Done()

    if args.stl:  # one STL per component, in assembly coordinates (SOLIDWORKS may shift them)
        os.makedirs(args.stl, exist_ok=True)
        asm.SaveAs3(os.path.join(args.stl, "fit.STL"), 0, 1)

    err = asm.SaveAs3(out, 0, 1)
    if err:
        raise RuntimeError(f"SaveAs3 failed ({err})")
    print("written:", out)


if __name__ == "__main__":
    sys.exit(main())
