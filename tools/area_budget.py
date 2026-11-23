#!/usr/bin/env python3
"""Side-B area budget (run with tools/p2k/bin/kipy): the pad boxes and courtyards of every side-B
part against the area the plan leaves for parts (card 33 x 58, minus the two 6 mm press-bar strips
and the clamp-hole circles of radius 2.75 + 2.5 mm). Prints one line per group and the totals."""
import math
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import parts  # noqa: E402

STD = os.path.join(os.environ["KICAD_MOUNT"], "share", "kicad", "footprints")
W, H = 33.0, 58.0
BARS = ((20.2, 26.2), (37.2, 43.2))
HOLES = [(4.0, 23.2), (29.0, 23.2), (4.0, 40.2), (29.0, 40.2)]
R_KEEP = 2.75 + 2.5


def boxes(fpid):
    lib, name = fpid.split(":")
    d = os.path.join(ROOT, "lib", "hb_card.pretty") if lib == "hb_card" else os.path.join(STD, lib + ".pretty")
    fp = pcbnew.FootprintLoad(d, name)
    xs, ys = [], []
    for p in fp.Pads():
        bb = p.GetBoundingBox()
        xs += [bb.GetLeft(), bb.GetRight()]
        ys += [bb.GetTop(), bb.GetBottom()]
    pad = (max(xs) - min(xs)) * (max(ys) - min(ys)) / 1e12
    cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    return pad, cy.GetWidth() * cy.GetHeight() / 1e12


def free_area(step=0.1):
    n = 0
    for i in range(int(W / step)):
        for j in range(int(H / step)):
            x, y = (i + 0.5) * step, (j + 0.5) * step
            if any(a <= y <= b for a, b in BARS):
                continue
            if any(math.hypot(x - hx, y - hy) < R_KEEP for hx, hy in HOLES):
                continue
            n += 1
    return n * step * step


def main():
    groups = {}
    for ref, sym, val, fpid, fit, mpn, note in parts.PARTS:
        if ref[0] in "QH":
            continue
        fp = fpid.split(":")[1]
        try:
            pad, cy = boxes(fpid)
        except Exception:
            print(f"  (no footprint yet: {ref} {fpid})")
            continue
        g = groups.setdefault(fp, [0, 0.0, 0.0])
        g[0] += 1
        g[1] += pad
        g[2] += cy
    tp = tc = 0
    for fp, (cnt, pad, cy) in sorted(groups.items(), key=lambda kv: -kv[1][1]):
        print(f"  {cnt:3d} x {fp:55s} pads {pad:7.1f}  courtyards {cy:7.1f} mm2")
        tp += pad
        tc += cy
    free = free_area()
    print(f"area_budget: side B parts: pad boxes {tp:.0f} mm2, courtyards {tc:.0f} mm2")
    print(f"area_budget: side B free of bars and clamp circles: {free:.0f} mm2 of {W * H:.0f}")
    print(f"area_budget: fill {100 * tp / free:.0f} % by pad boxes, {100 * tc / free:.0f} % by courtyards")


main()
