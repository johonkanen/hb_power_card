"""Copper of the card that is drawn, not routed (data only; tools/copper.py puts it on the board, tools/route.py
treats it as obstacles). Card frame (x, h) in mm, see tools/placement.py.

ZONES: (name, layer, net, [(x0, h0, x1, h1), ...] rectangles joined into one outline list, priority)
VIAS:  (net, x, h) power vias 0.8 / 0.4 mm
"""
import placement as PL

W, H = PL.W, PL.H
E = 1.0                                  # power copper to the card edge


def row(net, h, x0, x1, step=1.0):
    n = int(round((x1 - x0) / step))
    return [(net, round(x0 + i * step, 3), h) for i in range(n + 1)]


MX0 = PL.MLCC_X0 - 1.35                  # MLCC row, pad edges in x
MX1 = PL.MLCC_X0 + 5 * PL.MLCC_DX + 1.35
MH = PL.MLCC_H

ZONES = [
    # ---- planes
    ("In1 DC-", "In1.Cu", "DC-", [(E, E, W - E, H - E)], 0),
    ("In2 DC+", "In2.Cu", "DC+", [(12.9, E, W - E, H - E)], 0),          # x < 12.9 on In2: signal channel
    # ---- side A: the commutation path DC+ -> Q1 -> SW -> Q2 -> DC-
    ("A DC+", "F.Cu", "DC+", [(11.75, 45.3, W - E, 48.6)], 0),
    ("A SW", "F.Cu", "SW", [(11.6, 25.4, 21.4, 35.1)], 0),
    ("A DC-", "F.Cu", "DC-", [(14.0, 14.6, W - E, 20.4)], 0),
    ("A DC- R2", "F.Cu", "DC-", [(22.7, 13.1, 24.7, 14.8)], 1),
    # ---- side B
    ("B DC+ top", "B.Cu", "DC+", [(MX0, MH - 3.2, W - E, MH - 0.9)], 0),
    ("B DC- top", "B.Cu", "DC-", [(MX0, MH + 0.9, W - E, MH + 3.2)], 0),
    ("B SW", "B.Cu", "SW", [(12.7, 25.4, 28.2, 34.2)], 0),
    ("B DC+ bank", "B.Cu", "DC+", [(7.4, 1.05, 27.0, 3.0)], 0),
    ("B DC+ J1", "B.Cu", "DC+", [(26.8, 1.0, W - E, 5.6)], 1),
    ("B MID", "B.Cu", "MID", [(7.4, 6.2, 24.5, 10.3)], 0),
    ("B MID J4", "B.Cu", "MID", [(24.3, 7.15, 29.8, 11.7)], 1),
    ("B DC- bank", "B.Cu", "DC-", [(7.4, 13.5, W - E, 20.4)], 0),
]

VIAS = (
    # DC+: side A pour and the MLCC DC+ pads into the In2 plane (right of the HS drain row, below the MLCC pads)
    row("DC+", 46.2, 21.9, 30.9) + row("DC+", 47.15, 22.4, 31.4)
    # DC-: MLCC DC- pads into the In1 plane (above the pads)
    + row("DC-", MH + 2.65, 14.4, 31.4)
    # SW: side A pour to side B under the LS body (not under the bar feet), in front of shunt pad 3
    # (2026-12-01: x from 16.9, was 12.9: the row's clearance slot cut the In2 DC+ plane to its west edge)
    + row("SW", 26.1, 16.9, 19.9) + row("SW", 27.1, 16.9, 19.9)
    # DC-: LS source row into the In1 plane and to side B (above the source pads, below the feet)
    # (2026-12-01: x 17.5 ... 22.5, was 14.5 ... 20.5: the slot left 0.4 mm of the In2 DC+ plane at its west edge,
    # the only DC+ passage from J1 to Q1 at that height; 13.8 mOhm, see REVIEW_CHECKLIST.md in ac_psu_kicad)
    + row("DC-", 18.7, 17.5, 22.5) + row("DC-", 19.7, 17.5, 22.5)
    # DC-: bank DC- pads into the In1 plane
    + row("DC-", 16.3, 21.5, 25.5)
)
# The signal channel west of the TOLT stack (x 9.35 ... 11.1, between the clamp circles and the gate vias): the only
# way past the two press bars for the DC- group. It is drawn, not routed: a via does not fit inside a 0.4 mm bus,
# so every lane leaves the bus on its own layer, at a height where the lanes between it and its target have ended.
#   In1 (slots in the DC- plane; free to the east below the LS bar, to the west above the HS bar):
#     GND 9.5 -> west at U1 pin 3; LS_TB 9.9, LS_KS 10.3 -> west at the foot (VN side of the LS driver), LS_TA 10.7 -> east; all west to T1 at the top
#   In2 (GND pour at the foot, DC+ plane east of x 12.9):
#     5V 9.4, PWM_HI 9.8 -> west at U1; 15V 10.2, PWM_TRANS 10.6, GND 11.0 -> vias at x 11.6 beside U5
# The foot vias of LS_TB / LS_KS stand west of the bank (x < 7.4): bank pad C11.2 (DC-) reaches h 15.35 on side B.
# The U1 input vias stand west of its input pins (x 0.8): under the body they would be within 2.5 mm of the HS pins.
def _path(net, layer, w, pts):
    return [(net, layer, w, a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:])]


LANES = {"In1.Cu": ("GND", "LS_TB", "LS_KS", "LS_TA"), "In2.Cu": ("5V", "PWM_HI", "15V", "PWM_TRANS", "GND")}
TRACKS = (
    _path("GND", "In1.Cu", 0.2, [(7.4, 17.2), (9.5, 17.2), (9.5, 30.3), (0.8, 30.3)])
    + _path("LS_TB", "In1.Cu", 0.2, [(5.6, 15.6), (6.4, 16.4), (9.9, 16.4), (9.9, 52.4), (4.5, 52.4)])
    + _path("LS_KS", "In1.Cu", 0.2, [(6.8, 15.6), (10.3, 15.6), (10.3, 53.2), (2.7, 53.2)])
    + _path("LS_TA", "In1.Cu", 0.2, [(10.7, 16.8), (10.7, 54.0), (1.55, 54.0)])
    + _path("5V", "In2.Cu", 0.2, [(9.4, 16.8), (9.4, 31.5), (0.8, 31.5)])
    + _path("PWM_HI", "In2.Cu", 0.2, [(9.8, 16.4), (9.8, 32.8), (0.8, 32.8)])
    + _path("15V", "In2.Cu", 0.2, [(10.2, 16.0), (10.2, 57.2), (11.6, 57.2)])
    + _path("PWM_TRANS", "In2.Cu", 0.2, [(10.6, 15.6), (10.6, 55.9), (11.6, 55.9)])
    + _path("GND", "In2.Cu", 0.2, [(11.0, 19.0), (11.0, 53.4), (11.6, 53.4)])
)
# GND is a signal reference only: it gets a pour on In2 west of the DC+ plane below the LS bar (header, LS driver
# inputs; one via per pad). The In1 GND lane leaves its foot westwards to a via into that pour.
ZONES.append(("In2 GND", "In2.Cu", "GND", [(E, E, 11.9, 20.0)], 0))
SIGNAL_VIAS = [("GND", 7.4, 17.2),       # 0.6 / 0.3
               ("GND", 0.8, 30.3), ("5V", 0.8, 31.5), ("PWM_HI", 0.8, 32.8),
               ("LS_TB", 5.6, 15.6), ("LS_KS", 6.8, 15.6),
               ("LS_TB", 4.5, 52.4), ("LS_KS", 2.7, 53.2), ("LS_TA", 1.55, 54.0),
               ("15V", 11.6, 57.2), ("PWM_TRANS", 11.6, 55.9), ("GND", 11.6, 53.4)]
# The HS secondary of T1 crosses the HS bar on side B as three drawn lanes between the H3 clamp circle and the
# MLCC DC+ keep-out: HS_TA x 9.4 to D11, HS_TB x 10.0 to D12, HS_KS x 11.2 to a via at Q1's Kelvin-source pin.
# T1's lower pad row is 8, 7, 6 (HS) and 5 (LS_TA) at the card edge, fed by a drawn track 2.5 mm beside pad 6.
SIGNAL_VIAS += [("HS_KS", 13.5, 36.3), ("HS_G", 12.5, 35.3), ("HS_VP", 7.9, 35.9), ("HS_VN", 7.5, 27.9)]

TRACKS += _path("LS_TA", "B.Cu", 0.2, [(1.55, 54.0), (1.55, 46.6)])
TRACKS += (
    _path("HS_TA", "B.Cu", 0.2, [(4.96, 45.9), (5.9, 45.9), (9.4, 42.4), (9.4, 37.6), (9.1, 37.3), (9.1, 36.9)])
    + _path("HS_TB", "B.Cu", 0.2, [(7.1, 46.0), (7.8, 46.0), (10.0, 43.8), (10.0, 37.9), (10.6, 37.3), (10.6, 36.9)])
    + _path("HS_KS", "B.Cu", 0.25, [(9.6, 46.5), (9.6, 45.4), (11.2, 43.8), (11.2, 36.3), (13.5, 36.3)])
    + _path("HS_KS", "F.Cu", 0.25, [(13.5, 36.3), (13.5, 34.5)])
    # HS driver cluster on side B (U1, R11, R12, D11, D12); rail capacitors and clamps are behind it on side A
    + _path("HS_G", "B.Cu", 0.25, [(11.3, 30.6), (11.3, 32.3), (11.75, 32.8), (11.75, 35.0), (12.5, 35.3)])
    + _path("HS_G", "F.Cu", 0.25, [(12.5, 35.3), (12.3, 34.5)])
    + _path("HS_VP", "B.Cu", 0.2, [(9.1, 34.8), (8.6, 35.4), (7.9, 35.9)])
    + _path("HS_VP", "B.Cu", 0.2, [(7.5, 32.9), (7.5, 35.5), (7.9, 35.9)])
    + _path("HS_VN", "F.Cu", 0.25, [(7.4, 28.9), (9.0, 29.2)])
    + _path("HS_VP", "F.Cu", 0.2, [(7.9, 35.9), (7.4, 35.4), (7.4, 34.4)])
    # side A behind U1: gate pad to its pull-down R13 and clamp D10 (straight west), and the Kelvin-source pad to
    # the KS row of the rail parts, below the gate pad (0.2 mm track in the 0.6 mm between the gate row of Q1 and the
    # drain row of Q2) and round the east end of the clamp
    + _path("HS_G", "F.Cu", 0.25, [(12.3, 32.8), (10.4, 32.8), (10.4, 31.4)])
    + _path("HS_KS", "F.Cu", 0.2, [(13.5, 32.2), (13.5, 31.7), (11.6, 31.7), (11.3, 31.4), (11.3, 29.8), (10.4, 29.8), (9.5, 30.7), (9.0, 30.7)])
    # LS driver inputs: EN (pin 4) joined to VDDI (pin 2) under the body, past the top end of the GND pin
    + _path("5V", "F.Cu", 0.25, [(10.5, 6.9), (10.5, 7.6), (13.0, 7.6), (13.0, 6.9)])
    + _path("HS_VN", "B.Cu", 0.2, [(10.65, 34.7), (10.4, 34.2), (10.4, 29.5), (9.6, 29.0), (7.5, 29.0), (7.5, 27.9)])
)
# no via under the press-bar feet
FEET = [(W / 2 - PL.FOOT_W / 2, hc - PL.FOOT_H / 2, W / 2 + PL.FOOT_W / 2, hc + PL.FOOT_H / 2) for hc in (PL.LS_C, PL.HS_C)]
POWER_VIA = (0.8, 0.4)
