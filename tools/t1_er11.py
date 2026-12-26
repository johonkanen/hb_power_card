#!/usr/bin/env python3
"""Put the ER 11/5 transformer in T1's place on the routed board (2026-12-26): new footprint, the old T1 track ends out, new
ones in. Everything else on the board stays. Run once on the board with the EP7 footprint, then tools/fill.sh.

  tools/p2k/bin/kicad_env.sh tools/p2k/bin/kipy tools/t1_er11.py

KiCad frame, mm (card frame of tools/copper_data.py: x = 33 - X, h = 58 - Y)."""
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "p2k")]
import placement as PL  # noqa: E402
from p2k import pcb  # noqa: E402

PCB = os.path.join(ROOT, "kicad", "hb_card.kicad_pcb")
mm, MM = pcbnew.FromMM, pcbnew.ToMM
# net: (test for the old track ends that go, new tracks (layer, width, points), new vias)
NEW = {
    "TR_P1": (lambda x, y: x > 23.6, [("F.Cu", .3, [(16.9, 3.3), (23.5, 3.3)]), ("B.Cu", .3, [(23.5, 3.3), (23.5, 2.9), (22.4, 1.8), (22.4, 1.0)])], [(23.5, 3.3)]),
    "TR_P2": (lambda x, y: x > 22.1, [("F.Cu", .3, [(22.0, 2.6), (24.6, 2.6)]), ("B.Cu", .3, [(24.6, 2.6), (24.4, 2.4), (24.4, 1.0)])], [(24.6, 2.6)]),
    "LS_TB": (lambda x, y: y < 20, [("In1.Cu", .2, [(23.1, 41.6), (23.1, 5.6), (26.4, 5.6)]), ("B.Cu", .2, [(26.4, 5.6), (26.4, 1.0)])], [(26.4, 5.6)]),
    "LS_KS": (lambda x, y: y < 20 and x > 22.8, [("In1.Cu", .2, [(22.7, 4.8), (28.4, 4.8)]), ("B.Cu", .2, [(28.4, 4.8), (28.4, 1.0)])], [(28.4, 4.8)]),
    "LS_TA": (lambda x, y: y < 20 and x > 22.4, [("In1.Cu", .2, [(22.3, 4.0), (30.4, 4.0)]), ("B.Cu", .2, [(30.4, 4.0), (30.4, 1.0)])], [(30.4, 4.0)]),
    "HS_KS": (lambda x, y: y < 13.0, [("B.Cu", .25, [(22.4, 12.3), (22.4, 12.9), (21.8, 13.5), (21.8, 21.7)])], []),
    "HS_TB": (lambda x, y: y < 14.2, [("B.Cu", .2, [(24.4, 12.3), (24.4, 12.9), (23.0, 14.3)])], []),
    "HS_TA": (lambda x, y: y < 14.7, [("B.Cu", .2, [(26.4, 12.3), (26.3, 12.3), (23.6, 15.0), (23.6, 20.4)])], []),
}
board = pcbnew.LoadBoard(PCB)
old = board.FindFootprintByReference("T1")
if "ER11" in old.GetFPIDAsString():
    sys.exit("t1_er11: T1 is the ER 11/5 already")
comps, nets = pcb.export_netlist()
cm = comps["T1"]
pin = {p: n for n, nodes in nets.items() for r, p in nodes if r == "T1"}
lib, name = cm["footprint"].split(":")
fp = pcbnew.FootprintLoad(os.path.join(ROOT, "lib", "hb_card.pretty"), name)
fp.SetFPID(pcbnew.LIB_ID(pcbnew.UTF8(lib), pcbnew.UTF8(name)))
fp.SetReference("T1")
fp.SetValue(cm["value"])
fp.SetPath(old.GetPath())
fp.SetSheetname(cm["sheetname"])
fp.SetSheetfile(cm["sheetfile"])
for k, v in cm["fields"].items():
    if k in ("Fit", "MPN", "Note"):
        fp.SetField(k, v)
        fp.GetField(k).SetVisible(False)
fp.Value().SetVisible(False)
fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(cm["fields"].get("Description", ""))
fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(cm["fields"].get("Datasheet", ""))
x, h, rot, side = PL.PLACE["T1"]
pos = pcbnew.VECTOR2I(mm(PL.W - x), mm(PL.H - h))
board.Add(fp)
fp.SetPosition(pos)
fp.Flip(pos, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
fp.SetOrientationDegrees(180 - rot)
for p in fp.Pads():
    p.SetNet(board.FindNet(pin[p.GetNumber()]))
board.Delete(old)
for net, (gone, tracks, vias) in NEW.items():
    ni = next(n for name, n in board.GetNetsByName().items() if str(name).split("/")[-1] == net)
    n = 0
    for t in list(board.GetTracks()):
        if t.GetNetCode() != ni.GetNetCode():
            continue
        ends = [t.GetPosition()] if t.Type() == pcbnew.PCB_VIA_T else [t.GetStart(), t.GetEnd()]
        if any(gone(MM(e.x), MM(e.y)) for e in ends):
            board.Delete(t)
            n += 1
    for layer, w, pts in tracks:
        for a, b in zip(pts, pts[1:]):
            s = pcbnew.PCB_TRACK(board)
            s.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1])))
            s.SetEnd(pcbnew.VECTOR2I(mm(b[0]), mm(b[1])))
            s.SetLayer(board.GetLayerID(layer))
            s.SetWidth(mm(w))
            s.SetNet(ni)
            board.Add(s)
    for vx, vy in vias:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(mm(vx), mm(vy)))
        v.SetWidth(mm(0.6))
        v.SetDrill(mm(0.3))
        v.SetNet(ni)
        board.Add(v)
    print(f"t1_er11: {net}: {n} old pieces out")
pcbnew.SaveBoard(PCB, board)
