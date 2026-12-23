#!/usr/bin/env python3
"""Bring the parts of kicad/hb_card.kicad_pcb up to tools/parts.py without touching the copper (kipy):
value, DNP mark and the Fit / MPN / Note fields.

  tools/p2k/bin/kicad_env.sh tools/p2k/bin/kipy tools/update_board.py
"""
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import parts  # noqa: E402

PCB = os.path.join(ROOT, "kicad", "hb_card.kicad_pcb")
board = pcbnew.LoadBoard(PCB)
n = 0
for ref, sym, val, fp_id, fit, mpn, note in parts.PARTS:
    fp = board.FindFootprintByReference(ref)
    if sym == "HOLE" or fp is None:
        continue
    want = {"Fit": fit or "-", "MPN": mpn, "Note": note}
    old = (fp.GetValue(), fp.IsDNP(), {k: fp.GetFieldText(k) if fp.HasField(k) else None for k in want})
    if val != old[0]:
        fp.SetValue(val)
    if fp.IsDNP() != (not fit):
        fp.SetDNP(not fit)
    for k, v in want.items():
        if old[2][k] is not None and old[2][k] != v:
            fp.SetField(k, v)
    new = (fp.GetValue(), fp.IsDNP(), {k: fp.GetFieldText(k) if fp.HasField(k) else None for k in want})
    if new != old:
        n += 1
        print(f"update_board: {ref}: {old[0]} -> {new[0]}, DNP {new[1]}, {new[2]}")
if n:
    pcbnew.SaveBoard(PCB, board)
print(f"update_board: {n} parts changed")
