#!/usr/bin/env python3
"""Put the through-hole EE10 transformer in T1's place on the routed board (2026-12-28): new footprint, the old T1 track ends out, new
ones in. Everything else on the board stays. Run once on the board with the bent-pin EE10 footprint, then tools/fill.sh.

  tools/p2k/bin/kicad_env.sh tools/p2k/bin/kipy tools/t1_tht.py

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
    "TR_P1": (lambda x, y: x > 19.5, [("F.Cu", .3, [(16.9, 3.3), (19.95, 3.3), (20.4, 3.75)])], []),
    "TR_P2": (lambda x, y: x > 22.1, [("F.Cu", .3, [(22.0, 2.6), (22.35, 2.6), (23.65, 1.3)])], []),
    # the LS lanes end on In1 in the pins, no vias
    "LS_TB": (lambda x, y: y < 20, [("In1.Cu", .2, [(23.1, 41.6), (23.1, 5.6), (31.15, 5.6), (31.15, 1.3)])], []),
    "LS_KS": (lambda x, y: y < 20 and x > 22.6, [("In1.Cu", .2, [(22.7, 42.4), (22.7, 4.8), (28.65, 4.8), (28.65, 1.3)])], []),
    "LS_TA": (lambda x, y: y < 20 and x > 22.2, [("In1.Cu", .2, [(22.3, 41.2), (22.3, 4.0), (26.15, 4.0), (26.15, 1.3)])], []),
    # the two In2 lanes beside pin 1 turn off earlier
    "15V": (lambda x, y: x > 22.7 and y < 5, [("In2.Cu", .2, [(22.8, 42.0), (22.8, 2.33), (21.65, 1.18), (21.4, 0.8)])], []),
    "PWM_TRANS": (lambda x, y: x > 22.3 and y < 5, [("In2.Cu", .2, [(22.4, 42.4), (22.4, 2.5), (22.0, 2.1), (21.4, 2.1)])], []),
    # HS: over the pins, the outermost pin to the outermost lane
    "HS_KS": (lambda x, y: y < 14.3, [("B.Cu", .25, [(31.15, 11.7), (31.15, 9.7), (24.3, 9.7), (21.8, 12.2), (21.8, 21.7)])], []),
    "HS_TB": (lambda x, y: y < 14.4, [("B.Cu", .2, [(28.65, 11.7), (28.65, 10.2), (24.7, 10.2), (23.0, 11.9), (23.0, 20.1)])], []),
    "HS_TA": (lambda x, y: y < 15.7, [("B.Cu", .2, [(26.15, 11.7), (23.6, 14.25), (23.6, 20.4)])], []),
}
board = pcbnew.LoadBoard(PCB)
old = board.FindFootprintByReference("T1")
if "EE10_THT7" in old.GetFPIDAsString():
    sys.exit("t1_tht: T1 has the through-hole footprint already")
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
    print(f"t1_tht: {net}: {n} old pieces out")
pcbnew.SaveBoard(PCB, board)
