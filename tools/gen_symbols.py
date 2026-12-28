#!/usr/bin/env python3
"""Generate lib/hb_card.kicad_sym, the project symbol library (helpers: p2k.symgen).

Simple symbols are copied from the KiCad 10 standard library (flattened). Box symbols carry the
datasheet pin numbers; the TOLT switch has one pin per function (pads S, KS, G, D of the footprint).
Supply pins of the box symbols are passive, the rails are flagged once on sheet 3.

Run:  tools/gen_symbols.py           (needs the AppImage mount for the std libs)
      tools/gen_symbols.py --check   (fail if lib/hb_card.kicad_sym is not up to date)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "p2k"))  # proteus2kicad
from p2k.symgen import *  # noqa: E402,F401,F403
from p2k.symgen import run  # noqa: E402

GROUNDS = ["GND"]
SUPPLIES = ["5V", "15V"]


def build():
    syms = [
        from_std("Device", "R", "R", "R", "R"),
        from_std("Device", "C", "C", "C", "C"),
        from_std("Device", "D_Schottky", "D_Schottky", "D", desc="Schottky diode, 1 = K, 2 = A"),
        from_std("Device", "D_Zener", "D_Zener", "D", desc="Zener diode, 1 = K, 2 = A"),
        from_std("Device", "D_TVS", "D_TVS", "D", desc="Gate clamp footprint (bidirectional TVS or capacitor), not fitted"),
        from_std("Device", "R_Shunt", "FKK5R0020FE-TR", "R",
                 desc="4-terminal shunt 2 mOhm; force 3 / 4, sense 1 (at the pin 3 end) / 2 (at the pin 4 end), "
                      "as R48 on the AC PSU baseboard",
                 pins={"1": "3", "2": "1", "3": "2", "4": "4"}),
        from_std("Connector", "TestPoint", "TERM", "J", "TERM", desc="M3 screw terminal, Wuerth REDCUBE press-fit 7462810"),
        from_std("Mechanical", "MountingHole", "HOLE", "H", "HOLE", desc="Clamp screw hole, M2.5 clearance, unplated"),
        box("IMLT65R020M2H", "Q", [("G", "G", PAS), ("KS", "KS", PAS)], [("D", "D", PAS), ("S", "S", PAS)],
            desc="SiC MOSFET 650 V 20 mOhm, PG-HDSOP-16 (TOLT): S = pins 1-6, KS = 7 (driver source), G = 8, "
                 "D = 9-16 and the top tab"),
        box("SI8271", "U", [(2, "VDDI", PAS), (1, "VI", IN), (4, "EN", IN), (3, "GNDI", PAS)],
            [(8, "VDDA", PAS), (7, "VO+", OUT), (6, "VO-", OUT), (5, "GNDA", PAS)],
            desc="Isolated single gate driver with split outputs, SOIC-8 narrow"),
        box("IXDN609", "U", [(1, "VCC", PAS), (8, "VCC", PAS), (2, "IN", IN), (3, "NC", PAS)],
            [(7, "OUT", OUT), (6, "OUT", PAS), (4, "GND", PAS), (5, "GND", PAS)],
            desc="9 A non-inverting gate driver, SOIC-8 (IXDN609SI); pin 3 is n.c. (EN on the IXDD609)"),
        box("ADUM7701-8BRIZ", "U", [(1, "VDD1", PAS), (2, "VIN+", IN), (3, "VIN-", IN), (4, "GND1", PAS)],
            [(8, "VDD2", PAS), (7, "MCLKIN", IN), (6, "MDAT", OUT), (5, "GND2", PAS)],
            desc="Isolated sigma-delta modulator, 8-lead wide-body SOIC"),
        box("TL431", "U", [(2, "REF", IN)], [(1, "K", PAS), (3, "A", PAS)],
            desc="Shunt regulator SOT-23 (TI DBZ pinout: 1 K, 2 REF, 3 A)"),
        box("XC6206", "U", [(3, "VIN", PAS)], [(2, "VOUT", PAS), (1, "GND", PAS)],
            desc="3.3 V LDO SOT-23 (1 GND, 2 VOUT, 3 VIN)"),
        box("T_EE10", "T", [(9, "P1", PAS), (1, "P2", PAS)],
            [(7, "HA", PAS), (6, "HB", PAS), (5, "HC", PAS), (2, "LA", PAS), (4, "LB", PAS), (3, "LC", PAS)],
            desc="Gate-supply transformer on a lying EE10 bobbin, pin 8 cut off: primary 1 (start) - 9 (wire end in its own hole), HS secondary "
                 "7 (start) - 6 (tap) - 5 (end = Kelvin source), LS secondary 2 (start) - 4 (tap) - 3 (end)"),
    ]
    l, r = header(range(1, 11))
    syms.append(box("HDR_2X5", "J", l, r, show_pin_names=False, desc="Keyed shrouded header 2x5, 1.27 mm"))
    syms.append(rename(std_symbol("power", "PWR_FLAG"), "PWR_FLAG"))
    syms += [power(n, True) for n in GROUNDS] + [power(n, False) for n in SUPPLIES]
    return syms


if __name__ == "__main__":
    sys.exit(run(build))
