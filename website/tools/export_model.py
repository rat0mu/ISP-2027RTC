"""Export the whole-rocket SOLIDWORKS assembly as a glTF model for the website.

Reads mechanical/cad/rocket_溯芎v1_avbay_v0_12.SLDASM, takes the display tessellation
of every leaf component, and writes:
  website/assets/rocket.glb        binary glTF (one node per part, named by component path)
  website/assets/rocket_model.js   the same file as base64, so index.html also works
                                   when opened straight from disk (file://)

Coordinates: metres, rocket axis on +Y with the nose tip up, axis through the origin.
Requires a running SOLIDWORKS with no documents open, Python 3.10+ and pywin32.

Usage:  python website/tools/export_model.py [--asm path/to/assembly.SLDASM]
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import struct
import sys

import win32com.client

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
CAD = os.path.join(REPO, "mechanical", "cad")
sys.path.insert(0, CAD)
import build_avbay as b  # noqa: E402

noarg, MM = b.noarg, b.MM


def leaves(comp):
    kids = list(comp.GetChildren or [])
    if not kids:
        yield comp
    for k in kids:
        yield from leaves(k)


def tessellate(comp):
    """Triangles of one component in root-assembly coordinates (metres)."""
    t = comp.Transform2.ArrayData
    r, tr, s = t[:9], t[9:12], t[12]

    def xf(x, y, z):
        return ((x * r[0] + y * r[3] + z * r[6]) * s + tr[0],
                (x * r[1] + y * r[4] + z * r[7]) * s + tr[1],
                (x * r[2] + y * r[5] + z * r[8]) * s + tr[2])

    def rot(x, y, z):
        return (x * r[0] + y * r[3] + z * r[6], x * r[1] + y * r[4] + z * r[7], x * r[2] + y * r[5] + z * r[8])

    pos, nor = [], []
    for body in comp.GetBodies2(0) or []:  # swSolidBody
        for face in noarg(body, "GetFaces") or []:
            tri = face.GetTessTriangles(True)
            nrm = noarg(face, "GetTessNorms")
            if not tri:
                continue
            for i in range(0, len(tri), 3):
                pos.append(xf(tri[i], tri[i + 1], tri[i + 2]))
                nor.append(rot(nrm[i], nrm[i + 1], nrm[i + 2]) if nrm and len(nrm) == len(tri) else (0.0, 0.0, 0.0))
    return pos, nor


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--asm", default=os.path.join(CAD, "rocket_溯芎v1_avbay_v0_12.SLDASM"))
    args = ap.parse_args()

    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = True
    if noarg(sw, "GetDocumentCount") != 0:
        raise SystemExit("close all SOLIDWORKS documents before running this script")
    asm = sw.OpenDoc(os.path.abspath(args.asm), 2)
    if asm is None:
        raise SystemExit(f"could not open {args.asm}")
    box = [v for v in asm.GetBox(0)]

    parts = []
    for top in asm.GetComponents(True):
        for c in leaves(top):
            if c.IsSuppressed:
                continue
            pos, nor = tessellate(c)
            if pos:
                parts.append((noarg(c, "Name2"), pos, nor))
    sw.CloseAllDocuments(True)

    # rocket axis: the airframe is modelled along X with the tip toward -X; centre on the axis
    # found by build_rocket.py (nose cone axis) and map tip -> +Y, so (x, y, z) -> (y-yc, -(x-xc), z-zc)
    yc, zc = 148.3 * MM, 988.1 * MM
    xc = box[3]  # tail end (nozzle) at Y = 0

    def remap(p):
        return (p[1] - yc, -(p[0] - xc), p[2] - zc)

    def remap_n(n):
        return (n[1], -n[0], n[2])

    bin_chunks, buffer_views, accessors, meshes, nodes = [], [], [], [], []
    offset = 0
    total_tris = 0
    for name, pos, nor in parts:
        index, verts, norms, idx = {}, [], [], []
        for p, n in zip(pos, nor):
            p, n = remap(p), remap_n(n)
            key = (round(p[0], 5), round(p[1], 5), round(p[2], 5), round(n[0], 2), round(n[1], 2), round(n[2], 2))
            k = index.get(key)
            if k is None:
                k = index[key] = len(verts)
                verts.append(p)
                norms.append(n)
            idx.append(k)
        total_tris += len(idx) // 3
        vb = b"".join(struct.pack("<3f", *v) for v in verts)
        nb = b"".join(struct.pack("<3f", *v) for v in norms)
        big = len(verts) > 65535
        ib = struct.pack(f"<{len(idx)}{'I' if big else 'H'}", *idx)
        ib += b"\0" * ((4 - len(ib) % 4) % 4)
        lo = [min(v[i] for v in verts) for i in range(3)]
        hi = [max(v[i] for v in verts) for i in range(3)]
        acc0 = len(accessors)
        for data, target in ((vb, 34962), (nb, 34962), (ib, 34963)):
            buffer_views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
            bin_chunks.append(data)
            offset += len(data)
        accessors += [
            {"bufferView": acc0, "componentType": 5126, "count": len(verts), "type": "VEC3", "min": lo, "max": hi},
            {"bufferView": acc0 + 1, "componentType": 5126, "count": len(verts), "type": "VEC3"},
            {"bufferView": acc0 + 2, "componentType": 5125 if big else 5123, "count": len(idx), "type": "SCALAR"},
        ]
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": acc0, "NORMAL": acc0 + 1},
                                                       "indices": acc0 + 2}]})
        nodes.append({"name": name, "mesh": len(meshes) - 1, "extras": {"path": name}})

    blob = b"".join(bin_chunks)
    gltf = {
        "asset": {"version": "2.0", "generator": "2027RTC export_model.py"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes, "meshes": meshes, "accessors": accessors,
        "bufferViews": buffer_views, "buffers": [{"byteLength": len(blob)}],
    }
    js = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    glb = (struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob))
           + struct.pack("<II", len(js), 0x4E4F534A) + js
           + struct.pack("<II", len(blob), 0x004E4942) + blob)

    out_dir = os.path.join(REPO, "website", "assets")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "rocket.glb"), "wb") as f:
        f.write(glb)
    with open(os.path.join(out_dir, "rocket_model.js"), "w", encoding="ascii") as f:
        f.write("// generated by website/tools/export_model.py from " + os.path.basename(args.asm).encode(
            "ascii", "backslashreplace").decode() + "\n")
        f.write('window.ROCKET_GLB_B64="' + base64.b64encode(glb).decode() + '";\n')
    print(f"{len(nodes)} parts, {total_tris} triangles, glb {len(glb) / 1e6:.2f} MB")


if __name__ == "__main__":
    sys.exit(main())
