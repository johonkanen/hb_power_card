#!/usr/bin/env python3
"""Sheet 3 - CTRL header J5 with its supply capacitors. The current sense (ADuM7701 on a shunt in the SW path)
was here until 2026-11-23; it is on the baseboard now (CARD_REV1_PLAN.md section 10), and pins 8 and 10 of the
header (MCLK, MDAT) are not connected on the card."""
from _common import *  # noqa: F401,F403

sh = sheet("03_sense_ctrl.kicad_sch")
REFS = ["J5", "C60", "C61", "C62", "C63"]

title(sh, "CTRL header J5: keyed 2x5, 1.27 mm, ribbon 1:1 to the baseboard (DC- domain)", g(20), g(40))
JX, JY = g(70), g(66)
j = sh.place("HDR_2X5", "J5", JX, JY, value=parts.value("J5"), fields=fields_of("J5"))
mark(sh, "J5")
PINS = {1: "PWM_HI", 2: "GND", 3: "PWM_LO", 4: "GND", 5: "PWM_TRANS", 6: "15V", 7: "5V", 8: None, 9: "GND", 10: None}
for pin, net in PINS.items():
    net_at(sh, j.pin(pin), net, "left" if pin % 2 else "right", 4)
row(sh, g(130), g(66), [("C60", "15V", "GND"), ("C61", "15V", "GND"), ("C62", "5V", "GND"), ("C63", "5V", "GND")])
for i, net in enumerate(("5V", "15V")):
    flagged_power(sh, net, g(210 + 12 * i), g(60))
flagged_power(sh, "GND", g(240), g(66))
sh.text("Pinout fixed with the baseboard (CARD_REV1_PLAN.md section 4): 1 PWM_HI, 2 GND, 3 PWM_LO, 4 GND,\n"
        "5 PWM_TRANS, 6 15V, 7 5V, 8 n.c. (was MCLK), 9 GND, 10 n.c. (was MDAT).", g(20), g(96))

finish(sh, "sheet03", REFS)
