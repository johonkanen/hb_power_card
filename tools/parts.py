#!/usr/bin/env python3
"""The parts of the card: the one table behind the schematic values, footprints, variants and BOM.

  python3 tools/parts.py [--check]   writes lib/parts.csv and lib/footprint_map.csv

Columns: ref, symbol, value, footprint, fit, mpn, note.
fit = the population variants that fit the part: S (Standard: the AFE and inverter legs), D (DAB primary /
secondary); "" = footprint only (DNP in
every variant). CARD_REV1_PLAN.md section 4 "Populations".
"""
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = "hb_card"

R0603 = "Resistor_SMD:R_0603_1608Metric"
R0805 = "Resistor_SMD:R_0805_2012Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
R2512 = "Resistor_SMD:R_2512_6332Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C1210 = "Capacitor_SMD:C_1210_3225Metric"
C1812 = "Capacitor_SMD:C_1812_4532Metric"
C2220 = "Capacitor_SMD:C_2220_5750Metric"
SOD323 = "Diode_SMD:D_SOD-323"
SOD123 = "Diode_SMD:D_SOD-123"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
SOIC8 = "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm"
TOLT = f"{LIB}:Infineon_PG-HDSOP-16_TOLT"
TERM = f"{LIB}:Wuerth_REDCUBE-PressFit_7462810_M3"
MIDHOLE = f"{LIB}:WireHole_D4.6mm_Drill3.0mm"
EE10 = f"{LIB}:Transformer_EE10_THT7_P2.5mm_Row10.4mm"
HDR = f"{LIB}:Samtec_SHF-105-01-L-D-TH"
HOLE = f"{LIB}:ClampHole_M2.5_NPTH_2.7mm"

ALL = "SD"
MLCC630 = ("100n 630V", C1210, ALL, "630 V X7R 1210 100 nF", "commutation loop, DC+ to DC-")
BANK = ("2.2u 450V", C2220, "TDK C5750X6S2W225K250KA")

PARTS = [
    # ---- sheet 1: power stage and capacitors
    ("Q1", "IMLT65R020M2H", "IMLT65R020M2H", TOLT, ALL, "Infineon IMLT65R020M2H", "high side, side A"),
    ("Q2", "IMLT65R020M2H", "IMLT65R020M2H", TOLT, ALL, "Infineon IMLT65R020M2H", "low side, side A"),
    *[(f"C{i}", "C", *MLCC630) for i in range(1, 7)],
    *[(f"C{i}", "C", BANK[0], BANK[1], ALL, BANK[2], "bank, DC+ to MID") for i in range(7, 10)],
    *[(f"C{i}", "C", BANK[0], BANK[1], ALL, BANK[2], "bank, MID to DC-") for i in range(11, 14)],
    ("R1", "R", "1M", R1206, "S", "Yageo RV1206FR-071ML 500 V", "MID balance, DC+ to MID"),
    ("R2", "R", "1M", R1206, "S", "Yageo RV1206FR-071ML 500 V", "MID balance, MID to DC-"),
    ("R5", "R", "n.f.", R0805, "", "", "0R for bench tests of a loose card only: GND joins DC- on the baseboard"),
    ("J1", "TERM", "DC+", TERM, ALL, "Wuerth 7462810", "M3 press-fit, 70 A; cut the pins to 0.5 mm above side A after fitting"),
    ("J2", "TERM", "DC-", TERM, ALL, "Wuerth 7462810", "M3 press-fit, 70 A"),
    ("J3", "TERM", "SW", TERM, ALL, "Wuerth 7462810", "M3 press-fit, 70 A"),
    ("J4", "TERM", "MID lead", MIDHOLE, "D", "", "plated hole for the transformer's MID fly lead, soldered (DAB cards)"),
    *[(f"H{i}", "HOLE", "M2.5 clamp", HOLE, ALL, "", "clamp screw, PE") for i in range(1, 5)],
    # ---- sheet 2: gate drive and gate supply (HS = 1x, LS = 2x, transformer driver = 4x)
    ("U1", "SI8271", "SI8271DB-IS", SOIC8, ALL, "Skyworks SI8271DB-ISR", "HS driver"),
    ("R10", "R", "10k", R0603, ALL, "", "PWM_HI pull-down"),
    ("C20", "C", "100n", C0603, ALL, "", "U1 VDDI"),
    ("R11", "R", "10R", R0805, ALL, "", "HS gate on (start value)"),
    ("R12", "R", "10R", R0805, ALL, "", "HS gate off (start value; 10R from the loop simulation, 15R next)"),
    ("R13", "R", "10k", R0603, ALL, "", "HS gate to Kelvin source"),
    ("D10", "D_TVS", "n.f.", "Diode_SMD:D_0603_1608Metric", "", "", "HS gate clamp footprint"),
    ("D11", "D_Schottky", "PMEG6010CEJ", SOD323, ALL, "Nexperia PMEG6010CEJ", "HS +rail rectifier, 60 V"),
    ("D12", "D_Schottky", "PMEG6010CEJ", SOD323, ALL, "Nexperia PMEG6010CEJ", "HS -rail rectifier"),
    ("D13", "D_Zener", "MMSZ5248BS", SOD323, ALL, "MMSZ5248BS-7-F", "HS +18 V clamp, 200 mW"),
    ("D14", "D_Zener", "MMSZ5228BS", SOD323, ALL, "MMSZ5228BS-7-F", "HS -3.9 V clamp"),
    ("C21", "C", "4.7u 50V", C0805, ALL, "4.7 uF 50 V X7R 0805", "HS +rail"),
    ("C22", "C", "4.7u", C0603, ALL, "4.7 uF 16 V X5R 0603", "HS -rail"),
    ("U2", "SI8271", "SI8271DB-IS", SOIC8, ALL, "Skyworks SI8271DB-ISR", "LS driver"),
    ("R20", "R", "10k", R0603, ALL, "", "PWM_LO pull-down"),
    ("C30", "C", "100n", C0603, ALL, "", "U2 VDDI"),
    ("R21", "R", "10R", R0603, ALL, "", "LS gate on (start value)"),
    ("R22", "R", "10R", R0603, ALL, "", "LS gate off (start value; 10R from the loop simulation, 15R next)"),
    ("R23", "R", "10k", R0603, ALL, "", "LS gate to Kelvin source"),
    ("D20", "D_TVS", "n.f.", "Diode_SMD:D_0603_1608Metric", "", "", "LS gate clamp footprint"),
    ("D21", "D_Schottky", "PMEG6010CEJ", SOD323, ALL, "Nexperia PMEG6010CEJ", "LS +rail rectifier"),
    ("D22", "D_Schottky", "PMEG6010CEJ", SOD323, ALL, "Nexperia PMEG6010CEJ", "LS -rail rectifier"),
    ("D23", "D_Zener", "MMSZ5248BS", SOD323, ALL, "MMSZ5248BS-7-F", "LS +18 V clamp, 200 mW"),
    ("D24", "D_Zener", "MMSZ5228BS", SOD323, ALL, "MMSZ5228BS-7-F", "LS -3.9 V clamp"),
    ("C31", "C", "4.7u 50V", C0805, ALL, "4.7 uF 50 V X7R 0805", "LS +rail"),
    ("C32", "C", "4.7u", C0603, ALL, "4.7 uF 16 V X5R 0603", "LS -rail"),
    ("T1", "T_EE10", "EE10 10t : 2 x (20t + 4t)", EE10, ALL, "EE10 lying (horizontal) bobbin, 4 + 4 pins, pitch 2.5 mm, rows 10.4 mm + EE10 core set without air gap (PC40 or similar), wound by hand",
     "10t from pin 1 to wire hole 9; each secondary 20t TA-TB + 4t TB-KS, all in one direction, pin 8 cut off (fab/ORDER.md); measure the first card"),
    ("U5", "IXDN609", "IXDN609SIATR", SOIC8, ALL, "IXYS IXDN609SIATR", "transformer driver"),
    ("C40", "C", "4.7u 50V", C0805, ALL, "4.7 uF 50 V X7R 0805", "U5 supply"),
    ("C41", "C", "100n", C0603, ALL, "", "U5 supply"),
    ("R40", "R", "10k", R0603, ALL, "", "PWM_TRANS pull-down"),
    ("C42", "C", "100n", C0603, ALL, "100 nF 50 V X7R 0603", "primary DC block"),
    # ---- sheet 3: current sense and CTRL header
    ("J5", "HDR_2X5", "CTRL", HDR, ALL, "Samtec SHF-105-01-L-D-TH", "keyed shrouded 2x5 1.27 mm"),
    ("C60", "C", "100n", C0603, ALL, "", "15V at the header"),
    ("C61", "C", "10u 25V", C0805, ALL, "10 uF 25 V X5R 0805", "15V at the header"),
    ("C62", "C", "100n", C0603, ALL, "", "5V at the header"),
    ("C63", "C", "10u 25V", C0805, ALL, "10 uF 25 V X5R 0805", "5V at the header"),
]

BY_REF = {p[0]: p for p in PARTS}
assert len(BY_REF) == len(PARTS), "duplicate refdes"


def value(ref):
    return BY_REF[ref][2]


def symbol(ref):
    return BY_REF[ref][1]


def fit(ref):
    return BY_REF[ref][4]


def _csv(rows, header, comment):
    buf = io.StringIO()
    buf.write(f"# {comment}\n")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def outputs():
    parts = _csv([(r, s, v, f, fit_, m, n) for r, s, v, f, fit_, m, n in PARTS],
                 ["refdes", "symbol", "value", "footprint", "fit", "mpn", "note"],
                 "Generated by tools/parts.py - do not edit. fit = variants that fit the part (S Standard, D DAB)")
    fmap = _csv([(p[0], p[3]) for p in PARTS], ["refdes", "footprint"], "Generated by tools/parts.py - do not edit.")
    return {os.path.join(ROOT, "lib", "parts.csv"): parts, os.path.join(ROOT, "lib", "footprint_map.csv"): fmap}


if __name__ == "__main__":
    bad = 0
    for path, text in outputs().items():
        if "--check" in sys.argv:
            if not os.path.exists(path) or open(path).read() != text:
                print(f"parts: {os.path.relpath(path, ROOT)} is out of date, run tools/parts.py")
                bad = 1
        else:
            open(path, "w").write(text)
    print(f"parts: {len(PARTS)} parts" + (", up to date" if "--check" in sys.argv and not bad else ""))
    sys.exit(bad)
