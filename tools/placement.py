"""Geometry constants and the placement table of the card (data only; tools/build_board.py).

Card frame: origin at the bottom-left corner seen from side B, x to the right, h upwards (mm).
PLACE maps a refdes to (x, h, rotation, side); side "A" = heatsink face (F.Cu), "B" = back (B.Cu);
rotation counter-clockwise as seen on that side.
"""
W, H = 33.0, 58.0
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

MLCC_X0, MLCC_DX, MLCC_H = 15.3, 3.0, 50.075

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
    "U5": (17.0, 55.1, 0, "B"), "C40": (23.3, 55.1, 90, "B"), "C41": (25.6, 55.1, 90, "B"),
    "R40": (27.6, 55.1, 90, "B"), "C42": (29.6, 55.1, 90, "B"),
    # ---- side B, between the bars: SW terminal, shunt, ADuM7701
    "J3": (5.2, 31.7, 0, "B"), "R4": (17.35, 31.9, 270, "B"), "U6": (26.1, 32.05, 0, "B"),
    "C55": (31.3, 28.92, 0, "B"),
    # ---- side B, bottom band: bank (DC+ pads at the bottom edge, MID strip, DC- pads on top), terminals, header
    "C7": (3.7, 4.6, 90, "B"), "C8": (9.5, 4.6, 90, "B"), "C9": (15.3, 4.6, 90, "B"),
    "C11": (3.7, 11.9, 90, "B"), "C12": (9.5, 11.9, 90, "B"), "C13": (15.3, 11.9, 90, "B"),
    "R1": (19.12, 4.3, 90, "A"), "R2": (19.0, 12.9, 90, "A"),
    "J1": (23.8, 3.35, 0, "B"), "J4": (21.7, 9.5, 0, "B"), "J2": (23.6, 16.8, 0, "B"),
    "J5": (29.27, 11.15, 180, "B"),
    # ---- side A, top left (SW group): HS driver, its rail capacitors, rectifiers and clamps
    "U1": (6.9, 54.0, 270, "A"),
    "D11": (2.0, 46.5, 0, "A"), "D12": (2.0, 48.15, 0, "A"), "D14": (2.0, 49.8, 0, "A"),
    "D13": (2.0, 51.45, 0, "A"), "C21": (1.25, 55.3, 90, "A"),
    "R14": (4.05, 50.05, 90, "A"), "C22": (4.05, 47.3, 90, "A"),
    # gate-source resistor and clamp footprint at the HS gate pins (the gate resistors sit at the driver)
    "R12": (7.75, 48.9, 90, "A"), "R11": (6.1, 48.9, 90, "A"), "R13": (10.4, 33.6, 90, "A"), "D10": (10.4, 30.6, 90, "A"),
    # ---- side A, top strip (DC- group): driver input parts
    "R10": (13.0, 56.6, 0, "A"), "C20": (13.0, 55.0, 0, "A"),
    # ---- side A, right of the switch-node rows (SW group): ADuM7701 input filter and supply
    "R51": (23.0, 34.2, 0, "A"), "C52": (25.7, 34.2, 0, "A"), "C50": (23.0, 32.9, 0, "A"), "C51": (25.7, 32.9, 0, "A"),
    "R52": (23.0, 31.6, 0, "A"), "C53": (25.7, 31.6, 0, "A"), "D50": (23.1, 30.2, 0, "A"), "C54": (28.0, 32.0, 90, "A"),
    "R50": (22.6, 38.5, 90, "A"),
    # ---- side A, bottom (DC- group): LS driver, gate parts, LS rails
    "U2": (8.0, 11.6, 180, "A"), "R21": (12.3, 12.6, 90, "A"), "R22": (14.0, 12.6, 90, "A"),
    "R23": (10.9, 16.3, 90, "A"), "D20": (9.3, 16.3, 90, "A"),
    "C31": (15.65, 12.3, 90, "A"), "C32": (15.2, 9.9, 0, "A"), "D23": (2.0, 8.0, 0, "A"),
    "R20": (2.4, 12.6, 0, "A"), "C30": (2.4, 11.2, 0, "A"), "D21": (6.3, 7.9, 0, "A"), "D22": (9.2, 7.9, 0, "A"),
    "R24": (5.0, 6.2, 0, "A"), "D24": (2.0, 6.2, 0, "A"),
    "U4": (12.45, 7.4, 0, "A"), "R25": (15.53, 8.6, 0, "A"), "R26": (15.53, 7.4, 0, "A"),
    "R5": (8.3, 6.3, 0, "A"),
    # ---- side A, behind the header: supply capacitors and the 3.3 V regulator
    "C61": (27.8, 13.7, 0, "A"), "C63": (31.1, 13.5, 90, "A"), "C60": (27.4, 12.1, 0, "A"), "C62": (27.4, 10.9, 0, "A"),
    "U7": (30.6, 10.1, 90, "A"), "C56": (27.4, 9.6, 0, "A"), "C57": (30.6, 7.6, 0, "A"),
    "R53": (30.6, 6.4, 0, "A"),
}
