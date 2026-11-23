#!/usr/bin/env python3
"""Board side of tools/route.py (run with tools/p2k/bin/kipy):
  route_io.py export   pads and vias of kicad/hb_card.kicad_pcb in the card frame -> build/route_geom.json
  route_io.py import   tracks and vias of build/route_out.json onto the board
"""
import json
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import placement as PL  # noqa: E402

BOARD = os.path.join(ROOT, "kicad", "hb_card.kicad_pcb")
GEOM = os.path.join(ROOT, "build", "route_geom.json")
OUT = os.path.join(ROOT, "build", "route_out.json")


def C(p):
    return PL.W - p.x / 1e6, PL.H - p.y / 1e6


def K(x, h):
    return pcbnew.VECTOR2I(pcbnew.FromMM(PL.W - x), pcbnew.FromMM(PL.H - h))


def export(board):
    pads, vias = [], []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue
            bb = p.GetBoundingBox()
            x0, h0 = C(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
            x1, h1 = C(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop()))
            tht = p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
            d = dict(ref=fp.GetReference(), num=p.GetNumber(), net=p.GetNetname(), smd=not tht,
                     layers=[0, 1, 2, 3] if tht else ([3] if fp.IsFlipped() else [0]), rect=None, circle=None)
            if p.GetShape() == pcbnew.PAD_SHAPE_CIRCLE:
                cx, ch = C(p.GetPosition())
                d["circle"] = [cx, ch, p.GetSize().x / 2e6]
            else:
                d["rect"] = [x0, h0, x1, h1]
            pads.append(d)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            cx, ch = C(t.GetPosition())
            vias.append(dict(net=t.GetNetname(), x=cx, h=ch, r=t.GetWidth(pcbnew.F_Cu) / 2e6))
    os.makedirs(os.path.dirname(GEOM), exist_ok=True)
    json.dump(dict(pads=pads, vias=vias), open(GEOM, "w"))
    print(f"route_io: {len(pads)} pads, {len(vias)} vias exported")


def imp(board):
    pcbnew.KIID.SeedGenerator(4103)
    d = json.load(open(OUT))
    ni = board.GetNetsByName()
    for net, w, layer, x0, h0, x1, h1 in d["tracks"]:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(K(x0, h0))
        t.SetEnd(K(x1, h1))
        t.SetWidth(pcbnew.FromMM(w))
        t.SetLayer(board.GetLayerID(layer))
        t.SetNet(ni[net])
        board.Add(t)
    for net, x, h in d["vias"]:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(K(x, h))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetWidth(pcbnew.F_Cu, pcbnew.FromMM(d["via"][0]))
        v.SetDrill(pcbnew.FromMM(d["via"][1]))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(ni[net])
        board.Add(v)
    pcbnew.SaveBoard(BOARD, board)
    print(f"route_io: {len(d['tracks'])} segments, {len(d['vias'])} vias imported")


b = pcbnew.LoadBoard(BOARD)
export(b) if sys.argv[1] == "export" else imp(b)
