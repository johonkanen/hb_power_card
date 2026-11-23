#!/usr/bin/env bash
# Run every check of the card. Exit status is non-zero if any step fails.
set -u
cd "$(dirname "$0")/.."
fail=0
step() { echo "== $1"; shift; "$@" || { echo "!! FAILED: $*"; fail=1; }; }
E=tools/p2k/bin/kicad_env.sh
step "KiCad environment" tools/p2k/bin/kipy -c "import pcbnew; v = pcbnew.GetBuildVersion(); print('pcbnew', v); assert v.startswith('10.0.7'), v"
step "Parts table outputs up to date" python3 tools/parts.py --check
step "Symbol library up to date" python3 tools/gen_symbols.py --check
step "Footprint library up to date" python3 tools/gen_footprints.py --check
step "Sheets up to date" tools/p2k/bin/p2k sheets --check
step "ERC" tools/p2k/bin/p2k erc
step "BOMs up to date" python3 fab/bom.py --check
step "Placement and insulation clearances (plan section 6)" $E tools/p2k/bin/kipy tools/check_place.py
step "Zone refill and DRC report" tools/fill.sh
step "DRC with schematic parity" tools/p2k/bin/p2k drc
echo
[ $fail -eq 0 ] && echo "ALL CHECKS PASSED" || echo "SOME CHECKS FAILED"
exit $fail
