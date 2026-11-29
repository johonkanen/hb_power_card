"""Leakage, Lm and winding-field averages of a sector-wound MP7109 pair, and litz winding losses for DAB currents.

Field part (3-D FD, toroid_fd3d): per ampere-turn solves for the primary alone (h1) and the secondary alone (h2).
Averages of h1.h1, h2.h2, h1.h2 over the conductor band of each winding (cells within +-d/2 of the wire centre
line, inside that winding's sectors, weighted per unit turn length: dr dz dtheta) are stored; the field at the
conductors for currents i1, i2 is then H = N1 i1 h1 + N2 i2 h2 per harmonic.

Loss part (per winding):
- DC: R_dc(T) I_rms^2, R_dc = rho(T) l / A_cu x 1.03 (litz lay) [est]
- proximity, per strand per metre (round strand, d_s << skin depth): pi sigma omega^2 mu0^2 H_pk^2 d_s^4 / 128,
  times n_strands x length, summed over harmonics; H_pk^2 = <|H_k|^2> (external, from the FD) + the bundle's own
  field I_k^2 / (8 pi^2 R_b^2) (mean over a round bundle). The low-frequency strand formula overestimates when d_s
  approaches the skin depth (0.1 mm strands at the 5th+ harmonic of 140 kHz): conservative.
- Not included: strand skin effect (d_s < delta), turn-to-turn capacitance, lead proximity to other conductors.
"""
from __future__ import annotations

import functools
import json
import math
import os

import numpy as np

import mp7109 as C
from toroid_fd3d import MU0, Geometry, Model, alternating_sectors

CACHE = os.path.join(os.path.dirname(__file__), "..", "out", "fd_cache.json")
RHO20 = 1.724e-8
ALPHA_CU = 0.00393


def rho_cu(t):
    return RHO20 * (1 + ALPHA_CU * (t - 20))


def geometry(d_wire, pairs, n_theta=None, h=0.35e-3):
    per = 2 * math.pi / pairs
    n_theta = n_theta or max(24, int(round(math.degrees(per) / 2.0)))
    gap = 2 * C.COAT
    return Geometry(r_core=(C.R_IN, C.R_OUT), z_core=(gap / 2, gap / 2 + C.H1),
                    r_tube=(C.ID_CASE / 2 - d_wire / 2, C.OD_CASE / 2 + d_wire / 2), z_tube=C.HT_CASE + d_wire / 2,
                    mu=(C.mu_geometric(),) * 3, period=per, n_theta=n_theta, h_fine=h, extra_z=[C.HT_CASE])


def turn_length(d_wire):
    """Wire centre-line perimeter of one turn around the (cased) core cross-section, rectangle with the wire's
    bend radius at the corners ~ ignored [est]."""
    dr = (C.OD_CASE - C.ID_CASE) / 2 + d_wire
    hh = 2 * C.HT_CASE + d_wire
    return 2 * (dr + hh)


def _key(pairs, gap_deg, d_wire):
    return f"p{pairs}_g{gap_deg:.2f}_d{d_wire*1e3:.2f}"


def field_data(pairs, gap_deg, d_wire, force=False):
    """Per-ampere-turn results for N1 = N2 = 1 (scale inductances by N^2 and h-averages by N^2)."""
    cache = {}
    if os.path.exists(CACHE):
        cache = json.load(open(CACHE))
    k = _key(pairs, gap_deg, d_wire)
    if k in cache and not force:
        return cache[k]
    g = geometry(d_wire, pairs)
    m = Model(g)
    sect = lambda a1, a2: alternating_sectors(pairs, pairs, pairs, gap_deg, a1, a2)   # N = pairs -> 1 AT/sector
    # with n1 = n2 = pairs, each sector carries i ampere-turns; the totals are N = pairs turns. Normalise below.
    res, H = {}, {}
    for name, (i1, i2) in {"1": (1.0, 0.0), "2": (0.0, 1.0)}.items():
        nu = m.nu_from_sectors(sect(i1, i2))
        w, om = m.solve(nu)
        res["W" + name] = m.full_scale(w)
        H[name] = m.h_cells(om, m.t_face(nu))
    nu = m.nu_from_sectors(sect(1.0, -1.0))
    w, _ = m.solve(nu)
    Wsc = m.full_scale(w)
    N = pairs
    L11, L22 = 2 * res["W1"] / N ** 2, 2 * res["W2"] / N ** 2
    Ls = 2 * Wsc / N ** 2
    L12 = (L11 + L22 - Ls) / 2
    # conductor bands
    R, Z = np.meshgrid(m.rc, m.zc, indexing="ij")
    ri, ro = g.r_tube
    zt = g.z_tube
    hw = d_wire / 2
    band = (((np.abs(R - ri) < hw) | (np.abs(R - ro) < hw)) & (Z < zt + hw)) | \
           ((np.abs(Z - zt) < hw) & (R > ri - hw) & (R < ro + hw))
    wgt2d = band * (m.dr[:, None] * m.dz[None, :])
    per = g.period
    pitch = math.pi / pairs
    gp = math.radians(gap_deg)
    th = m.tc
    inP = (th > gp / 2) & (th < pitch - gp / 2)
    inS = (th > pitch + gp / 2) & (th < 2 * pitch - gp / 2)
    out = {"pairs": pairs, "gap_deg": gap_deg, "d_wire": d_wire, "cells": m.A.shape[0],
           "L11_per_N2": L11, "L22_per_N2": L22, "L12_per_N2": L12, "Ls_per_N2": Ls,
           "turn_length": turn_length(d_wire)}
    for wname, sel in (("P", inP), ("S", inS)):
        wt = wgt2d[:, None, :] * sel[None, :, None]
        tot = wt.sum()
        def avg(a, b):
            dot = sum(x * y for x, y in zip(H[a], H[b]))
            return float((dot * wt).sum() / tot) / N ** 2      # per (ampere-turn of the whole winding)^2
        out[wname] = {"h11": avg("1", "1"), "h22": avg("2", "2"), "h12": avg("1", "2")}
    cache[k] = out
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(cache, open(CACHE, "w"), indent=1)
    return out


@functools.lru_cache(maxsize=None)
def litz(name):
    """(n_strands, d_strand, bundle radius, outer diameter incl. insulation)"""
    table = {
        "300x0.1": (300, 0.10e-3),
        "600x0.071": (600, 0.071e-3),
        "1875x0.04": (1875, 0.04e-3),
        "4000x0.04": (4000, 0.04e-3),      # upper bound for the 4 mm OD unjacketed litz (user 2026-11-29) [est]
        "952x0.07": (952, 0.07e-3),        # user stock 2026-11-29, silk served
        "1500x0.05": (1500, 0.05e-3),
        "1500x0.04": (1500, 0.04e-3),
        "3000x0.04": (3000, 0.04e-3),
    }
    n, d = table[name]
    rb = math.sqrt(n * d * d / 0.55) / 2           # copper packing in the bundle ~0.55 incl. strand enamel [est]
    return n, d, rb


def winding_losses(fd, n1, n2, wave, litz_name, d_wire, temp=100.0, lead_len=0.7):
    """wave: dict t, i1, i2 (one period, uniform-ish). Returns per-winding DC, proximity and total (W)."""
    t, i1, i2 = wave["t"], wave["i1"], wave["i2"]
    T = t[-1] - t[0]
    # resample uniform for the FFT
    M = 4096
    tu = np.linspace(t[0], t[-1], M, endpoint=False)
    I = {1: np.interp(tu, t, i1), 2: np.interp(tu, t, i2)}
    F = {k: np.fft.rfft(v) / M for k, v in I.items()}
    for k in F:
        F[k][1:] *= 2                               # peak amplitudes of harmonics
    f0 = 1 / T
    ns, ds, rb = litz(litz_name)
    acu = ns * math.pi * ds * ds / 4
    rho = rho_cu(temp)
    sigma = 1 / rho
    lt = fd["turn_length"]
    out = {}
    for w, n, Fi in (("P", n1, F[1]), ("S", n2, F[2])):
        l_wind = n * lt
        l = l_wind + lead_len
        rdc = rho * l / acu * 1.03
        irms = math.sqrt(np.mean(I[1 if w == "P" else 2] ** 2))
        pdc = rdc * irms ** 2
        h = fd[w]
        pprox = 0.0
        for k in range(1, len(Fi)):
            a1, a2 = F[1][k] * n1, F[2][k] * n2            # ampere-turn phasors
            hext2 = (abs(a1) ** 2 * h["h11"] + abs(a2) ** 2 * h["h22"] + 2 * (a1 * np.conj(a2)).real * h["h12"])
            hint2 = abs(Fi[k]) ** 2 / (8 * math.pi ** 2 * rb ** 2)
            om = 2 * math.pi * k * f0
            per_m = math.pi * sigma * om ** 2 * MU0 ** 2 * ds ** 4 / 128
            pprox += ns * per_m * (hext2 * l_wind + hint2 * l)
        out[w] = {"Rdc_mohm": rdc * 1e3, "Irms": irms, "Pdc": pdc, "Pprox": pprox, "P": pdc + pprox,
                  "length_m": l}
    out["total"] = out["P"]["P"] + out["S"]["P"]
    return out


if __name__ == "__main__":
    import sys
    for p, g, d in json.loads(sys.argv[1]) if len(sys.argv) > 1 else [(4, 4.0, 3.4e-3)]:
        r = field_data(p, g, d)
        print(json.dumps({k: v for k, v in r.items()}), flush=True)
