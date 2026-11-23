#!/usr/bin/env python3
"""Build kicad/hb_card.kicad_pcb from the schematic netlist and tools/placement.py (run with
tools/p2k/bin/kipy; fixed KIID seed, so the result is reproducible).

  tools/p2k/bin/kipy tools/build_board.py [--out FILE]

Card frame (CARD_REV1_PLAN.md section 5): origin at the bottom-left corner seen from side B, x to
the right, h upwards, mm. Side A = F.Cu (the TOLTs, towards the heatsink), side B = B.Cu. KiCad
looks at side A, so KiCad (X, Y) = (33 - x, 58 - h); the auxiliary origin is the card origin.
Rotations in the placement table are counter-clockwise as seen on the part's own side.
Parts without a placement are parked in a grid beside the board (X > 40) and reported.
"""
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "p2k"))
PL = __import__("placement_fit_study" if os.environ.get("P2K_FIT") else "placement")  # noqa: E402
from p2k import pcb  # noqa: E402

W, H = PL.W, PL.H
STD = os.path.join(os.environ.get("KICAD_MOUNT", ""), "share", "kicad", "footprints")
RULES = dict(clearance=0.2, track=0.2, via=0.6, via_drill=0.3, min_track=0.2, min_via=0.6, min_drill=0.3,
             min_annular=0.13, hole_clearance=0.25, hole_to_hole=0.5, edge_clearance=0.3)


def mm(v):
    return pcbnew.FromMM(float(v))


def K(x, h):
    """Card frame -> KiCad point."""
    return pcbnew.VECTOR2I(mm(W - x), mm(H - h))


def load_fp(fpid):
    lib, name = fpid.split(":", 1)
    d = os.path.join(ROOT, "lib", "hb_card.pretty") if lib == "hb_card" else os.path.join(STD, lib + ".pretty")
    fp = pcbnew.FootprintLoad(d, name)
    if fp is None:
        sys.exit(f"build_board: cannot load footprint {fpid}")
    fp.SetFPID(pcbnew.LIB_ID(pcbnew.UTF8(lib), pcbnew.UTF8(name)))
    return fp


def setup(board):
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(RULES["min_track"])
    ds.m_ViasMinSize = mm(RULES["min_via"])
    ds.m_ViasMinAnnularWidth = mm(RULES["min_annular"])
    ds.m_MinThroughDrill = mm(RULES["min_drill"])
    ds.m_MinClearance = mm(RULES["clearance"])
    ds.m_HoleClearance = mm(RULES["hole_clearance"])
    ds.m_HoleToHoleMin = mm(RULES["hole_to_hole"])
    ds.m_CopperEdgeClearance = mm(RULES["edge_clearance"])
    ds.SetAuxOrigin(K(0, 0))
    ds.SetGridOrigin(K(0, 0))
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(RULES["clearance"]))
    nc.SetTrackWidth(mm(RULES["track"]))
    nc.SetViaDiameter(mm(RULES["via"]))
    nc.SetViaDrill(mm(RULES["via_drill"]))
    pts = [K(0, 0), K(W, 0), K(W, H), K(0, H)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetStart(a)
        s.SetEnd(b)
        s.SetWidth(mm(0.1))
        board.Add(s)


def draw_guides(board):
    """Press-bar strips and feet on Dwgs.User / Cmts.User (drawing only)."""
    def rect(x0, h0, x1, h1, layer):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_RECT)
        s.SetLayer(layer)
        s.SetStart(K(x0, h0))
        s.SetEnd(K(x1, h1))
        s.SetWidth(mm(0.1))
        board.Add(s)
    for hc in (PL.LS_C, PL.HS_C):
        rect(PL.BAR_X0, hc - PL.BAR_W / 2, PL.BAR_X1, hc + PL.BAR_W / 2, pcbnew.Dwgs_User)
        rect(W / 2 - PL.FOOT_W / 2, hc - PL.FOOT_H / 2, W / 2 + PL.FOOT_W / 2, hc + PL.FOOT_H / 2, pcbnew.Cmts_User)


def main():
    a = sys.argv[1:]
    out = a[a.index("--out") + 1] if "--out" in a else pcb.board_file()
    pcbnew.KIID.SeedGenerator(4101)
    comps, nets = pcb.export_netlist()
    pin_net = {(ref, pin): name for name, nodes in nets.items() for ref, pin in nodes}
    board = pcbnew.NewBoard(out)
    setup(board)
    draw_guides(board)
    netinfo = {}
    for name in sorted(nets):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        netinfo[name] = ni
    parked = []
    for ref in sorted(comps):
        cm = comps[ref]
        fp = load_fp(cm["footprint"])
        fp.SetReference(ref)
        fp.SetValue(cm["value"])
        fp.SetPath(pcbnew.KIID_PATH(cm["sheet_tstamps"] + cm["tstamps"][0]))
        fp.SetSheetname(cm["sheetname"])
        fp.SetSheetfile(cm["sheetfile"])
        if cm["dnp"]:
            fp.SetDNP(True)
        for k, v in cm["fields"].items():
            if k in ("Fit", "MPN", "Note"):
                fp.SetField(k, v)
                fp.GetField(k).SetVisible(False)
        fp.Value().SetVisible(False)
        fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(cm["fields"].get("Description", ""))
        fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(cm["fields"].get("Datasheet", ""))
        board.Add(fp)
        if ref in PL.PLACE:
            x, h, rot, side = PL.PLACE[ref]
            pos = K(x, h)
        else:
            i = len(parked)
            parked.append(ref)
            side, rot = "A", 0
            pos = pcbnew.VECTOR2I(mm(45 + 12 * (i % 6)), mm(6 + 9 * (i // 6)))
        fp.SetPosition(pos)
        if side == "B":
            fp.Flip(pos, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            fp.SetOrientationDegrees(180 - rot)   # a flipped footprint at 0 shows its top view turned by 180
        else:
            fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            net = pin_net.get((ref, pad.GetNumber()))
            if net is not None:
                pad.SetNet(netinfo[net])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pcbnew.SaveBoard(out, board)
    print(f"build_board: {len(comps)} footprints, {len(parked)} not placed"
          + (": " + " ".join(parked) if parked else "") + f" -> {os.path.relpath(out, ROOT)}")


main()
