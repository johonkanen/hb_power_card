#!/usr/bin/env python3
"""Placement and clearance check of the board (run with tools/p2k/bin/kipy), CARD_REV1_PLAN.md section 6.

  tools/p2k/bin/kipy tools/check_place.py [--board FILE] [-v]

Checks, on the pads of the placed footprints (a through-hole pad counts on both sides):
  1. insulation groups (tools/placement.py group / gap): 2.5 mm between pads of different groups on an outer
     layer (MID to DC+ / DC-: 1.5 mm); pads of one part are exempt (package gap), and so are two parts that
     bridge the same two groups (capacitors side by side: their own pad gap is the smaller one anyway);
  2. clamp holes: every pad at least 2.5 mm from the 5.5 mm circle;
  3. card edge: pads of DC+, DC-, SW, SW_T, MID at least 1.0 mm from the edge, others 0.3 mm;
  4. press-bar strips: no side-B part body (F.Fab / B.Fab box of a flipped part) inside a strip;
  5. parts on one side do not overlap: body (Fab outline) and pads of one part against those of another,
     0.15 mm apart at least, pads of one net excepted (the KiCad courtyards do overlap: dense placement, accepted in the DRC);
  6. side A: only parts up to 1.75 mm high (by footprint), side-B height <= 18 mm is by the parts list.
Pads are taken as their bounding boxes, round pads as circles.
"""
import math
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import placement as PL  # noqa: E402

POWER = {"DC+", "DC-", "SW", "SW_T", "MID"}
LOW_B_OK = ()
LOW_A = ("R_0", "R_1", "C_0", "C_1206", "D_SOD", "D_0603", "SOT-23", "SOIC-8_3.9", "Infineon_PG-HDSOP", "ClampHole")


def C(p):
    """KiCad point -> card frame (mm)."""
    return PL.W - p.x / 1e6, PL.H - p.y / 1e6


class Pad:
    def __init__(self, fp, pad):
        self.ref, self.num, self.net = fp.GetReference(), pad.GetNumber(), pad.GetNetname()
        bb = pad.GetBoundingBox()
        x0, h0 = C(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
        x1, h1 = C(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop()))
        self.box = (x0, h0, x1, h1)
        self.round = pad.GetShape() == pcbnew.PAD_SHAPE_CIRCLE
        self.c = C(pad.GetPosition())
        self.r = pad.GetSize().x / 2e6
        tht = pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
        self.sides = "AB" if tht else ("B" if fp.IsFlipped() else "A")
        self.npth = pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH


def dist(a, b):
    if a.round and b.round:
        return math.hypot(a.c[0] - b.c[0], a.c[1] - b.c[1]) - a.r - b.r
    if a.round or b.round:
        r, q = (a, b) if a.round else (b, a)
        dx = max(q.box[0] - r.c[0], 0, r.c[0] - q.box[2])
        dy = max(q.box[1] - r.c[1], 0, r.c[1] - q.box[3])
        return math.hypot(dx, dy) - r.r
    dx = max(a.box[0] - b.box[2], b.box[0] - a.box[2], 0)
    dy = max(a.box[1] - b.box[3], b.box[1] - a.box[3], 0)
    return math.hypot(dx, dy)


def pt_dist(p, x, h):
    if p.round:
        return math.hypot(p.c[0] - x, p.c[1] - h) - p.r
    dx = max(p.box[0] - x, 0, x - p.box[2])
    dy = max(p.box[1] - h, 0, h - p.box[3])
    return math.hypot(dx, dy)


def main():
    a = sys.argv[1:]
    board = pcbnew.LoadBoard(a[a.index("--board") + 1] if "--board" in a else os.path.join(ROOT, "kicad", "hb_card.kicad_pcb"))
    verbose = "-v" in a
    pads, bodies, errs = [], [], []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref not in PL.PLACE:
            continue
        side = "B" if fp.IsFlipped() else "A"
        for pad in fp.Pads():
            pads.append(Pad(fp, pad))
        fab = pcbnew.B_Fab if side == "B" else pcbnew.F_Fab
        ext = []
        for g in fp.GraphicalItems():
            if g.GetLayer() == fab and g.GetClass() == "PCB_SHAPE":
                b = g.GetBoundingBox()
                ext.append((b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()))
        shapes = [(*p.box, p.net) for p in pads if p.ref == ref and not p.npth]
        tht = [(*p.box, p.net) for p in pads if p.ref == ref and not p.npth and p.sides == "AB"]
        if tht:                          # the pins of a through-hole part are on the other side too
            bodies.append((ref + " (pins)", "A" if side == "B" else "B", tht, "ClampHole pins"))
        if ext:
            l, t, r, bt = min(e[0] for e in ext), min(e[1] for e in ext), max(e[2] for e in ext), max(e[3] for e in ext)
            x0, h0 = C(pcbnew.VECTOR2I(r, bt))
            x1, h1 = C(pcbnew.VECTOR2I(l, t))
            shapes.append((x0 + 0.06, h0 + 0.06, x1 - 0.06, h1 - 0.06, None))
        bodies.append((ref, side, shapes, str(fp.GetFPID().GetLibItemName())))
    # 1. groups
    worst = {}
    spans = {}
    for p in pads:
        if not p.npth:
            spans.setdefault(p.ref, set()).add(PL.group(p.net))
    for i, p in enumerate(pads):
        if p.npth:
            continue
        for q in pads[i + 1:]:
            if q.npth or p.ref == q.ref or not set(p.sides) & set(q.sides):
                continue
            if len(spans[p.ref]) == 2 and spans[p.ref] == spans[q.ref]:
                continue
            ga, gb = PL.group(p.net), PL.group(q.net)
            need = PL.gap(ga, gb)
            if not need:
                continue
            d = dist(p, q)
            key = tuple(sorted((ga, gb)))
            if d < worst.get(key, (99,))[0]:
                worst[key] = (d, p, q)
            if d < need - 1e-6:
                errs.append(f"group gap {d:.2f} < {need}: {p.ref}.{p.num} [{p.net}] - {q.ref}.{q.num} [{q.net}]")
    # 2. clamp holes
    rk = PL.HOLE_PE_D / 2 + PL.PE_GAP
    wh = 99
    for p in pads:
        if p.npth:
            continue
        for hr, (hx, hh) in PL.HOLES.items():
            d = pt_dist(p, hx, hh)
            wh = min(wh, d - PL.HOLE_PE_D / 2)
            if d < rk - 1e-6:
                errs.append(f"clamp {hr}: {p.ref}.{p.num} [{p.net}] is {d - PL.HOLE_PE_D / 2:.2f} mm from the PE circle (2.5)")
    # 3. edge
    for p in pads:
        if p.npth:
            continue
        e = min(p.box[0], p.box[1], PL.W - p.box[2], PL.H - p.box[3])
        need = 1.0 if p.net in POWER else 0.3
        if e < need - 1e-6:
            errs.append(f"edge: {p.ref}.{p.num} [{p.net}] {e:.2f} mm from the card edge ({need})")
    # 4. bars, 5. courtyards, 6. side A height
    for ref, side, shapes, name in bodies:
        if side == "B":
            for hc in (PL.LS_C, PL.HS_C):
                for b in shapes:
                    if b[1] < hc + PL.BAR_W / 2 - 1e-6 and b[3] > hc - PL.BAR_W / 2 + 1e-6:
                        errs.append(f"bar: {ref} h {b[1]:.2f}..{b[3]:.2f} reaches into the bar strip at {hc}")
                        break
        elif not name.startswith(LOW_A) and not ref.endswith("(pins)"):
            errs.append(f"side A: {ref} ({name}) is not a low part")
    for i, (ra, sa, sha, _) in enumerate(bodies):
        for rb, sb, shb, _ in bodies[i + 1:]:
            if sa != sb or ra[0] == "H" or rb[0] == "H" or ra.split()[0] == rb.split()[0]:
                continue
            hit = [(a_, b_) for a_ in sha for b_ in shb
                   if min(a_[2], b_[2]) - max(a_[0], b_[0]) > -0.15 and min(a_[3], b_[3]) - max(a_[1], b_[1]) > -0.15
                   and not (a_[4] and a_[4] == b_[4])]      # pads of one net may touch
            if hit:
                errs.append(f"parts overlap on side {sa}: {ra} - {rb}")
    unplaced = sorted(fp.GetReference() for fp in board.GetFootprints() if fp.GetReference() not in PL.PLACE)
    print(f"check_place: {len([b for b in bodies if not b[0].endswith('(pins)')])} parts placed, {len(unplaced)} not placed" + (": " + " ".join(unplaced) if unplaced else ""))
    for key, (d, p, q) in sorted(worst.items()):
        print(f"check_place: smallest {key[0]}-{key[1]} pad gap {d:.2f} mm ({p.ref}.{p.num} - {q.ref}.{q.num})")
    print(f"check_place: smallest pad distance to a clamp PE circle {wh:.2f} mm")
    for e in errs if verbose else errs[:40]:
        print("check_place: " + e)
    print("check_place: " + (f"FAILED, {len(errs)} findings" if errs or unplaced else "OK"))
    return 1 if errs or unplaced else 0


sys.exit(main())
