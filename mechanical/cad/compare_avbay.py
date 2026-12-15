"""Put two avbay versions side by side, each inside its nose cone (transparent), and save a
side view and an isometric view at the same scale: avbay_<a>_vs_<b>_{side,iso}.png.

Usage: python compare_avbay.py [v1_2 v1_3 | v1_8 v1_9]   (default v1_2 v1_3)

Needs the files that build_avbay.py and build_nose_assumed.py make for both versions
(AVBAY_VERSION=v1_2 and v1_3). Nothing is saved except the two images.
Requires a running SOLIDWORKS with no documents open.
"""

from __future__ import annotations

import os
import sys

import pythoncom
import win32com.client
from win32com.client import VARIANT

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_avbay as b  # noqa: E402

# version -> (nose cone part, nose cone station of the bulkhead bottom face)
VERSIONS = {"v1_2": ("nose_assumed_v2_plus60.SLDPRT", 80.0),
            "v1_3": ("nose_assumed_v2_plus100.SLDPRT", 80.0),
            "v1_8": ("nose_lvhaack_480.SLDPRT", 80.0),
            "v1_9": ("nose_lvhaack_480_v1_9.SLDPRT", 85.0)}
PAIR = tuple(sys.argv[1:3]) if len(sys.argv) >= 3 else ("v1_2", "v1_3")
# (x offset, avbay assembly, nose cone, bulkhead station); left to right in the images
PAIRS = tuple((220.0 * i, f"avbay_{v}_assembly.SLDASM", *VERSIONS[v]) for i, v in enumerate(PAIR))


def main():
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if b.noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")
    for _, av, nose, _ in PAIRS:  # documents must be loaded before they can be inserted
        for fn, kind in ((av, 2), (nose, 1)):
            if sw.OpenDoc(os.path.join(HERE, fn), kind) is None:
                raise SystemExit(f"missing {fn}: run build_avbay.py / build_nose_assumed.py first")
    asm = sw.NewDocument(b.find_template("assembly 0251mm to 1000mm.asmdot"), 0, 0, 0)
    mu = b.noarg(sw, "GetMathUtility")
    mu._FlagAsMethod("CreateTransform")

    def put(path, rows, t):
        c = asm.AddComponent5(path, 0, "", False, "", 0.0, 0.0, 0.0)
        if c is None:
            raise RuntimeError(f"could not insert {path}")
        c.Select2(False, 0)
        b.noarg(asm, "UnfixComponent")
        c.Transform2 = mu.CreateTransform(VARIANT(
            pythoncom.VT_ARRAY | pythoncom.VT_R8, rows + [v * b.MM for v in t] + [1, 0, 0, 0]))
        c.Select2(False, 0)
        b.noarg(asm, "FixComponent")
        asm.ClearSelection2(True)
        return c

    for dx, av, nose, station in PAIRS:
        # nose cone part axis +Y -> assembly +Z; avbay bulkhead bottom at its nose station
        n = put(os.path.join(HERE, nose), [1, 0, 0, 0, 0, 1, 0, -1, 0], (dx, 0, 0))
        n.MaterialPropertyValues = VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,
                                           [0.55, 0.7, 0.95, 1, 1, 0.3, 0.3, 0.75, 0])
        put(os.path.join(HERE, av), [1, 0, 0, 0, 1, 0, 0, 0, 1], (dx, 0, station))
    asm.Extension.SetUserPreferenceToggle(198, 0, True)  # hide planes and axes
    b.noarg(asm, "EditRebuild3")
    stem = f"avbay_{PAIR[0]}_vs_{PAIR[1]}"
    for name, view, vid in ((f"{stem}_side.png", "*Top", 5), (f"{stem}_iso.png", "*Isometric", 7)):
        asm.ShowNamedView2(view, vid)
        b.noarg(asm, "ViewZoomtofit2")
        asm.SaveAs3(os.path.join(HERE, name), 0, 1)
        print("written:", name)
    sw.CloseAllDocuments(True)


if __name__ == "__main__":
    sys.exit(main())
