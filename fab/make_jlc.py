#!/usr/bin/env python3
"""Split one population BOM (fab/bom_<variant>.csv) into JLC's assembly BOM and the hand-fit list.

  python3 fab/make_jlc.py VARIANT OUTDIR      writes OUTDIR/jlc_bom.csv, OUTDIR/hand_fit.csv

A line goes to JLC when it has a JLC code, stock above 0 and every part of it has the "smd" attribute on the board.
Everything else, and the parts in HAND, goes to hand_fit.csv with the reason. Exits non-zero if a fitted part is in neither or both lists.
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HAND = {"T1": "hand-wound transformer (ER 11/5: TDK B65526B1010T001 bobbin, B65525J0000R087 core, B65526A2000X000 yoke)",
        "Q1": "hand-soldered (user 2026-12-23; JLC stock 0)", "Q2": "hand-soldered (user 2026-12-23; JLC stock 0)"}


def smd_refs():
    s = open(os.path.join(ROOT, "kicad", "hb_card.kicad_pcb")).read()
    out = {}
    for m in re.finditer(r'\n\t\(footprint "[^"]+"', s):
        blk = s[m.start():m.start() + 4000]
        ref = re.search(r'\(property "Reference" "([^"]+)"', blk).group(1)
        a = re.search(r'\(attr ([^)]*)\)', blk)
        out[ref] = bool(a and "smd" in a.group(1).split())
    return out


def main(variant, outdir):
    smd = smd_refs()
    rows = list(csv.DictReader(l for l in open(os.path.join(HERE, f"bom_{variant}.csv")) if not l.startswith("#")))
    jlc, hand, fitted = [], [], []
    for r in rows:
        if not r["qty"]:
            continue                                   # the DNP line
        refs = r["refdes"].split()
        fitted += refs
        why = None
        if any(x in HAND for x in refs):
            why = "; ".join(dict.fromkeys(HAND[x] for x in refs if x in HAND))
        elif not all(smd.get(x) for x in refs):
            why = "through-hole / press-fit"
        elif not r["jlc_code"]:
            why = "no JLC code"
        elif not r["jlc_stock"] or int(r["jlc_stock"]) <= 0:
            why = f"not in stock at JLC ({r['jlc_code']})"
        if why:
            hand.append([r["qty"], ",".join(refs), r["value"], r["footprint"], r["mpn"], r["jlc_code"], why, r["other_source"]])
        else:
            jlc.append([r["value"], ",".join(refs), r["footprint"], r["jlc_code"]])
            if int(r["jlc_stock"]) < 50:
                print(f"make_jlc: {variant}: LOW STOCK {r['jlc_code']} ({r['jlc_part']}): {r['jlc_stock']} at JLC, "
                      f"{r['qty']} per board")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "jlc_bom.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #"])
        w.writerows(jlc)
    with open(os.path.join(outdir, "hand_fit.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["qty", "refdes", "value", "footprint", "mpn", "jlc_code", "why hand-fitted", "source"])
        w.writerows(hand)
    a = {x for r in jlc for x in r[1].split(",")}
    b = {x for r in hand for x in r[1].split(",")}
    bad = (set(fitted) - a - b) | (a & b)
    if bad:
        sys.exit(f"make_jlc: {variant}: parts in neither or both lists: {' '.join(sorted(bad))}")
    print(f"make_jlc: {variant}: {sum(len(r[1].split(',')) for r in jlc)} parts by JLC ({len(jlc)} lines), "
          f"{len(b)} hand-fitted -> {outdir}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
