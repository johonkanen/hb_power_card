"""DAB operating points for the hb card population: currents, phase, ZVS edges, for given f, series L, Lm.

Model: dab_wave.py (exact piecewise-linear steady state, split caps 4.2 uF per side for AC, ideal +-V/2 squares,
dead time ignored). Transformer 1:1 as a T model, leakage split 50/50.
"""
from __future__ import annotations

import math
import sys

import dab_wave as W


def point(f, Ls, Lm, P, v1=400.0, v2=400.0, n=1.0, R=(0.0, 0.0)):
    L = W.coupled_L(Ls, Lm, n, 0.5)
    kw = dict(V1=v1 / 2, V2=v2 / 2, R=R)
    phi = W.phase_for_power(L, f, P, **kw)
    if phi is None:
        return {"f": f, "Ls": Ls, "P": P, "phi": None}
    s = W.summary(W.waveform(L, f, phi, npts=1440, **kw))
    pmax = (v1 / 2) * (v2 / 2) / (8 * f * Ls)
    return {"f": f, "Ls": Ls, "Lm": Lm, "P": P, "v1": v1, "v2": v2, "phi": phi, "Pmax": pmax, **s}


if __name__ == "__main__":
    Lm = 174e-6
    print("f kHz | Ls uH | V1/V2 | P W | phi deg | Pmax W | I1rms | I1pk | i1 at pri edge | i2 at sec edge | vc1 pp")
    for f in (140e3,):
        for Ls in (5e-6, 5.8e-6, 7e-6, 8e-6, 10e-6):
            for v1, v2 in ((400, 400), (450, 400), (400, 360)):
                for P in (400, 1000, 4000):
                    r = point(f, Ls, Lm, P, v1, v2)
                    if r["phi"] is None:
                        print(f"{f/1e3:.0f} | {Ls*1e6:.1f} | {v1}/{v2} | {P} | > Pmax {(v1/2)*(v2/2)/(8*f*Ls):.0f} W")
                        continue
                    print(f"{f/1e3:.0f} | {Ls*1e6:.1f} | {v1}/{v2} | {P} | {r['phi']:.1f} | {r['Pmax']:.0f} | "
                          f"{r['I1rms']:.1f} | {r['I1pk']:.1f} | {r['i1_at_pri_edge']:+.1f} | {r['i2_at_sec_edge']:+.1f} | "
                          f"{r['vc1_pp']:.1f}")
