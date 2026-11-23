#!/usr/bin/env bash
# Route the signals of the placed board with its drawn copper (after build_board.py and copper.py).
set -eu
cd "$(dirname "$0")/.."
tools/p2k/bin/kicad_env.sh tools/p2k/bin/kipy tools/route_io.py export
python3 -u tools/route.py "$@" | tee reports/route.log
tools/p2k/bin/kicad_env.sh tools/p2k/bin/kipy tools/route_io.py import
