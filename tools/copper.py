#!/usr/bin/env python3
"""Planes, pours and power vias of the card (tools/copper_data.py) onto the placed board, the net classes into the
project file and the insulation rules into kicad/hb_card.kicad_dru (run with tools/p2k/bin/kipy, after
build_board.py). Zones are filled later by kicad-cli (tools/fill.sh): only that fill keeps the custom rules.
"""
import json
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import copper_data as CD  # noqa: E402
import placement as PL  # noqa: E402

BOARD = os.path.join(ROOT, "kicad", "hb_card.kicad_pcb")
CLASS = {"DCP": "DCP", "MID": "MID", "SW": "SW"}      # group -> net class (DCN = Default)

DRU = """(version 1)
# Insulation groups of the half-bridge card (CARD_REV1_PLAN.md section 6; written by tools/copper.py).
# Net classes: DCP = DC+, SW = switch node with the HS gate drive and the ADuM7701 input side, MID = bank
# midpoint, Default = DC- with GND, the CTRL nets, the LS gate drive and the transformer primary.
# Pad to pad is left to tools/check_place.py (the gap under a part is the package gap).
{rules}
(rule "clamp screws are PE"
  (constraint hole_clearance (min {pe}mm))
  (condition "A.Pad_Type == 'NPTH, mechanical'"))
(rule "power copper to the card edge"
  (constraint edge_clearance (min 1.0mm))
  (condition "A.NetName == 'DC+' || A.NetName == 'DC-' || A.NetName == 'SW' || A.NetName == 'SW_T' || A.NetName == 'MID'"))
"""


def mm(v):
    return pcbnew.FromMM(float(v))


def K(x, h):
    return pcbnew.VECTOR2I(mm(PL.W - x), mm(PL.H - h))


def rules():
    out = []
    names = {"DCP": "DCP", "SW": "SW", "MID": "MID", "DCN": "Default"}
    groups = list(names)
    for i, a in enumerate(groups):
        for b in groups[i + 1:]:
            for where, outer in (("outer", True), ("inner", False)):
                g = PL.gap(a, b, outer)
                ca, cb = names[a], names[b]
                out.append(f'(rule "{a}-{b} {where}"\n  (layer {where})\n  (constraint clearance (min {g}mm))\n'
                           f'  (condition "((A.NetClass == \'{ca}\' && B.NetClass == \'{cb}\') || (A.NetClass == \'{cb}\' && '
                           f'B.NetClass == \'{ca}\')) && !(A.Type == \'Pad\' && B.Type == \'Pad\')"))')
    # T1: the LS winding end on pin 5 and the HS winding end on pin 8 are neighbours on the bobbin, 1.3 mm between the
    # pads. A track leaving pad 8 cannot be further from pad 5 than the pad itself is (later rules win in KiCad).
    out.append('(rule "T1 pin row"\n  (constraint clearance (min 1.3mm))\n'
               '  (condition "(A.NetName == \'HS_TA\' && B.NetName == \'LS_TB\') || (A.NetName == \'LS_TB\' && B.NetName == \'HS_TA\')"))')
    pe = PL.PE_GAP + (PL.HOLE_PE_D - 2.7) / 2
    return DRU.format(rules="\n".join(out), pe=f"{pe:.2f}")


def project(nets):
    path = os.path.join(ROOT, "kicad", "hb_card.kicad_pro")
    pro = json.load(open(path))
    ns = pro["net_settings"]
    base = dict(ns["classes"][0])
    ns["classes"] = [base] + [dict(base, name=c, priority=i) for i, c in enumerate(sorted(set(CLASS.values())))]
    ns["netclass_patterns"] = [{"netclass": CLASS[PL.group(n)], "pattern": n} for n in sorted(nets) if PL.group(n) in CLASS]
    pro["board"]["design_settings"].setdefault("rule_severities", {})["courtyards_overlap"] = "ignore"
    with open(path, "w") as f:
        json.dump(pro, f, indent=2)
        f.write("\n")


def main():
    pcbnew.KIID.SeedGenerator(4102)
    board = pcbnew.LoadBoard(BOARD)
    netinfo = board.GetNetsByName()
    nets = [str(n) for n in netinfo.keys() if str(n)]
    for name, layer, net, rects, prio in CD.ZONES:
        for k, (x0, h0, x1, h1) in enumerate(rects):
            z = pcbnew.ZONE(board)
            z.SetLayer(board.GetLayerID(layer))
            z.SetNet(board.FindNet(net))
            z.SetZoneName(name if len(rects) == 1 else f"{name} {k + 1}")
            o = z.Outline()
            o.NewOutline()
            for x, h in ((x0, h0), (x1, h0), (x1, h1), (x0, h1)):
                o.Append(K(x, h))
            z.SetLocalClearance(mm(0.2))
            z.SetMinThickness(mm(0.2))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
            z.SetAssignedPriority(prio)
            board.Add(z)
    d, drill = CD.POWER_VIA
    for net, x, h in CD.VIAS:
        assert not any(a <= x <= c and b <= h <= e for a, b, c, e in CD.FEET), f"via under a bar foot: {net} {x} {h}"
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(K(x, h))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetWidth(pcbnew.F_Cu, mm(d))
        v.SetDrill(mm(drill))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(board.FindNet(net))
        board.Add(v)
    for net, x, h in CD.SIGNAL_VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(K(x, h))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetWidth(pcbnew.F_Cu, mm(0.6))
        v.SetDrill(mm(0.3))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(board.FindNet(net))
        board.Add(v)
    for net, layer, w, x0, h0, x1, h1 in CD.TRACKS:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(K(x0, h0))
        t.SetEnd(K(x1, h1))
        t.SetWidth(mm(w))
        t.SetLayer(board.GetLayerID(layer))
        t.SetNet(board.FindNet(net))
        board.Add(t)
    pcbnew.SaveBoard(BOARD, board)
    open(os.path.join(ROOT, "kicad", "hb_card.kicad_dru"), "w").write(rules())
    project(nets)
    print(f"copper: {len(CD.ZONES)} zones, {len(CD.VIAS)} power vias, {len(CD.TRACKS)} lane tracks, rules and net classes written")


main()
