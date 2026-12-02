#!/usr/bin/env python3
"""List the vias in pads of kicad/hb_card.kicad_pcb (run with tools/p2k/bin/kipy; called by fab/make_fab.sh).

  tools/p2k/bin/kipy fab/via_in_pad.py OUT.txt

A via whose drill lies inside a pad of the same net (an SMD pad, or the ring of a through-hole pad) needs JLC's
"via in pad, filled and capped" option, else solder wicks down the via.
"""
import os
import sys

import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MM = pcbnew.ToMM


def main(out):
    b = pcbnew.LoadBoard(os.path.join(ROOT, "kicad", "hb_card.kicad_pcb"))
    pads = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads()
            if p.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_PTH)]
    lines, nvia = [], 0
    for v in b.GetTracks():
        if v.Type() != pcbnew.PCB_VIA_T:
            continue
        nvia += 1
        c = v.GetPosition()
        for ref, p in pads:
            if p.GetNetCode() != v.GetNetCode():
                continue
            hit = [L for L in (pcbnew.F_Cu, pcbnew.B_Cu) if p.IsOnLayer(L) and
                   p.GetEffectiveShape(L).Collide(pcbnew.SHAPE_CIRCLE(c, v.GetDrillValue() // 2), 0)]
            if not hit:
                continue
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and \
                    (c - p.GetPosition()).EuclideanNorm() < p.GetDrillSizeX() // 2 + v.GetDrillValue() // 2:
                continue        # in the hole of a through-hole pad: nothing to fill
            kind = "SMD" if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else "TH ring"
            lines.append(f"{ref}.{p.GetNumber()} ({kind}, {'/'.join(b.GetLayerName(L) for L in hit)}) {v.GetNetname()} "
                         f"via {MM(v.GetWidth(pcbnew.F_Cu)):.2f}/{MM(v.GetDrillValue()):.2f} at ({MM(c.x):.3f}, {MM(c.y):.3f})")
            break
    lines.sort()
    with open(out, "w") as f:
        f.write(f"# {len(lines)} of {nvia} vias are in pads (same net)\n" + "\n".join(lines) + ("\n" if lines else ""))
    refs = sorted({l.split(".")[0] for l in lines})
    print(f"via_in_pad: {len(lines)} of {nvia} vias in pads ({' '.join(refs) or 'none'}) -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
