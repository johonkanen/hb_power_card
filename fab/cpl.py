#!/usr/bin/env python3
"""JLCPCB assembly files per population variant, from a KiCad position file (stdlib only).

  python3 fab/cpl.py POS.csv OUTDIR     (POS.csv: kicad-cli pcb export pos --format csv --units mm --side both)

Writes OUTDIR/cpl_<variant>.csv (Designator, Mid X, Mid Y, Layer, Rotation) and OUTDIR/jlc_bom_<variant>.csv
(Comment, Designator, Footprint, LCSC Part #) for the variants of fab/bom.py. Both list the same parts: the
surface-mount parts fitted in the variant that have a JLC code in the newest fab/stock_*.csv. Everything else that
is fitted (through-hole parts, parts without a JLC code) is printed as "not assembled by JLC".

Coordinates are KiCad's (bottom side not mirrored, as JLC expects). Rotation: KiCad's angle plus a per-package
correction for JLC's reel orientation (top: + corr, bottom: - corr). The corrections are the usual KiCad -> JLC
values for the library footprints; the TOLT has none known, so JLC's placement preview is the check for it and the
final check for every part.
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import bom    # noqa: E402
import parts  # noqa: E402

THROUGH_HOLE = {parts.TERM, parts.MIDHOLE, parts.HDR, parts.HOLE}
CORR = [  # (package regex, degrees)
    (r"^SOT-23", 180),
    (r"^SOIC-", 270),
    (r"^D_SOD-323", 180), (r"^D_SOD-123", 180),
]
UNKNOWN = [r"^Infineon_PG-HDSOP"]   # no known correction: named in the summary


def corr(pkg):
    return next((d for rx, d in CORR if re.search(rx, pkg)), 0)


def refkey(ref):
    return re.sub(r"\d", "", ref), int(re.sub(r"\D", "", ref) or 0)


def main(pos_path, outdir):
    pos = {r["Ref"]: r for r in csv.DictReader(open(pos_path))}
    src, st = bom.stock()
    bad = 0
    for v, (name, _) in bom.VARIANTS.items():
        cpl, groups, rest, zero, check = [], {}, [], [], set()
        for ref, sym, val, fp, fit, mpn, note in parts.PARTS:
            if sym == "HOLE" or v not in fit:
                continue
            s = st.get(mpn) or st.get(f"{val}|{fp}") or {}
            code = s.get("jlc_code", "")
            if fp in THROUGH_HOLE or not code:
                rest.append(ref)
                continue
            if ref not in pos:
                print(f"cpl: ERROR {ref} is not in the position file")
                bad = 1
                continue
            p = pos[ref]
            pkg = fp.split(":")[1]
            if p["Package"] != pkg:
                print(f"cpl: ERROR {ref}: board footprint {p['Package']}, parts table {pkg}")
                bad = 1
            top = p["Side"].strip().lower() == "top"
            c = corr(pkg)
            rot = (float(p["Rot"]) + (c if top else -c)) % 360
            cpl.append([ref, f"{float(p['PosX']):.4f}mm", f"{float(p['PosY']):.4f}mm", "Top" if top else "Bottom", f"{rot:g}"])
            groups.setdefault((val, pkg, code), []).append(ref)
            if s.get("jlc_stock") == "0":
                zero.append(ref)
            if any(re.search(rx, pkg) for rx in UNKNOWN):
                check.add(ref)
        cpl.sort(key=lambda r: refkey(r[0]))
        with open(os.path.join(outdir, f"cpl_{name}.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
            w.writerows(cpl)
        with open(os.path.join(outdir, f"jlc_bom_{name}.csv"), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
            for (val, pkg, code), refs in groups.items():
                w.writerow([val, ",".join(refs), pkg, code])
        print(f"cpl: {name}: {len(cpl)} parts ({sum(r[3] == 'Top' for r in cpl)} top, "
              f"{sum(r[3] == 'Bottom' for r in cpl)} bottom), {len(groups)} BOM lines -> {outdir}/cpl_{name}.csv, jlc_bom_{name}.csv")
        print(f"cpl:   not assembled by JLC ({len(rest)}): {' '.join(rest)}")
        if zero:
            print(f"cpl:   JLC stock 0 in {src}: {' '.join(zero)}")
        if check:
            print(f"cpl:   rotation not corrected, check in JLC's preview: {' '.join(sorted(check, key=refkey))}")
    sys.exit(bad)


if __name__ == "__main__":
    main(*sys.argv[1:3])
