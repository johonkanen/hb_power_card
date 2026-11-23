#!/usr/bin/env python3
"""Renders of the card for review: one PNG per view into reports/render/ (kicad-cli SVG export,
rasterised by p2k.render_sheet). Side B and the inner layers are mirrored so that every picture is
seen from side B except side A itself.

  python3 tools/render.py [--board FILE] [--prefix NAME] [--ppm 24]
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "p2k"))
from p2k.render_sheet import svg_to_png  # noqa: E402

VIEWS = [("sideA", "F.Cu,F.SilkS,F.Fab,Dwgs.User,Cmts.User,Edge.Cuts", False),
         ("In1", "In1.Cu,Edge.Cuts", True), ("In2", "In2.Cu,Edge.Cuts", True),
         ("sideB", "B.Cu,B.SilkS,B.Fab,Dwgs.User,Cmts.User,Edge.Cuts", True)]


def main():
    a = sys.argv[1:]
    board = a[a.index("--board") + 1] if "--board" in a else os.path.join(ROOT, "kicad", "hb_card.kicad_pcb")
    prefix = a[a.index("--prefix") + 1] if "--prefix" in a else "card"
    ppm = float(a[a.index("--ppm") + 1]) if "--ppm" in a else 24
    cli = os.path.join(ROOT, "tools", "p2k", "bin", "kicad-cli")
    out = os.path.join(ROOT, "reports", "render")
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        for name, layers, mirror in VIEWS:
            svg = os.path.join(td, name + ".svg")
            cmd = [cli, "pcb", "export", "svg", "--mode-single", "-l", layers, "--page-size-mode", "2",
                   "--exclude-drawing-sheet", "-o", svg, board] + (["--mirror"] if mirror else [])
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(r.stdout + r.stderr)
            png = os.path.join(out, f"{prefix}_{name}.png")
            import re
            m = re.search(r'width="([\d.]+)mm"', open(svg).read())
            svg_to_png(svg, png, int(float(m.group(1)) * ppm))
            print(f"render: {os.path.relpath(png, ROOT)}")


main()
