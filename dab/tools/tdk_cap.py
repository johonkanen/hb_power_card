"""TDK C5750X6S2W225K250KA characteristic data (user download 2026-11-28 from product.tdk.com, CSV in
reference/datasheets/tdk_C5750X6S2W225K250KA/) and the split-capacitor check of the DAB card.

Split-cap currents: the winding current enters the capacitor midpoint (MID) and divides between the upper and lower
halves; with a stiff DC bus (bulk + 6 x 100 nF at the bridge) each half carries half of the AC current, shared by the
parts of that half (3 fitted, footprint for 4). Loss per part = sum over harmonics I_k,rms^2 ESR(f_k) with TDK's ESR
curve (small signal, 0 V bias: the ESR at 200 V bias is not published, so this is an assumption). Temperature rise:
TDK's ripple curves at 100 kHz / 500 kHz / 1 MHz give dT vs I_rms; dT / (I^2 ESR(f)) is TDK's test-board thermal
resistance, used with the summed loss.
"""
from __future__ import annotations

import csv
import math
import os

import numpy as np

DIR = os.path.join(os.path.dirname(__file__), "..", "..", "reference", "datasheets", "tdk_C5750X6S2W225K250KA")


def _blocks(name):
    """Return {label: (x array, y array)} for every data block of a TDK graph CSV."""
    out, label, xs, ys = {}, None, [], []
    with open(os.path.join(DIR, name), encoding="utf-8-sig") as fh:
        for row in csv.reader(fh):
            if not row or not row[0].strip():
                continue
            try:
                x, y = float(row[0]), float(row[1])
                xs.append(x); ys.append(y)
            except (ValueError, IndexError):
                if row[0].startswith("C5750"):
                    if label and xs:
                        out[label] = (np.array(xs), np.array(ys))
                    label, xs, ys = row[0], [], []
    if label and xs:
        out[label] = (np.array(xs), np.array(ys))
    return out


ESR_F, ESR_V = next(iter(_blocks("esr.csv").values()))
DCB_V, DCB_C = next(iter(_blocks("dc_bias.csv").values()))
RIPPLE = _blocks("ripple_temp_rise.csv")


def esr(f):
    return float(np.exp(np.interp(np.log(f), np.log(ESR_F), np.log(ESR_V))))


def c_bias(v):
    return float(np.interp(v, DCB_V, DCB_C))


def rth_from_ripple():
    """TDK test-board thermal resistance (K/W) per ripple-curve frequency, from the upper half of each curve."""
    out = {}
    for label, (i, dt) in RIPPLE.items():
        f = float(label.split("(")[1].split("kHz")[0]) * 1e3 if "kHz" in label else \
            float(label.split("(")[1].split("MHz")[0]) * 1e6
        sel = i > 0.5 * i.max()
        out[f] = float(np.median(dt[sel] / (i[sel] ** 2 * esr(f))))
        out[f"Imax_dT20_{f/1e3:.0f}kHz"] = float(np.interp(20.0, dt, i))
    return out


def per_part(wave, n_parts=3, harmonics=60):
    """Harmonic RMS currents per part from the winding current i1 (one period), loss and rise."""
    t, i = wave["t"], wave["i1"]
    M = 4096
    tu = np.linspace(t[0], t[-1], M, endpoint=False)
    iu = np.interp(tu, t, i)
    F = np.fft.rfft(iu) / M
    f0 = 1 / (t[-1] - t[0])
    p, irms2 = 0.0, 0.0
    for k in range(1, min(harmonics, len(F))):
        ik = 2 * abs(F[k]) / math.sqrt(2) / 2 / n_parts      # rms of harmonic k, half per side, shared
        p += ik ** 2 * esr(k * f0)
        irms2 += ik ** 2
    return {"I_rms_part": math.sqrt(irms2), "P_part": p}


if __name__ == "__main__":
    print("ESR: 100 kHz %.1f mOhm, 140 kHz %.1f, 200 kHz %.1f, 500 kHz %.1f, 1 MHz %.1f" %
          tuple(esr(f) * 1e3 for f in (100e3, 140e3, 200e3, 500e3, 1e6)))
    print("C at 200 V %.2f uF, 225 V %.2f uF, 250 V %.2f uF" % tuple(c_bias(v) * 1e6 for v in (200, 225, 250)))
    print("ripple-curve frequencies:", list(RIPPLE))
    print("test-board Rth and I for 20 K rise:", {k: round(v, 2) for k, v in rth_from_ripple().items()})
