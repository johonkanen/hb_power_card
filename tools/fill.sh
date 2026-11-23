#!/usr/bin/env bash
# Refill the zones of kicad/hb_card.kicad_pcb with kicad-cli (keeps the custom rules) and write the DRC report
# reports/drc.json (with schematic parity). The verdict is tools/p2k/bin/p2k drc.
set -u
cd "$(dirname "$0")/.."
mkdir -p reports
tools/p2k/bin/kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all --format json \
    -o reports/drc.json kicad/hb_card.kicad_pcb >/dev/null || exit 1
python3 - <<'PY'
import json, collections
d = json.load(open("reports/drc.json"))
c = collections.Counter((v["type"], v["severity"]) for v in d["violations"])
print(f"fill: {len(d['violations'])} violations, {len(d.get('unconnected_items', []))} unconnected, {len(d.get('schematic_parity', []))} parity")
for (t, s), n in sorted(c.items(), key=lambda kv: -kv[1]):
    print(f"fill:   {n:4d} {s:8s} {t}")
PY
