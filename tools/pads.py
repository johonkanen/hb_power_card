#!/usr/bin/env python3
"""Print the pads of the given refdes in the card frame (x, h; run with tools/p2k/bin/kipy)."""
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import placement as PL  # noqa: E402

b = pcbnew.LoadBoard(os.path.join(ROOT, "kicad", "hb_card.kicad_pcb"))
for fp in b.GetFootprints():
    if fp.GetReference() in sys.argv[1:]:
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            print(f"{fp.GetReference():4} {p.GetNumber():3} {p.GetNetname():10} x {PL.W - bb.GetRight() / 1e6:6.2f}..{PL.W - bb.GetLeft() / 1e6:6.2f}  "
                  f"h {PL.H - bb.GetBottom() / 1e6:6.2f}..{PL.H - bb.GetTop() / 1e6:6.2f}")
