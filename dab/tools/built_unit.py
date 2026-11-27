"""Leakage / Lm of the built transformer with the 3-D model: 2 x MP7109, 4 P + 4 S sectors alternating, 20:20
(5 turns per sector), single layer of insulated wire (OD assumed). User 2026-11-27: runs at 140 kHz, believes
Lsc about 10 uH (not measured here; the transformer is assembled in the device)."""
from __future__ import annotations

import json
import math
import sys
import time

import mp7109 as C
from toroid_fd3d import Geometry, Model, alternating_sectors, inductance_matrix


def geometry(d_wire, mu=None, n_theta=90, period=math.pi / 2, h=0.25e-3):
    gap = 2 * C.COAT
    zc = (gap / 2, gap / 2 + C.H1)          # one core above the midplane; the other mirrored
    mu = mu or (C.mu_geometric(),) * 3
    return Geometry(r_core=(C.R_IN, C.R_OUT), z_core=zc,
                    r_tube=(C.ID_CASE / 2 - d_wire / 2, C.OD_CASE / 2 + d_wire / 2),
                    z_tube=C.HT_CASE + d_wire / 2, mu=mu, period=period, n_theta=n_theta, h_fine=h,
                    extra_z=[C.HT_CASE])


def run(n1=20, n2=20, pairs=4, d_wire=2.5e-3, gap_deg=None, mu=None, n_theta=None, h=0.25e-3):
    """gap_deg None: the sector fills exactly the arc the turns need at the inner diameter (touching turns)."""
    per = 2 * math.pi / pairs
    if gap_deg is None:
        r_in = C.ID_CASE / 2 - d_wire / 2
        need = (n1 / pairs) * d_wire / r_in            # rad, touching turns at the ID wire centre line
        gap_deg = max(0.0, 180 / pairs - math.degrees(need))
    n_theta = n_theta or int(round(math.degrees(per) / 1.0))
    m = Model(geometry(d_wire, mu, n_theta, per, h))
    t = time.time()
    L, Ls = inductance_matrix(m, lambda i1, i2: alternating_sectors(pairs, n1, n2, gap_deg, i1, i2), n1, n2)
    a = n1 / n2
    Lsc = L[0, 0] - L[0, 1] ** 2 / L[1, 1]
    return {"n1": n1, "n2": n2, "pairs": pairs, "d_wire_mm": d_wire * 1e3, "gap_deg": gap_deg, "mu": list(m.g.mu),
            "cells": m.A.shape[0], "L11_uH": L[0, 0] * 1e6, "L22_uH": L[1, 1] * 1e6, "L12_uH": L[0, 1] * 1e6,
            "k": L[0, 1] / math.sqrt(L[0, 0] * L[1, 1]), "Ls_series_uH": Ls * 1e6, "Lsc_uH": Lsc * 1e6,
            "seconds": time.time() - t}


if __name__ == "__main__":
    cases = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [{}]
    for c in cases:
        r = run(**c)
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
