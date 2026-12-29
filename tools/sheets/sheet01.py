#!/usr/bin/env python3
"""Sheet 1 - power stage and capacitors: the two TOLT switches, the 630 V decoupling
MLCCs, the 2220 bank (split at MID), MID balance resistors, the RC damper footprint, the four M3
terminals, the clamp holes and the GND / DC- tie."""
from _common import *  # noqa: F401,F403

sh = sheet("01_power_stage.kicad_sch")
REFS = ["Q1", "Q2", *[f"C{i}" for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13)], "R1", "R2", "R5", "J1", "J2", "J3", "J4",
        "H1", "H2", "H3", "H4"]

title(sh, "Half bridge: HS Q1 above LS Q2 on side A (drain row up)", g(20), g(20))
chip(sh, "Q1", g(50), g(40), {"G": "HS_G", "KS": "HS_KS", "D": "DC+", "S": "SW"}, n=4)
chip(sh, "Q2", g(50), g(70), {"G": "LS_G", "KS": "LS_KS", "D": "SW", "S": "DC-"}, n=4)
sh.text("KS (pin 7) is the driver source: gate return only, joined to S inside the package.\n"
        "Gate nets and the floating rails are on sheet 2.", g(20), g(86))

title(sh, "Terminals (M3 REDCUBE press-fit, side B) and clamp holes", g(110), g(20))
sh.text("The current sense (shunt, ADuM7701) is on the baseboard since 2026-11-23 (plan section 10):\nthe switch-node copper goes straight to the SW terminal J3.", g(110), g(80))
for i, (ref, net) in enumerate((("J1", "DC+"), ("J2", "DC-"), ("J3", "SW"), ("J4", "MID"))):
    x = g(116 + 16 * i)
    u = sh.place("TERM", ref, x, g(36), 180, value=parts.value(ref), fields=fields_of(ref),
                 ref_at=(x + g(2), g(38), 0, "left"), value_at=(x + g(2), g(40), 0, "left"))
    mark(sh, ref)
    net_at(sh, u.pin(1), net, "up", 3)
for i in range(1, 5):
    sh.place("HOLE", f"H{i}", g(116 + 16 * (i - 1)), g(56), value=parts.value(f"H{i}"), fields=fields_of(f"H{i}"))
    mark(sh, f"H{i}")
sh.text("J4 MID: a plated hole for the transformer lead, soldered, DAB variant only (plan section 10). H1-H4: 2.7 mm unplated, the screws and spacers are at PE:\n"
        "2.5 mm from all copper to a 5.5 mm circle (tools/check_place.py, DRC rule).", g(110), g(66))

title(sh, "Commutation-loop decoupling, 6 x 100 nF 630 V 1210 behind the stack", g(20), g(104))
row(sh, g(30), g(120), [(f"C{i}", "DC+", "DC-") for i in range(1, 7)])

title(sh, "Capacitor bank 6 x 2220, split at MID", g(20), g(140))
row(sh, g(30), g(156), [(f"C{i}", "DC+", "MID") for i in range(7, 10)])
row(sh, g(30), g(180), [(f"C{i}", "MID", "DC-") for i in range(11, 14)])
row(sh, g(100), g(156), [("R1", "DC+", "MID")])
row(sh, g(100), g(180), [("R2", "MID", "DC-")])
sh.text("3 + 3 (user 2026-11-23; the plan had 4 + 4 and an RC damper footprint). DAB: the transformer split capacitors;\n"
        "Sense / Plain: series pairs across the bus. R1 / R2 1 MOhm: MID balance, on every card\n"
        "(DAB: they set MID to half the bus before the DAB starts).", g(20), g(198))

title(sh, "GND to DC-: on the baseboard, not here", g(200), g(140))
two(sh, "R5", g(214), g(156), "GND", "DC-", horizontal=True)
sh.text("R5 is not fitted: GND joins DC- on the baseboard. Fitted, it would bypass the DAB shunt and\n"
        "carry bus current if a DC- lead opens. 0R only for bench tests of a loose card.", g(200), g(168))

finish(sh, "sheet01", REFS)
