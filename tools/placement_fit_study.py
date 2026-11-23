"""Fit study (STATUS.md 2026-11-23): the large side-B parts put where CARD_REV1_PLAN.md section 5 puts
them, everything else left parked beside the board. Not a placement: it shows that the bands are full
before the capacitor bank, the ADuM7701 and the small parts are placed.

  P2K_FIT=1 tools/p2k/bin/kipy tools/build_board.py --out build/fit_study.kicad_pcb
"""
from placement import *  # noqa: F401,F403
from placement import PLACE as _BASE

PLACE = {r: v for r, v in _BASE.items() if r[0] in "QH"}
PLACE.update({
    # bottom band: DC+ / DC- / MID terminals at h 13 (pad boxes 9.08 wide: 1.8 mm apart, 2.5 needed), header, LS driver
    "J1": (5.6, 13.0, 0, "B"), "J2": (16.5, 13.0, 0, "B"), "J4": (27.4, 13.0, 0, "B"),
    "J5": (16.5, 3.8, 90, "B"), "U2": (4.6, 4.0, 0, "B"),
    # between the bars: SW terminal, shunt, and the two bank capacitors that fit beside them
    "J3": (12.3, 31.7, 0, "B"), "R4": (22.6, 31.0, 0, "B"),
    # top band: transformer, its driver, HS driver, the six 1210 behind the HS drain row
    "T1": (6.5, 51.6, 0, "B"), "U5": (16.5, 54.6, 0, "B"), "U1": (27.5, 54.6, 0, "B"),
    **{f"C{i + 1}": (13.0 + 3.1 * i, 47.4, 90, "B") for i in range(6)},
})
