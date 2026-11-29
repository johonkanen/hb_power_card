"""Series inductance from an in-circuit operating point (no LCR meter, transformer stays in the device).

Give the measured output power, the commanded phase shift and the two bus voltages; the script finds the total
series inductance Ls (transformer leakage + leads, primary referred) for which the exact DAB waveform of dab_wave
(split capacitors 2 x 4.2 uF for AC as in dab_wave, magnetising inductance) delivers that power at that phase. The plain formula
P = V1 V2 phi (pi - phi) / (2 pi^2 f L) reads about 9 % low at 2 kW because it ignores the split-capacitor ripple.

Use a point at >= 1.5 kW with ZVS on both bridges: at light load the dead time shifts the effective phase
(dead-time effect, step 6), which this model does not include.

    python3 ls_from_phase.py P_W phi_deg V1 V2 [f_kHz=140] [N=26]
    e.g. python3 ls_from_phase.py 2000 14.6 400 400       -> about 5.8 uH
Built unit (20 T): pass N=20 so Lm is the 20-turn value.
"""
from __future__ import annotations

import sys

from scipy.optimize import brentq

import dab_wave as W
import mp7109 as C


def ls_from_phase(p, phi, v1, v2, f=140e3, n=26, temp=60.0):
    lm = C.lm_of_turns(n, temp)
    fn = lambda ls: W.summary(W.waveform(W.coupled_L(ls, lm, 1.0, 0.5), f, phi, V1=v1 / 2, V2=v2 / 2,
                                         npts=720))["P2"] - p
    return brentq(fn, 1.5e-6, 40e-6, xtol=1e-9)     # below ~1 uH the split-cap resonance breaks the model


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 4:
        sys.exit(__doc__)
    p, phi, v1, v2 = map(float, a[:4])
    f = float(a[4]) * 1e3 if len(a) > 4 else 140e3
    n = int(a[5]) if len(a) > 5 else 26
    ls = ls_from_phase(p, phi, v1, v2, f, n)
    print(f"Ls total (leakage + leads) = {ls * 1e6:.2f} uH   [{p:.0f} W at {phi:.2f} deg, {v1:.0f}/{v2:.0f} V, "
          f"{f / 1e3:.0f} kHz, Lm of {n} T]")
