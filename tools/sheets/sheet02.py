#!/usr/bin/env python3
"""Sheet 2 - gate drive and gate supply: Si8271 per switch with split gate resistors, the floating
+18 / -3 V rails from the tapped secondaries of T1 (the circuit of the AC PSU gate card), and the
transformer driver U5 (IXDN609, PWM_TRANS)."""
from _common import *  # noqa: F401,F403

sh = sheet("02_gate_drive.kicad_sch")
REFS = ["U1", "U2", "U4", "U5", "T1",
        "R10", "R11", "R12", "R13", "R14", "C20", "C21", "C22", "D10", "D11", "D12", "D13", "D14",
        "R20", "R21", "R22", "R23", "R24", "R25", "R26", "C30", "C31", "C32", "D20", "D21", "D22", "D23", "D24",
        "C40", "C41", "C42", "R40"]


def driver(Y, s, u, n, pwm):
    """One switch: s = 'HS' / 'LS' net prefix, u = driver refdes, n = first digit of its parts."""
    R, C, D = (lambda k: f"R{n}{k}"), (lambda k: f"C{n + 1}{k}"), (lambda k: f"D{n}{k}")
    title(sh, f"{s} driver and rails (+18 V {s}_VP, Kelvin source {s}_KS, -3 V {s}_VN)", g(20), Y - g(14))
    chip(sh, u, g(60), Y, {1: pwm, 2: "5V", 4: "5V", 3: "GND", 8: f"{s}_VP", 7: f"{s}_ON", 6: f"{s}_OFF", 5: f"{s}_VN"}, n=4)
    row(sh, g(24), Y + g(22), [(R(0), pwm, "GND"), (C(0), "5V", "GND")])
    two(sh, R(1), g(104), Y - g(4), f"{s}_ON", f"{s}_G", horizontal=True)
    two(sh, R(2), g(104), Y + g(6), f"{s}_OFF", f"{s}_G", horizontal=True)
    row(sh, g(130), Y, [(R(3), f"{s}_G", f"{s}_KS"), (D(0), f"{s}_G", f"{s}_KS")])
    # rails: rectifiers from the secondary (A start, B tap, C = Kelvin source), clamps, capacitors
    x0 = g(170)
    two(sh, D(1), x0, Y - g(6), f"{s}_TA", f"{s}_VP", a=2, horizontal=True)
    two(sh, D(2), x0, Y + g(8), f"{s}_TB", f"{s}_VN", a=1, horizontal=True)
    row(sh, x0 + g(30), Y - g(10), [(D(3), f"{s}_VP", f"{s}_KS"), (C(1), f"{s}_VP", f"{s}_KS")])
    row(sh, x0 + g(30), Y + g(14), [(D(4), f"{s}_KS", f"{s}_VN"), (C(2), f"{s}_KS", f"{s}_VN")])
    row(sh, x0 + g(62), Y, [(R(4), f"{s}_VP", f"{s}_VN")])
    if s == "HS":
        sh.text("No TL431 footprint on the HS rail: no room in the HS area of the card (STATUS.md).\n"
                "If the LS option U4 proves necessary, the HS rail needs it too (next revision).", x0 + g(76), Y + g(30))
        return
    chip(sh, "U4", x0 + g(96), Y, {2: f"{s}_REF", 1: f"{s}_VP", 3: f"{s}_KS"}, n=3)
    row(sh, x0 + g(112), Y - g(10), [(R(5), f"{s}_VP", f"{s}_REF")])
    row(sh, x0 + g(112), Y + g(14), [(R(6), f"{s}_REF", f"{s}_KS")])
    sh.text(f"U4 + {R(5)} / {R(6)}: footprint only (18.0 V shunt regulator on the + rail).", x0 + g(76), Y + g(30))


driver(g(40), "HS", "U1", 1, "PWM_HI")
driver(g(100), "LS", "U2", 2, "PWM_LO")

title(sh, "Gate-supply transformer T1 (EP7) and its driver", g(20), g(146))
chip(sh, "U5", g(60), g(166), {1: "15V", 8: "15V", 2: "PWM_TRANS", 3: None, 7: "TR_P1", 6: "TR_P1", 4: "GND", 5: "GND"}, n=4)
row(sh, g(24), g(190), [("R40", "PWM_TRANS", "GND"), ("C40", "15V", "GND"), ("C41", "15V", "GND")])
two(sh, "C42", g(100), g(190), "TR_P2", "GND")
chip(sh, "T1", g(150), g(166), {1: "TR_P1", 2: "TR_P2", 8: "HS_TA", 7: "HS_TB", 6: "HS_KS",
                                5: "LS_TA", 4: "LS_TB", 3: "LS_KS"}, n=4)
sh.text("T1, wound by hand on a Wuerth EP7 SMD bobbin 070-7148 (8 terminals) (dot = start):\n"
        "  primary 8t: 1 (dot) - 2, driven by U5 through the DC block C42\n"
        "  HS secondary: 19t 8 (dot) - 7, 3t 7 (dot) - 6;  LS secondary: 19t 5 (dot) - 4, 3t 4 (dot) - 3\n"
        "  pin 6 / 3 = Kelvin source; + rail from the 22t (D11 / D21), - rail from the 3t tap (D12 / D22).\n"
        "Functional insulation only (switch node to DC-): keep the HS secondary apart from the other windings,\n"
        "inter-winding capacitance <= 5-10 pF. Turns are a start value: +18 / -3 V at 15 V on the header.\n"
        "U5 IXDN609SI: pin 3 is n.c. (the gate card's IXDD609 has EN there, tied to the supply).", g(190), g(160))

finish(sh, "sheet02", REFS)
