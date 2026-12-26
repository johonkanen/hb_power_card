#!/usr/bin/env python3
"""Generate the project footprints in lib/hb_card.pretty (stdlib only).

  python3 tools/gen_footprints.py [--check]

Generated here (dimensions and their sources in SPECS below):
  Infineon_PG-HDSOP-16_TOLT            datasheet IMLT65R020M2H rev 2.0, figures 1 and 2
  ClampHole_M2.5_NPTH_2.7mm            CARD_REV1_PLAN.md section 5
  Transformer_EE10_THT8_PinsBent    TDK BE10-118CPSFR (E141) and the old gate board's holes, pins bent by hand
  Samtec_SHF-105-01-L-D-TH             Samtec prints
  Wuerth_REDCUBE-PressFit_7462810_M3   Wuerth 7462810 datasheet
Every other footprint is a KiCad library footprint (tools/parts.py).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRETTY = os.path.join(ROOT, "lib", "hb_card.pretty")
IMPORTED = []
SHAPES = os.path.join(ROOT, "lib", "hb_card.3dshapes")      # tools/gen_models.py
MODEL_URI = "${KIPRJMOD}/../lib/hb_card.3dshapes/%s.step"
WITH_MODEL = ("Infineon_PG-HDSOP-16_TOLT", "Transformer_EE10_THT8_PinsBent", "Samtec_SHF-105-01-L-D-TH", "Wuerth_REDCUBE-PressFit_7462810_M3")


def n(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def text(kind, key, val, x, y, layer, hide=False):
    return (f'\t({kind} "{key}" "{val}"\n\t\t(at {n(x)} {n(y)} 0)\n\t\t(layer "{layer}")\n'
            + ("\t\t(hide yes)\n" if hide else "")
            + "\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n")


def rect(x0, y0, x1, y1, layer, w):
    return (f"\t(fp_rect\n\t\t(start {n(x0)} {n(y0)})\n\t\t(end {n(x1)} {n(y1)})\n\t\t(stroke\n\t\t\t(width {n(w)})\n"
            f"\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer \"{layer}\")\n\t)\n")


def line(x0, y0, x1, y1, layer, w):
    return (f"\t(fp_line\n\t\t(start {n(x0)} {n(y0)})\n\t\t(end {n(x1)} {n(y1)})\n\t\t(stroke\n\t\t\t(width {n(w)})\n"
            f"\t\t\t(type solid)\n\t\t)\n\t\t(layer \"{layer}\")\n\t)\n")


def circle(x, y, r, layer, w, fill="no"):
    return (f"\t(fp_circle\n\t\t(center {n(x)} {n(y)})\n\t\t(end {n(x + r)} {n(y)})\n\t\t(stroke\n\t\t\t(width {n(w)})\n"
            f"\t\t\t(type solid)\n\t\t)\n\t\t(fill {fill})\n\t\t(layer \"{layer}\")\n\t)\n")


def smd(num, x, y, w, h, rr=0.2):
    return (f'\t(pad "{num}" smd roundrect\n\t\t(at {n(x)} {n(y)})\n\t\t(size {n(w)} {n(h)})\n'
            f'\t\t(layers "F.Cu" "F.Mask" "F.Paste")\n\t\t(roundrect_rratio {n(rr)})\n\t)\n')


def tht(num, x, y, d, drill, shape="circle"):
    return (f'\t(pad "{num}" thru_hole {shape}\n\t\t(at {n(x)} {n(y)})\n\t\t(size {n(d)} {n(d)})\n\t\t(drill {n(drill)})\n'
            f'\t\t(layers "*.Cu" "*.Mask")\n\t)\n')


def npth(x, y, d):
    return (f'\t(pad "" np_thru_hole circle\n\t\t(at {n(x)} {n(y)})\n\t\t(size {n(d)} {n(d)})\n\t\t(drill {n(d)})\n'
            f'\t\t(layers "*.Cu" "*.Mask")\n\t)\n')


def model(name):
    if name not in WITH_MODEL:
        return ""
    return (f'\t(model "{MODEL_URI % name}"\n' + "".join(f"\t\t({k}\n\t\t\t(xyz {v} {v} {v})\n\t\t)\n" for k, v in (("offset", 0), ("scale", 1), ("rotate", 0)))
            + "\t)\n")


def footprint(name, descr, attr, body, ref_y, val_y):
    return (f'(footprint "{name}"\n\t(version 20260206)\n\t(generator "hb_card_gen_footprints")\n\t(layer "F.Cu")\n'
            f'\t(descr "{descr}")\n' + text("property", "Reference", "REF**", 0, ref_y, "F.SilkS")
            + text("property", "Value", name, 0, val_y, "F.Fab")
            + (f"\t(attr {attr})\n" if attr else "") + body
            + text("fp_text user", "", "", 0, 0, "F.Fab").replace('fp_text user "" ""', 'fp_text user "${REFERENCE}"')
            + model(name) + ")\n")


def tolt():
    """PG-HDSOP-16: pads 0.8 x 2.7 at 1.2 mm pitch, rows +-6.85 (figure 2). Seen from above with the
    drain row up: pin 1 bottom left, 1-6 S, 7 KS, 8 G (bottom right), 9-16 D right to left on top.
    Body D x E1 = 10.1 x 10.3 max, 15.2 over the leads, 2.35 high (figure 1). Pads are named by function."""
    b = rect(-5.05, -5.15, 5.05, 5.15, "F.Fab", 0.1)
    b += circle(-4.1, 4.2, 0.4, "F.Fab", 0.1)
    b += line(-5.17, -5.27, -5.17, 5.27, "F.SilkS", 0.12) + line(5.17, -5.27, 5.17, 5.27, "F.SilkS", 0.12)
    b += circle(-5.6, 6.85, 0.15, "F.SilkS", 0.3, "yes")
    b += rect(-5.3, -8.45, 5.3, 8.45, "F.CrtYd", 0.05)
    for i in range(8):
        x = -4.2 + 1.2 * i
        b += smd("S" if i < 6 else "KS" if i == 6 else "G", x, 6.85, 0.8, 2.7)
    for i in range(8):
        b += smd("D", 4.2 - 1.2 * i, -6.85, 0.8, 2.7)
    return footprint("Infineon_PG-HDSOP-16_TOLT",
                     "Infineon PG-HDSOP-16 (TOLT), top-side cooled: S = pins 1-6, KS = 7, G = 8, D = 9-16; "
                     "land pattern of the IMLT65R020M2H datasheet rev 2.0 figure 2", "smd", b, -9.4, 9.4)


def hole():
    """Clamp screw M2.5: 2.7 mm unplated. The screw head and spacer circle (5.5 mm, at PE) is drawn
    on Cmts.User of both sides; the 2.5 mm copper distance to it is a DRC rule and tools/check_clearance.py."""
    b = npth(0, 0, 2.7) + circle(0, 0, 2.75, "Cmts.User", 0.1) + circle(0, 0, 2.75, "F.CrtYd", 0.05)
    b += circle(0, 0, 2.75, "B.CrtYd", 0.05)
    return footprint("ClampHole_M2.5_NPTH_2.7mm", "Clamp screw hole M2.5, 2.7 mm unplated; 5.5 mm circle = screw head / spacer (PE)",
                     "", b, -3.8, 3.8)


def ee10():
    """EE10 through-hole bobbin (4 + 4 pins, pitch 2.5 to 2.6) with its pins bent and soldered flat like an SMD part. One set of
    pads for two bobbins: rows 8.0 apart (TDK BE10-118CPSFR, E141 page 8) with the pins bent outwards, or rows 10.16 apart (the
    holes of the old gate board) with the pins bent inwards. Pads from 3.4 to 6.0 mm off the middle: a 0.5 ... 0.6 pin with an
    inside bend radius of 0.3 ... 0.5 lies flat from about 4.6 outwards (rows 8.0) or from 4.3 ... 4.5 inwards (rows 10.16, 0.6
    of pad stays outside the pin for the iron). Body drawn 11 x 11. The bobbins used here are not measured: To verify.
    Pad numbers run anticlockwise seen from the winding side, like a DIP: upper row 4 3 2 1 left to right, lower row 5 6 7 8.
    Pad 5 (LS_TA) stands in the row of the HS winding (6, 7, 8): these two pads are 0.9 wide and moved apart, 1.85 mm
    between them instead of 1.54."""
    b = rect(-5.5, -5.5, 5.5, 5.5, "F.Fab", 0.1) + rect(-5.7, -6.25, 5.7, 6.25, "F.CrtYd", 0.05)
    b += line(-5.62, -3.8, -5.62, 3.8, "F.SilkS", 0.12) + line(5.62, -3.8, 5.62, 3.8, "F.SilkS", 0.12)
    b += circle(5.0, -5.8, 0.15, "F.SilkS", 0.3, "yes")
    for i in range(4):
        b += smd(i + 1, (1.5 - i) * 2.54, -4.7, 1.0, 2.6, rr=0.15)
    for num, x, w in ((5, -3.9, 0.9), (6, -1.15, 0.9), (7, 1.27, 1.0), (8, 3.81, 1.0)):
        b += smd(num, x, 4.7, w, 2.6, rr=0.15)
    return footprint("Transformer_EE10_THT8_PinsBent", "EE10 through-hole bobbin, 8 pins, pitch 2.54 mm, soldered flat: rows 8.0 mm apart bent "
                     "outwards or 10.16 mm apart bent inwards (pads 2.6 long, 12.0 over the pads)", "smd", b, 7.4, -7.4)


def hdr():
    """Samtec SHF-105-01-L-D-TH (print shf-1xx-01-x-d-xx-xx-xx-mkt rev AB): body 12.70 x 5.59, 5.33 high, pins 0.41 mm
    square on a 1.27 x 1.27 grid, tail 1.91 below the body. Hole 0.74 (read from the right-angle layout sheet; the
    vertical sheet was not seen: To verify), pad 1.05. Pin 1 top left, odd pins left, even right; notch in the
    left wall. Through-hole because an SMD header between the terminals cannot fan out (STATUS.md)."""
    bw, bh = 5.59, 12.70
    b = rect(-bw / 2, -bh / 2, bw / 2, bh / 2, "F.Fab", 0.1) + rect(-bw / 2 - 0.25, -bh / 2 - 0.25, bw / 2 + 0.25, bh / 2 + 0.25, "F.CrtYd", 0.05)
    b += rect(-bw / 2 - 0.12, -bh / 2 - 0.12, bw / 2 + 0.12, bh / 2 + 0.12, "F.SilkS", 0.12)
    b += line(-bw / 2, -1.27, -bw / 2 + 0.6, -1.27, "F.Fab", 0.1) + line(-bw / 2, 1.27, -bw / 2 + 0.6, 1.27, "F.Fab", 0.1)
    b += circle(-3.3, -2.54, 0.15, "F.SilkS", 0.3, "yes")
    for i in range(5):
        y = (i - 2) * 1.27
        b += tht(2 * i + 1, -0.635, y, 1.05, 0.74, "rect" if i == 0 else "circle") + tht(2 * i + 2, 0.635, y, 1.05, 0.74)
    return footprint("Samtec_SHF-105-01-L-D-TH", "Samtec SHF-105-01-L-D-TH keyed shrouded header 2x5, 1.27 mm, vertical, through-hole",
                     "through_hole", b, -bh / 2 - 1.2, bh / 2 + 1.2)


def term():
    """Wuerth REDCUBE press-fit WP-BUFU 7462810, M3 blind thread (datasheet): body 5.0 x 5.0, 7.0 high, 4 pins
    on a 2.54 x 2.54 grid, 3.5 long; drill 1.60, finished hole 1.475 +-0.05 (chemical surface; 1.45 HAL).
    Pad 2.0 mm (chosen: 0.26 annular ring on the finished hole). 70 A."""
    b = rect(-2.5, -2.5, 2.5, 2.5, "F.Fab", 0.1) + rect(-2.62, -2.62, 2.62, 2.62, "F.SilkS", 0.12)
    b += rect(-2.75, -2.75, 2.75, 2.75, "F.CrtYd", 0.05) + circle(0, 0, 1.5, "F.Fab", 0.1)
    for sx in (-1.27, 1.27):
        for sy in (-1.27, 1.27):
            b += tht(1, sx, sy, 2.0, 1.475)
    return footprint("Wuerth_REDCUBE-PressFit_7462810_M3", "Wuerth REDCUBE press-fit WP-BUFU 7462810, M3, 4 pins on 2.54 mm, "
                     "finished hole 1.475 mm (press-fit: tell the fab)", "through_hole", b, -3.6, 3.6)


def midhole():
    """Solder hole for the MID fly lead of the DAB transformer (plan section 10): 3.0 mm finished (2.6 mm
    until 2026-12-23; a 2.5 mm2 stranded lead is about 2.1 mm, 4 mm2 about 2.6 mm). Pad 4.6 mm, not the 5.0 mm
    of the plan: between J1 and J2 (12.3 mm apart) a 5.0 mm pad leaves 1.4 mm to J2 where 1.5 mm is wanted."""
    b = circle(0, 0, 2.3, "F.Fab", 0.1) + circle(0, 0, 2.55, "F.CrtYd", 0.05) + tht(1, 0, 0, 4.6, 3.0)
    return footprint("WireHole_D4.6mm_Drill3.0mm", "Plated wire hole 3.0 mm, pad 4.6 mm (MID fly lead, DAB cards)", "through_hole", b, -3.6, 3.6)


SPECS = {"Infineon_PG-HDSOP-16_TOLT": tolt, "ClampHole_M2.5_NPTH_2.7mm": hole, "Transformer_EE10_THT8_PinsBent": ee10,
         "Samtec_SHF-105-01-L-D-TH": hdr, "Wuerth_REDCUBE-PressFit_7462810_M3": term, "WireHole_D4.6mm_Drill3.0mm": midhole}


def main():
    check = "--check" in sys.argv
    bad = 0
    for name, fn in SPECS.items():
        path = os.path.join(PRETTY, name + ".kicad_mod")
        txt = fn()
        if check:
            if not os.path.exists(path) or open(path).read() != txt:
                print(f"gen_footprints: {name} is out of date")
                bad = 1
        else:
            open(path, "w").write(txt)
    for name in IMPORTED:
        if not os.path.exists(os.path.join(PRETTY, name + ".kicad_mod")):
            print(f"gen_footprints: imported footprint {name} is missing")
            bad = 1
    for name in WITH_MODEL:
        if not os.path.exists(os.path.join(SHAPES, name + ".step")):
            print(f"gen_footprints: 3D model of {name} is missing (tools/gen_models.py)")
            bad = 1
    have = {f[:-10] for f in os.listdir(PRETTY) if f.endswith(".kicad_mod")}
    stray = have - set(SPECS) - set(IMPORTED)
    if stray:
        print(f"gen_footprints: unknown files in lib/hb_card.pretty: {sorted(stray)}")
        bad = 1
    print(f"gen_footprints: {len(SPECS)} generated, {len(IMPORTED)} imported" + (", up to date" if check and not bad else ""))
    return bad


if __name__ == "__main__":
    sys.exit(main())
