"""Geometry constants and the placement table of the card (data only; tools/build_board.py).

Card frame: origin at the bottom-left corner seen from side B, x to the right, h upwards (mm).
PLACE maps a refdes to (x, h, rotation, side); side "A" = heatsink face (F.Cu), "B" = back (B.Cu);
rotation counter-clockwise as seen on that side.
"""
W, H = 33.0, 61.0             # 3 mm added at the top edge for the HS driver corner (Fable 2026-11-23; plan: 58)
LS_C, HS_C = 23.2, 40.2        # package centre heights above the card bottom edge (plan section 5)
SCREW_DX = 12.5                # clamp screws at +-12.5 mm from the centre line
# press bars: sketch/gen.py draws them 6 mm tall from 3 mm above each package centre line downwards,
# i.e. centred on the package centres, with the screws on the bar centre line -> hole heights = LS_C, HS_C
BAR_W, BAR_X0, BAR_X1 = 6.0, W / 2 - SCREW_DX - 2.5, W / 2 + SCREW_DX + 2.5
FOOT_W, FOOT_H = 6.0, 5.0      # bar feet behind the package centres (sketch/gen.py)
HOLES = {"H1": (W / 2 - SCREW_DX, LS_C), "H2": (W / 2 + SCREW_DX, LS_C),
         "H3": (W / 2 - SCREW_DX, HS_C), "H4": (W / 2 + SCREW_DX, HS_C)}
HOLE_PE_D = 5.5                # screw head / spacer circle (PE)
PE_GAP = 2.5

MLCC_X0, MLCC_DX, MLCC_H = 15.3, 3.0, 49.675

# net -> insulation group (CARD_REV1_PLAN.md section 6). Between groups: 2.5 mm on the outer layers,
# 1.0 mm inside. MID is at half the bus voltage: 1.5 mm to DC+ and DC- (worker decision), 2.5 mm to SW.
def group(net):
    if net == "DC+":
        return "DCP"
    if net == "MID":
        return "MID"
    if net in ("SW", "SW_T", "SH_FET", "SH_TERM") or net.startswith(("HS_", "SD_")):
        return "SW"
    return "DCN"          # DC-, GND, the CTRL nets, the LS gate drive, the transformer primary


def gap(a, b, outer=True):
    if a == b:
        return 0.0
    if not outer:
        return 1.0
    return 1.5 if "MID" in (a, b) and "SW" not in (a, b) else 2.5


PLACE = {
    "Q1": (W / 2, HS_C, 0, "A"),
    "Q2": (W / 2, LS_C, 0, "A"),
    **{r: (x, h, 0, "A") for r, (x, h) in HOLES.items()},
    # ---- side B, top band: transformer, 630 V MLCCs behind the HS drain row, transformer driver
    "T1": (6.2, 51.5, 0, "B"),
    **{f"C{i + 1}": (MLCC_X0 + MLCC_DX * i, MLCC_H, 90, "B") for i in range(6)},
    "U5": (18.5, 57.6, 0, "B"), "C40": (24.8, 57.6, 90, "B"), "C41": (27.1, 57.6, 90, "B"),
    "R40": (29.1, 57.6, 90, "B"), "C42": (31.0, 57.6, 90, "B"),
    # ---- side B, between the bars: SW terminal, shunt, ADuM7701
    "J3": (5.2, 31.7, 0, "B"), "R4": (17.35, 31.9, 270, "B"), "U6": (26.1, 32.05, 0, "B"),
    "C55": (31.3, 28.92, 0, "B"),
    # ---- side B, bottom band: header at the west edge (its pins come out in the LS driver area of side A), bank
    # (DC+ pads at the bottom edge, MID strip, DC- pads on top), terminal column DC+ / MID / DC- at the east edge
    "C7": (10.1, 4.6, 90, "B"), "C8": (15.9, 4.6, 90, "B"), "C9": (21.7, 4.6, 90, "B"),
    "C11": (10.1, 11.9, 90, "B"), "C12": (15.9, 11.9, 90, "B"), "C13": (21.7, 11.9, 90, "B"),
    "R1": (24.0, 4.5, 90, "A"), "R2": (24.15, 12.3, 90, "A"),
    "J1": (29.4, 3.3, 0, "B"), "J4": (27.45, 9.4, 0, "B"), "J2": (28.3, 15.6, 0, "B"),
    "J5": (3.7, 6.65, 180, "B"),
    # ---- side A, top left (SW group): HS driver, its rail capacitors, rectifiers and clamps
    "U1": (5.9, 58.2, 180, "A"),
    "D11": (10.0, 44.8, 90, "B"), "D12": (1.3, 47.4, 90, "A"), "D14": (3.3, 47.4, 90, "A"),
    "D13": (8.8, 33.8, 90, "A"), "C21": (8.05, 47.7, 90, "A"),
    "R14": (5.1, 47.4, 90, "A"), "C22": (6.3, 51.4, 90, "A"),
    # gate-source resistor and clamp footprint at the HS gate pins (the gate resistors sit at the driver)
    "R12": (8.05, 50.9, 90, "A"), "R11": (8.05, 54.1, 270, "A"), "R13": (10.4, 33.6, 90, "A"), "D10": (10.4, 30.6, 90, "A"),
    # ---- side A, top strip (DC- group): driver input parts
    "R10": (1.2, 11.2, 90, "A"), "C20": (1.25, 58.5, 90, "A"),
    # ---- side A, right of the switch-node rows (SW group): ADuM7701 input filter and supply
    "R51": (23.0, 34.2, 0, "A"), "C52": (25.7, 34.2, 0, "A"), "C50": (23.0, 32.9, 0, "A"), "C51": (25.7, 32.9, 0, "A"),
    "R52": (23.0, 31.6, 0, "A"), "C53": (25.7, 31.6, 0, "A"), "D50": (23.1, 30.2, 0, "A"), "C54": (28.15, 32.0, 90, "A"),
    "R50": (22.6, 38.5, 90, "A"),
    # ---- side A, bottom (DC- group): LS driver, gate parts, LS rails
    "U2": (8.5, 11.6, 180, "A"), "R21": (12.8, 12.6, 90, "A"), "R22": (14.45, 12.6, 90, "A"),
    "R23": (10.9, 16.3, 90, "A"), "D20": (9.3, 16.3, 90, "A"),
    "C31": (16.1, 12.3, 90, "A"), "C32": (15.0, 9.9, 0, "A"), "D23": (14.6, 6.5, 0, "A"),
    "R20": (3.25, 12.0, 0, "A"), "C30": (3.25, 13.3, 0, "A"), "D21": (14.6, 8.2, 0, "A"), "D22": (17.5, 8.2, 0, "A"),
    "R24": (20.3, 8.2, 0, "A"), "D24": (17.5, 6.5, 0, "A"),
    "R5": (11.4, 2.9, 0, "A"),
    # ---- side A, behind the header: supply capacitors and the 3.3 V regulator
    "C61": (6.0, 7.4, 90, "A"), "C63": (7.7, 7.4, 90, "A"), "C60": (1.3, 8.3, 90, "A"), "C62": (1.3, 5.5, 90, "A"),
    "U7": (10.6, 7.3, 0, "A"), "C56": (9.0, 4.9, 0, "A"), "C57": (11.7, 4.9, 0, "A"),
    "R53": (6.3, 4.4, 0, "A"),
}
