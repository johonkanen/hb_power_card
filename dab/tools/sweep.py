"""Step 3 design sweep on the MP7109 pair: f x N x sector pairs x gap x litz.

Per point (labels: FD = own 3-D model, DS = datasheet, est = estimate):
- Ls = FD leakage (series, T model) x N^2 + L_LEADS [est]; Lm = AL N^2 at 100 C (bulletin +16 %).
- phi at 4 kW for 400/400 V and the 400/360 V corner (control-margin limit PHI_MAX at the corner).
- 2 kW 400/400 V (continuous): currents, core loss (bulletin formula, square wave, DS Ac), winding loss (FD field
  + litz strand model), total and a natural-convection temperature-rise estimate.
- 4 kW 400/360 V for 1 s: currents (card check input).
- light load 200 W 400/400 V and 450/400 V: switching-edge currents vs the ZVS need 2 Qoss / t_dead.
- window: turns per sector and layers needed at the ID.
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
from scipy.optimize import brentq

import dab_wave as W
import mp7109 as C
from winding_loss import field_data, winding_losses

L_LEADS = 0.5e-6            # four leads to the cards, about 0.35 m per winding pair [est]
D_WIRE = 3.4e-3             # jacketed litz OD [est, built unit 300 x 0.1 in white jacket]
QOSS2 = 2 * 108e-9          # 2 x Qoss at 400 V, IMLT65R020M2H [DS]
T_DEAD = 150e-9             # [est]
PHI_MAX = 60.0              # deg at 4 kW, 400/360 V corner
AREA = 162e-4               # m2, outer surface of the wound transformer, ~64 mm OD x 38 mm [est]


def dT(p_w):
    """McLyman natural convection: dT = (P[mW] / A[cm2])^0.833."""
    return (p_w * 1e3 / (AREA * 1e4)) ** 0.833


def wave_at(L, f, P, v1, v2, R=(0.0, 0.0)):
    kw = dict(V1=v1 / 2, V2=v2 / 2, R=R)
    fn = lambda ph: W.summary(W.waveform(L, f, ph, npts=180, **kw))["P2"] - P
    if fn(89.5) < 0:
        return None, None
    lo = 0.5
    while fn(lo) > 0 and lo > 1e-4:          # dab_wave.phase_for_power starts at 0.5 deg: too high for small Ls
        lo /= 10
    phi = brentq(fn, lo, 89.5, xtol=1e-4)
    w = W.waveform(L, f, phi, npts=1440, **kw)
    return phi, w


def point(f, N, pairs, gap, litz_name, temp=100.0):
    fd = field_data(pairs, gap, D_WIRE)
    Ls = fd["Ls_per_N2"] * N * N + L_LEADS
    Lm = C.lm_of_turns(N, temp)
    L = W.coupled_L(Ls, Lm, 1.0, 0.5)
    r = {"f_kHz": f / 1e3, "N": N, "pairs": pairs, "gap_deg": gap, "litz": litz_name,
         "Ls_uH": Ls * 1e6, "Lm_uH": Lm * 1e6, "turns_per_sector": N / pairs}
    r_in = C.ID_CASE / 2 - D_WIRE / 2
    arc = r_in * (math.pi / pairs - math.radians(gap))
    r["layers_at_ID"] = math.ceil((N / pairs) * D_WIRE / arc - 1e-9) if arc > 0 else 99
    phi4c, w4c = wave_at(L, f, 4000, 400, 360)
    phi4, _ = wave_at(L, f, 4000, 400, 400)
    r["phi_4k_400_400"] = phi4
    r["phi_4k_400_360"] = phi4c
    r["ok_4k"] = phi4c is not None and phi4c <= PHI_MAX
    if w4c is not None:
        s = W.summary(w4c)
        r["I_4k_rms"] = s["I1rms"]
        r["I_4k_pk"] = s["I1pk"]
    phi2, w2 = wave_at(L, f, 2000, 400, 400)
    if w2 is None:
        return r
    s = W.summary(w2)
    r["phi_2k"] = phi2
    r["I_2k_rms"] = s["I1rms"]
    wl = winding_losses(fd, N, N, w2, litz_name, D_WIRE, temp)
    r["Pcu_dc"] = wl["P"]["Pdc"] + wl["S"]["Pdc"]
    r["Pcu_prox"] = wl["P"]["Pprox"] + wl["S"]["Pprox"]
    r["Rdc_mohm"] = wl["P"]["Rdc_mohm"]
    r["Pcore"] = C.core_loss_square(200.0, f, N)
    r["B_pk"] = C.bpk_square(200.0, f, N)
    r["P_2k"] = r["Pcu_dc"] + r["Pcu_prox"] + r["Pcore"]
    r["dT_2k"] = dT(r["P_2k"])
    need = QOSS2 / T_DEAD
    for tag, v1, v2 in (("ll", 400, 400), ("ll_450", 450, 400)):
        ph, wl_ = wave_at(L, f, 200, v1, v2)
        if wl_ is None:
            continue
        s = W.summary(wl_)
        r[f"edge_{tag}"] = (s["i1_at_pri_edge"], s["i2_at_sec_edge"])
        r[f"zvs_{tag}"] = s["i1_at_pri_edge"] < -need and s["i2_at_sec_edge"] < -need
    return r


if __name__ == "__main__":
    spec = json.loads(sys.argv[1])
    out = []
    for f in spec["f"]:
        for N in spec["N"]:
            for p in spec["pairs"]:
                for g in spec["gap"]:
                    if 180 / p - g < 6:
                        continue
                    for lz in spec["litz"]:
                        r = point(f * 1e3, N, p, g, lz)
                        out.append(r)
                        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}),
                              flush=True)
