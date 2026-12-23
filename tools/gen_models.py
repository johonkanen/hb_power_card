#!/usr/bin/env python3
"""3D models (STEP) of the project footprints -> lib/hb_card.3dshapes (needs CadQuery).

  ~/.venvs/cq/bin/python tools/gen_models.py [--check]     (python3 -m venv ~/.venvs/cq; pip install cadquery)

For renders and fit checks: outside dimensions from the datasheets named in tools/gen_footprints.py, inner detail
simplified ("drawn" below = chosen here, not from a drawing). Origin = footprint origin on the board's surface; the
model's y axis points up, so footprint (x, y) is (x, -y) here. ClampHole and WireHole have no part, and D10 / D20 are
not fitted: no model. The STEP header's time stamp is fixed; colour records have no fixed order in the file, so --check
compares the geometry and the set of colours.
"""
import os
import re
import sys
import tempfile

import cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "hb_card.3dshapes")
MOULD, TIN, MARK, FERRITE, PLASTIC, GOLD = ((0.09, 0.09, 0.1), (0.55, 0.55, 0.57), (0.75, 0.75, 0.75), (0.24, 0.24, 0.26),
                                            (0.13, 0.13, 0.14), (0.85, 0.68, 0.3))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def tolt():
    """PG-HDSOP-16-U02, maximum body: D 10.1, E1 10.3, E 15.2, A 2.35; leads b 0.7, c 0.5; cooling pad on top (drain):
    D2 8.3 x E2 5.27, 9.46 (D1) wide over E4. Pin 1 bottom left, drain row up."""
    body = box(-5.05, 5.05, -5.15, 5.15, 0.1, 2.35).edges("|Z").chamfer(0.15)
    y0 = -5.15 + 4.05                                    # E3: lower edge of the wide part of the pad
    top = y0 + 2.0 + 2.24
    pad = box(-4.15, 4.15, top - 5.27, top, 2.25, 2.36).union(box(-4.73, 4.73, y0, y0 + 2.0, 2.25, 2.36))
    lead = (cq.Workplane("YZ").polyline([(4.9, 1.3), (6.1, 1.3), (6.1, 0.5), (7.6, 0.5), (7.6, 0.0), (5.6, 0.0), (5.6, 0.8), (4.9, 0.8)])
            .close().extrude(0.35, both=True))           # height of the bend drawn
    leads = cq.Workplane("XY")
    for i in range(8):
        a = lead.translate((-4.2 + 1.2 * i, 0, 0))
        leads = leads.add(a).add(a.mirror("XZ"))
    mark = cq.Workplane("XY").circle(0.4).extrude(0.01).translate((-4.1, -4.2, 2.35))
    return [("body", body.cut(pad), MOULD), ("pad", pad, TIN), ("leads", leads.combine(), TIN), ("pin1", mark, MARK)]


def ep7():
    """Wuerth 070-7148 bobbin with an EP7 core set: 9.78 x 9.5 x 10.54 high over all, terminals on the land pattern.
    The split into bobbin base, core and winding is drawn."""
    base = box(-4.89, 4.89, -3.9, 3.9, 0.3, 2.3)
    pins = cq.Workplane("XY")
    for i in range(4):
        for s in (-1, 1):
            x = (i - 1.5) * 2.5
            pins = pins.add(box(x - 0.35, x + 0.35, *sorted((s * 3.0, s * 4.75)), 0.0, 0.3))
    core = box(-4.6, 4.6, -3.2, 3.2, 2.3, 10.54).edges("|Z").chamfer(0.3)
    window = box(-3.4, 3.4, -3.3, -1.9, 3.2, 9.6)
    winding = box(-3.4, 3.4, -2.9, -1.9, 3.2, 9.6)
    split = box(-4.7, 4.7, -3.3, 3.3, 6.39, 6.45)       # joint of the two core halves
    return [("bobbin", base, PLASTIC), ("terminals", pins.combine(), TIN), ("core", core.cut(window).cut(split), FERRITE), ("winding", winding, (0.72, 0.4, 0.18))]


def hdr():
    """Samtec SHF-105-01-L-D-TH: body 5.59 x 12.70 x 5.33, pins 0.41 square on 1.27 x 1.27, tails 1.91 below the body.
    Pin 1 top left, notch in the left wall. Wall and floor thickness and pin height drawn."""
    b = box(-2.795, 2.795, -6.35, 6.35, 0.0, 5.33).cut(box(-1.9, 1.9, -5.45, 5.45, 1.6, 5.4)).cut(box(-2.9, -1.8, -1.27, 1.27, 1.6, 5.4))
    pins = cq.Workplane("XY")
    for i in range(5):
        for x in (-0.635, 0.635):
            y = (2 - i) * 1.27
            pins = pins.add(box(x - 0.205, x + 0.205, y - 0.205, y + 0.205, -1.91, 4.6))
    return [("body", b.cut(pins.combine()), PLASTIC), ("pins", pins.combine(), GOLD)]


def term():
    """Wuerth 7462810: body 5.0 x 5.0 x 7.0, M3 blind thread, 4 pins on 2.54 x 2.54. The pins are 3.5 mm long as bought;
    here 2.1 mm, cut to 0.5 mm above side A as on the finished card (lib/parts.csv, STATUS.md). Thread depth drawn."""
    b = box(-2.5, 2.5, -2.5, 2.5, 0.0, 7.0).edges("|Z").chamfer(0.3)
    b = b.cut(cq.Workplane("XY").circle(1.5).extrude(5.0).translate((0, 0, 2.0)))
    for x in (-1.27, 1.27):
        for y in (-1.27, 1.27):
            b = b.union(box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, -2.1, 0.0))
    return [("terminal", b, TIN)]


# name -> (parts, outside size x, y, z min, z max)
MODELS = {"Infineon_PG-HDSOP-16_TOLT": (tolt, 10.1, 15.2, 0.0, 2.36), "Transformer_Wuerth_EP7_SMD_8": (ep7, 9.78, 9.5, 0.0, 10.54),
          "Samtec_SHF-105-01-L-D-TH": (hdr, 5.59, 12.7, -1.91, 5.33), "Wuerth_REDCUBE-PressFit_7462810_M3": (term, 5.0, 5.0, -2.1, 7.0)}


def step(name):
    fn, sx, sy, z0, z1 = MODELS[name]
    a = cq.Assembly(name=name)
    for part, s, c in fn():
        a.add(s, name=part, color=cq.Color(*c))
    b = a.toCompound().BoundingBox()
    if max(abs(b.xlen - sx), abs(b.ylen - sy), abs(b.zmin - z0), abs(b.zmax - z1)) > 0.01:
        sys.exit(f"gen_models: {name} is {b.xlen:.2f} x {b.ylen:.2f}, z {b.zmin:.2f} ... {b.zmax:.2f}: not the datasheet's size")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "m.step")
        a.export(p)
        t = open(p).read()
    return re.sub(r"FILE_NAME\('[^']*','[^']*'", f"FILE_NAME('{name}.step','2026-12-23T00:00:00'", t, count=1)


def key(t):
    return t[:t.find("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION")], sorted(re.findall(r"COLOUR_RGB\([^;]*;", t))


def main():
    check, bad = "--check" in sys.argv, 0
    os.makedirs(OUT, exist_ok=True)
    for name in MODELS:
        path, t = os.path.join(OUT, name + ".step"), step(name)
        if os.path.exists(path) and key(open(path).read()) == key(t):
            continue
        if check:
            print(f"gen_models: {name} is out of date")
            bad = 1
        else:
            open(path, "w").write(t)
    print(f"gen_models: {len(MODELS)} models" + (", up to date" if check and not bad else ""))
    return bad


if __name__ == "__main__":
    sys.exit(main())
