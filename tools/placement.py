"""Geometry constants and the placement table of the card (data only; tools/build_board.py).

Card frame: origin at the bottom-left corner seen from side B, x to the right, h upwards (mm).
PLACE = {refdes: (x, h, rotation, side)}; side "A" = heatsink face (F.Cu), "B" = back (B.Cu);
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

PLACE = {
    "Q1": (W / 2, HS_C, 0, "A"),
    "Q2": (W / 2, LS_C, 0, "A"),
    **{r: (x, h, 0, "A") for r, (x, h) in HOLES.items()},
}
