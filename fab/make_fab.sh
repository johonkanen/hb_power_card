#!/usr/bin/env bash
# JLCPCB fabrication + assembly outputs from kicad/hb_card.kicad_pcb (one board, two populations):
#   OUT/hb_card_gerber.zip          the upload for the PCB order (4 copper layers, mask, paste, silk, outline, drills)
#   OUT/gerber/                     the same files unzipped
#   OUT/pos.csv                     KiCad position file (all parts)
#   OUT/via_in_pad.txt              vias whose drill touches a same-net pad (fab/via_in_pad.py): order "via in pad"
#   OUT/jlc_bom.csv, OUT/jlc_cpl.csv   JLC assembly, the same for all six cards (stops if the two populations differ)
#   OUT/hand_fit_standard.csv, OUT/hand_fit_dab.csv   the parts JLC does not place, per population (DAB: + J4)
#   OUT/README.md                   order settings (copied from fab/ORDER.md)
# OUT is fab/out (not committed) and the only copy (user 2026-12-29). DEST=/some/dir fab/make_fab.sh copies it there too:
# everything in that folder is deleted first.
# Run tools/check_all.sh first: this script does not run the DRC.
set -eu
cd "$(dirname "$0")/.."
CLI=tools/p2k/bin/kicad-cli
PCB=kicad/hb_card.kicad_pcb
OUT=fab/out
DEST=${DEST-}
python3 fab/bom.py --check >/dev/null || { echo "make_fab: fab/bom_*.csv out of date (python3 fab/bom.py)"; exit 1; }
rm -rf "$OUT"; mkdir -p "$OUT/gerber"
tools/p2k/bin/kipy fab/via_in_pad.py "$OUT/via_in_pad.txt" 2>&1 | grep -v "Debug:"
[ "${PIPESTATUS[0]}" = 0 ] || { echo "make_fab: fab/via_in_pad.py failed"; exit 1; }
$CLI pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.SilkS,B.SilkS,Edge.Cuts \
    --subtract-soldermask --check-zones -o "$OUT/gerber/" "$PCB" >/dev/null
$CLI pcb export drill --format excellon --drill-origin absolute --excellon-units mm \
    --excellon-separate-th -o "$OUT/gerber/" "$PCB" >/dev/null
(cd "$OUT/gerber" && zip -q -r ../hb_card_gerber.zip .)
$CLI pcb export pos --side both --format csv --units mm --exclude-dnp -o "$OUT/pos.csv" "$PCB" >/dev/null
for v in standard dab; do
    python3 fab/make_jlc.py $v "$OUT/$v"
    python3 fab/make_cpl.py "$OUT/pos.csv" "$OUT/$v/jlc_bom.csv" "$OUT/$v/jlc_cpl.csv"
    mv "$OUT/$v/hand_fit.csv" "$OUT/hand_fit_$v.csv"
done
diff -r "$OUT/standard" "$OUT/dab" || { echo "make_fab: the populations need different JLC files"; exit 1; }
mv "$OUT/standard/jlc_bom.csv" "$OUT/standard/jlc_cpl.csv" "$OUT/"; rm -r "$OUT/standard" "$OUT/dab"
cp fab/ORDER.md "$OUT/README.md"
REV="$(git rev-parse --short HEAD)$(git diff --quiet -- kicad fab || echo " + uncommitted changes")"
echo "Generated from hb_power_card commit $REV on $(date -I)." > "$OUT/SOURCE.txt"
echo "make_fab: from commit $REV"
echo "make_fab: $(ls "$OUT/gerber" | wc -l) gerber/drill files -> $OUT/hb_card_gerber.zip"
if [ -n "$DEST" ]; then
    mkdir -p "$DEST"; rm -rf "${DEST:?}"/*; cp -r "$OUT"/. "$DEST"/
    echo "make_fab: copied to $DEST"
fi
