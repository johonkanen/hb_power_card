#!/usr/bin/env bash
# JLCPCB fabrication and assembly outputs from kicad/hb_card.kicad_pcb, all in fab/out/ (not committed):
#   gerber/                  Gerbers (4 copper layers, mask, paste, silk, outline) + Excellon drills (PTH, NPTH)
#   hb_card_gerber.zip       the upload for the PCB order
#   cpl_<variant>.csv        assembly CPL per population variant (standard, dab), from fab/cpl.py
#   jlc_bom_<variant>.csv    the matching assembly BOM in JLC's upload format
#   via_in_pad.txt           the vias in pads (order "via in pad, filled and capped" if any), from fab/via_in_pad.py
# The Gerbers are plotted with the zones refilled in memory (--check-zones); the board file is not changed.
# Run tools/check_all.sh first: this script does not run the DRC.
set -eu
cd "$(dirname "$0")/.."
CLI=tools/p2k/bin/kicad-cli
PCB=kicad/hb_card.kicad_pcb
OUT=fab/out
rm -rf "$OUT"; mkdir -p "$OUT/gerber"
python3 fab/bom.py --check
tools/p2k/bin/kipy fab/via_in_pad.py "$OUT/via_in_pad.txt" 2>&1 | grep -v "Debug:"
[ "${PIPESTATUS[0]}" = 0 ] || { echo "make_fab: fab/via_in_pad.py failed"; exit 1; }
$CLI pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.SilkS,B.SilkS,Edge.Cuts \
    --subtract-soldermask --check-zones -o "$OUT/gerber/" "$PCB" >/dev/null
$CLI pcb export drill --format excellon --drill-origin absolute --excellon-units mm \
    --excellon-separate-th -o "$OUT/gerber/" "$PCB" >/dev/null
(cd "$OUT/gerber" && zip -q -r ../hb_card_gerber.zip .)
$CLI pcb export pos --side both --format csv --units mm -o "$OUT/pos.csv" "$PCB" >/dev/null
python3 fab/cpl.py "$OUT/pos.csv" "$OUT"
echo "make_fab: from commit $(git rev-parse --short HEAD)$(git diff --quiet -- kicad tools/parts.py fab/stock_*.csv || echo " + uncommitted changes")"
echo "make_fab: $(ls "$OUT/gerber" | wc -l) gerber/drill files -> $OUT/hb_card_gerber.zip"
