#!/usr/bin/env python3
"""Sheet 3 - current sense and CTRL header: ADuM7701 on the SW shunt (the U5 circuit of the AC PSU
baseboard sheet 8: 12.4R / 220p input filter, 100 nF C0G across the inputs, 5.1 V zener supply, here
from the HS +18 V rail), a 3.3 V regulator for its logic side, and the 2x5 CTRL header J5."""
from _common import *  # noqa: F401,F403

sh = sheet("03_sense_ctrl.kicad_sch")
REFS = ["U6", "U7", "J5", "R50", "R51", "R52", "R53", "D50", *[f"C{i}" for i in range(50, 58)],
        "C60", "C61", "C62", "C63"]

title(sh, "Sigma-delta current sense on the SW shunt R4 (Sense variant only)", g(20), g(20))
chip(sh, "U6", g(110), g(50), {1: "SD_VDD1", 2: "SD_INP", 3: "SD_INN", 4: "SH_FET",
                               8: "3V3", 7: "MCLK", 6: "MDAT_U", 5: "GND"}, n=4)
two(sh, "R50", g(30), g(36), "HS_VP", "SD_VDD1", horizontal=True)
row(sh, g(24), g(60), [("D50", "SD_VDD1", "SH_FET"), ("C50", "SD_VDD1", "SH_FET"), ("C51", "SD_VDD1", "SH_FET")])
two(sh, "R51", g(30), g(84), "SH_TERM", "SD_INP", horizontal=True)
two(sh, "R52", g(30), g(94), "SH_FET", "SD_INN", horizontal=True)
row(sh, g(66), g(90), [("C52", "SD_INP", "SH_FET"), ("C53", "SD_INN", "SH_FET"), ("C54", "SD_INP", "SD_INN")])
two(sh, "R53", g(160), g(50), "MDAT_U", "MDAT", horizontal=True)
two(sh, "C55", g(160), g(70), "3V3", "GND")
sh.text("Side 1 floats on the switch node: GND1 = SH_FET (shunt sense pin at the FET side), VDD1 = 5.1 V\n"
        "from the HS +18 V rail through R50 (820R: about 16 mA). Side 2 is in the DC- domain.\n"
        "C54 100 nF C0G with R51 / R52 compensates the shunt inductance (tau = L / R, baseboard v4 fix).", g(20), g(112))

title(sh, "3.3 V for the ADuM7701 logic side (MCLK / MDAT are 3.3 V signals on the baseboard)", g(200), g(20))
chip(sh, "U7", g(230), g(40), {3: "5V", 2: "3V3", 1: "GND"}, n=4)
row(sh, g(210), g(64), [("C56", "5V", "GND"), ("C57", "3V3", "GND")])

title(sh, "CTRL header J5: keyed 2x5, 1.27 mm, ribbon 1:1 to the baseboard (DC- domain)", g(20), g(140))
JX, JY = g(70), g(166)
j = sh.place("HDR_2X5", "J5", JX, JY, value=parts.value("J5"), fields=fields_of("J5"))
mark(sh, "J5")
PINS = {1: "PWM_HI", 2: "GND", 3: "PWM_LO", 4: "GND", 5: "PWM_TRANS", 6: "15V", 7: "5V", 8: "MCLK", 9: "GND", 10: "MDAT"}
for pin, net in PINS.items():
    net_at(sh, j.pin(pin), net, "left" if pin % 2 else "right", 4)
row(sh, g(130), g(166), [("C60", "15V", "GND"), ("C61", "15V", "GND"), ("C62", "5V", "GND"), ("C63", "5V", "GND")])
for i, net in enumerate(("5V", "15V", "3V3")):
    flagged_power(sh, net, g(210 + 12 * i), g(160))
flagged_power(sh, "GND", g(250), g(166))
sh.text("Pinout fixed with the baseboard (CARD_REV1_PLAN.md section 4): 1 PWM_HI, 2 GND, 3 PWM_LO, 4 GND,\n"
        "5 PWM_TRANS, 6 15V, 7 5V, 8 MCLK, 9 GND, 10 MDAT. MCLK / MDAT are used by the Sense variant only.", g(20), g(196))

finish(sh, "sheet03", REFS)
