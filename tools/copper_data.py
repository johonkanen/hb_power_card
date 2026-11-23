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
    ("A DC- R2", "F.Cu", "DC-", [(23.3, 13.1, 25.3, 14.8)], 1),
    # ---- side B
    ("B DC+ top", "B.Cu", "DC+", [(MX0, MH - 3.2, W - E, MH - 0.9)], 0),
    ("B DC- top", "B.Cu", "DC-", [(MX0, MH + 0.9, W - E, MH + 3.2)], 0),
    ("B SW", "B.Cu", "SW", [(12.4, 25.4, 18.2, 30.9)], 0),
    ("B SW_T", "B.Cu", "SW_T", [(7.5, 32.9, 18.1, 35.8)], 0),
    ("B SW_T J3", "B.Cu", "SW_T", [(2.9, 29.4, 7.6, 34.0)], 1),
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
    + row("SW", 26.0, 12.9, 17.9) + row("SW", 27.0, 12.9, 17.9)
    # DC-: LS source row into the In1 plane and to side B (above the source pads, below the feet)
    + row("DC-", 18.7, 14.5, 20.5) + row("DC-", 19.7, 14.5, 20.5)
    # DC-: bank DC- pads into the In1 plane
    + row("DC-", 16.3, 5.8, 7.8)
)
# The signal channel west of the TOLT stack (x 9.35 ... 11, between the clamp circles and the gate vias): the only
# way past the two press bars for the DC- group. Drawn as a bus, four lanes on In1 (slots in the DC- plane) and
# four on In2 (which has no plane there); the router joins the pads to the lane ends.
LANE_X = (9.5, 9.9, 10.3, 10.7)
LANE_H = (16.8, 57.6)
# In2 has the DC+ plane east of x 12.9: its lanes serve what ends in the west (U1 inputs, T1 by the top-left corner)
LANES = {"In1.Cu": ("GND", "PWM_HI", "15V", "PWM_TRANS"), "In2.Cu": ("5V", "LS_TA", "LS_TB", "LS_KS")}
TRACKS = [(net, layer, 0.2, x, LANE_H[0], x, LANE_H[1]) for layer, nets in LANES.items() for net, x in zip(nets, LANE_X)]
# GND is a signal reference only: it gets a pour on In2 west of the DC+ plane below the LS bar (header, LS driver
# inputs, 3.3 V regulator; one via per pad). The GND lane leaves its foot westwards to a via into that pour.
ZONES.append(("In2 GND", "In2.Cu", "GND", [(E, E, 11.9, 20.0)], 0))
TRACKS += [("GND", "In1.Cu", 0.2, LANE_X[0], LANE_H[0], LANE_X[0], 16.4), ("GND", "In1.Cu", 0.2, LANE_X[0], 16.4, 7.6, 16.4)]
SIGNAL_VIAS = [("GND", 7.6, 16.4)]       # 0.6 / 0.3
# no via under the press-bar feet
FEET = [(W / 2 - PL.FOOT_W / 2, hc - PL.FOOT_H / 2, W / 2 + PL.FOOT_W / 2, hc + PL.FOOT_H / 2) for hc in (PL.LS_C, PL.HS_C)]
POWER_VIA = (0.8, 0.4)
