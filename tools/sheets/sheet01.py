#!/usr/bin/env python3
"""Sheet 1 - power stage and capacitors: the two TOLT switches, the SW shunt, the 630 V decoupling
MLCCs, the 2220 bank (split at MID), MID balance resistors, the RC damper footprint, the four M3
terminals, the clamp holes and the GND / DC- tie."""
from _common import *  # noqa: F401,F403

sh = sheet("01_power_stage.kicad_sch")
REFS = ["Q1", "Q2", *[f"C{i}" for i in range(1, 17)], "R1", "R2", "R3", "R4", "R5", "J1", "J2", "J3", "J4",
        "H1", "H2", "H3", "H4"]

title(sh, "Half bridge: HS Q1 above LS Q2 on side A (drain row up)", g(20), g(20))
chip(sh, "Q1", g(50), g(40), {"G": "HS_G", "KS": "HS_KS", "D": "DC+", "S": "SW"}, n=4)
chip(sh, "Q2", g(50), g(70), {"G": "LS_G", "KS": "LS_KS", "D": "SW", "S": "DC-"}, n=4)
sh.text("KS (pin 7) is the driver source: gate return only, joined to S inside the package.\n"
        "Gate nets and the floating rails are on sheet 2.", g(20), g(86))

title(sh, "SW shunt R4 (Sense variant)", g(110), g(20))
SX, SY = g(140), g(46)
r4 = sh.place(parts.symbol("R4"), "R4", SX, SY, value=parts.value("R4"), fields=fields_of("R4"),
              ref_at=(SX - g(3), SY - 1.27, 0, "right"), value_at=(SX - g(3), SY + 1.27, 0, "right"))
mark(sh, "R4")
net_at(sh, r4.pin(3), "SW", "up", 3)
net_at(sh, r4.pin(4), "SW_T", "down", 3)
net_at(sh, r4.pin(1), "SH_FET", "right", 4)
net_at(sh, r4.pin(2), "SH_TERM", "right", 4)
sh.text("Plain and DAB variants: a copper link is soldered across the pads instead.\n"
        "Force 3 (switch-node copper) - 4 (SW terminal). Sense 1 = SH_FET (ADuM7701 GND1, VIN-),\n"
        "2 = SH_TERM (VIN+): positive reading = current into the card at the SW terminal.", g(110), g(64))

title(sh, "Terminals (M3 REDCUBE, side B) and clamp holes", g(200), g(20))
for i, (ref, net) in enumerate((("J1", "DC+"), ("J2", "DC-"), ("J3", "SW_T"), ("J4", "MID"))):
    x = g(206 + 16 * i)
    u = sh.place("TERM", ref, x, g(36), 180, value=parts.value(ref), fields=fields_of(ref),
                 ref_at=(x + g(2), g(38), 0, "left"), value_at=(x + g(2), g(40), 0, "left"))
    mark(sh, ref)
    net_at(sh, u.pin(1), net, "up", 3)
for i in range(1, 5):
    sh.place("HOLE", f"H{i}", g(206 + 16 * (i - 1)), g(56), value=parts.value(f"H{i}"), fields=fields_of(f"H{i}"))
    mark(sh, f"H{i}")
sh.text("J4 MID: DAB variant only. H1-H4: 2.7 mm unplated, the screws and spacers are at PE:\n"
        "2.5 mm from all copper to a 5.5 mm circle (tools/check_clearance.py).", g(200), g(66))

title(sh, "Commutation-loop decoupling, 6 x 100 nF 630 V 1210 behind the stack", g(20), g(104))
row(sh, g(30), g(120), [(f"C{i}", "DC+", "DC-") for i in range(1, 7)])

title(sh, "Capacitor bank 8 x 2220, split at MID", g(20), g(140))
row(sh, g(30), g(156), [(f"C{i}", "DC+", "MID") for i in range(7, 11)])
row(sh, g(30), g(180), [(f"C{i}", "MID", "DC-") for i in range(11, 15)])
row(sh, g(100), g(156), [("R1", "DC+", "MID")])
row(sh, g(100), g(180), [("R2", "MID", "DC-")])
sh.text("DAB: 3 + 3 fitted (C10, C14 open), the transformer split capacitors. Sense / Plain: 4 + 4 as series pairs\n"
        "across the bus. R1 / R2 1 MOhm: MID balance, not fitted on DAB cards.", g(20), g(198))

title(sh, "RC damper footprint (not fitted)", g(140), g(140))
row(sh, g(150), g(156), [("R3", "DC+", "DAMP")])
row(sh, g(150), g(180), [("C15", "DAMP", "DC-"), ("C16", "DAMP", "DC-")])

title(sh, "GND joins DC- at one point", g(200), g(140))
two(sh, "R5", g(214), g(156), "GND", "DC-", horizontal=True)
sh.text("R5 sits near the LS driver. GND = reference of the CTRL header, the driver\n"
        "inputs and the transformer driver.", g(200), g(168))

finish(sh, "sheet01", REFS)
