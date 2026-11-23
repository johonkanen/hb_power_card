#!/usr/bin/env python3
"""Generate the project footprints in lib/hb_card.pretty (stdlib only).

  python3 tools/gen_footprints.py [--check]

Generated here (dimensions and their sources in SPECS below):
  Infineon_PG-HDSOP-16_TOLT            datasheet IMLT65R020M2H rev 2.0, figures 1 and 2
  ClampHole_M2.5_NPTH_2.7mm            CARD_REV1_PLAN.md section 5
  Transformer_EE10_V_4+4               see EE10 below
  BoxHeader_2x05_P1.27mm_Vertical_SMD  see HDR below
Copied from ~/dev/ac_psu_kicad lib/ac_psu.pretty and kept as they are (IMPORTED):
  R_Shunt_FKK5R0020FE, SOIC-8W_7.5x5.85mm_P1.27mm_ADuM7701
Every other footprint is a KiCad library footprint (tools/parts.py).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRETTY = os.path.join(ROOT, "lib", "hb_card.pretty")
IMPORTED = ["R_Shunt_FKK5R0020FE", "SOIC-8W_7.5x5.85mm_P1.27mm_ADuM7701"]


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


def footprint(name, descr, attr, body, ref_y, val_y):
    return (f'(footprint "{name}"\n\t(version 20260206)\n\t(generator "hb_card_gen_footprints")\n\t(layer "F.Cu")\n'
            f'\t(descr "{descr}")\n' + text("property", "Reference", "REF**", 0, ref_y, "F.SilkS")
            + text("property", "Value", name, 0, val_y, "F.Fab")
            + (f"\t(attr {attr})\n" if attr else "") + body
            + text("fp_text user", "", "", 0, 0, "F.Fab").replace('fp_text user "" ""', 'fp_text user "${REFERENCE}"')
            + ")\n")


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
                     "exclude_from_pos_files exclude_from_bom", b, -3.8, 3.8)


# EE10 vertical 4+4 bobbin: PROVISIONAL dimensions until a bobbin is chosen (STATUS.md "To verify")
EE10 = dict(pitch=2.5, rows=7.5, drill=0.9, pad=1.5, body=(10.5, 11.5))
# keyed shrouded 2x5 1.27 mm SMD header: PROVISIONAL (pads of KiCad PinHeader_2x05_P1.27mm_Vertical_SMD,
# shroud 12.7 x 5.1)
HDR = dict(pad=(2.4, 0.74), padx=1.95, body=(5.1, 12.7))


def ee10():
    """Pins 1-4 on one row (primary 1-2, LS 3-4), 5-8 on the other going back (LS 5, HS 6-8), so
    the HS secondary 6-7-8 sits at one end of its row, opposite the primary."""
    e = EE10
    bw, bh = e["body"]
    b = rect(-bw / 2, -bh / 2, bw / 2, bh / 2, "F.Fab", 0.1) + rect(-bw / 2 - 0.12, -bh / 2 - 0.12, bw / 2 + 0.12, bh / 2 + 0.12, "F.SilkS", 0.12)
    b += rect(-bw / 2 - 0.25, -bh / 2 - 0.25, bw / 2 + 0.25, bh / 2 + 0.25, "F.CrtYd", 0.05)
    for i in range(4):
        y = (i - 1.5) * e["pitch"]
        b += tht(i + 1, -e["rows"] / 2, y, e["pad"], e["drill"], "rect" if i == 0 else "circle")
        b += tht(8 - i, e["rows"] / 2, y, e["pad"], e["drill"])
    return footprint("Transformer_EE10_V_4+4", f"EE10 vertical bobbin 4+4 pins, pitch {e['pitch']} mm, rows {e['rows']} mm apart "
                     "(provisional dimensions)", "through_hole", b, -bh / 2 - 1.2, bh / 2 + 1.2)


def hdr():
    """Pin 1 top left, odd pins left, even right (as KiCad's 2-row headers)."""
    h = HDR
    bw, bh = h["body"]
    b = rect(-bw / 2, -bh / 2, bw / 2, bh / 2, "F.Fab", 0.1) + rect(-bw / 2 - 0.25, -bh / 2 - 0.25, bw / 2 + 0.25, bh / 2 + 0.25, "F.CrtYd", 0.05)
    b += line(-bw / 2, -bh / 2 - 0.12, bw / 2, -bh / 2 - 0.12, "F.SilkS", 0.12) + line(-bw / 2, bh / 2 + 0.12, bw / 2, bh / 2 + 0.12, "F.SilkS", 0.12)
    b += circle(-h["padx"] - 1.8, -2.54, 0.15, "F.SilkS", 0.3, "yes")
    for i in range(5):
        y = (i - 2) * 1.27
        b += smd(2 * i + 1, -h["padx"], y, *h["pad"], rr=0.1) + smd(2 * i + 2, h["padx"], y, *h["pad"], rr=0.1)
    return footprint("BoxHeader_2x05_P1.27mm_Vertical_SMD", "Keyed shrouded header 2x5, 1.27 mm, vertical, SMD (provisional dimensions)",
                     "smd", b, -bh / 2 - 1.2, bh / 2 + 1.2)


SPECS = {"Infineon_PG-HDSOP-16_TOLT": tolt, "ClampHole_M2.5_NPTH_2.7mm": hole, "Transformer_EE10_V_4+4": ee10,
         "BoxHeader_2x05_P1.27mm_Vertical_SMD": hdr}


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
    have = {f[:-10] for f in os.listdir(PRETTY) if f.endswith(".kicad_mod")}
    stray = have - set(SPECS) - set(IMPORTED)
    if stray:
        print(f"gen_footprints: unknown files in lib/hb_card.pretty: {sorted(stray)}")
        bad = 1
    print(f"gen_footprints: {len(SPECS)} generated, {len(IMPORTED)} imported" + (", up to date" if check and not bad else ""))
    return bad


if __name__ == "__main__":
    sys.exit(main())
