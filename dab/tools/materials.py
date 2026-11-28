"""Step 5: same-size distributed-gap powder toroids vs the MICROLITE MP7109 pair.

Core: MKF shape "T 57/35/14" (Magnetics' 57 mm powder toroid size, 57.2 / 35.6 / 14.0 mm coated), 2 stacked
(28 mm, inside the MP7109 pair's 30.6 mm envelope). Per material:
- Lm from MKF's inductance matrix (N turns, material initial permeability, 25 C).
- core loss from MKF calculate_core_losses (iGSE) with the +-200 V square voltage and its magnetising current.
- leakage: the FD table of the MP7109 geometry (leakage is set by the sector geometry; FD showed < 1 % change with
  core mu; the 2.6 mm lower stack makes it about 2 % lower [est, de Leon height term], ignored).
The MICROLITE pair is run through the same MKF call (custom material, Steinmetz fits of the bulletin formula) as a
cross-check of the bulletin-formula numbers used so far.
"""
from __future__ import annotations

import functools
import json
import math
import sys

import numpy as np

import PyOpenMagnetics as P

import mp7109 as C
import mkf_mp7109 as MK

SHAPE = "T 57/35/14"


@functools.lru_cache(maxsize=None)
def core_json(material):
    if material == "MICROLITE 245":
        return json.dumps(MK.core())
    return json.dumps(P.calculate_core_data({"functionalDescription": {"type": "toroidal", "material": material,
                                                                       "shape": SHAPE, "gapping": [],
                                                                       "numberStacks": 2}}, False))


@functools.lru_cache(maxsize=None)
def coil_json(material, n):
    core = json.loads(core_json(material))
    coil = {"bobbin": P.create_basic_bobbin(core, False),
            "functionalDescription": [{"name": "Primary", "numberTurns": n, "numberParallels": 1,
                                       "isolationSide": "primary", "wire": "Round 1.00 - Grade 1"}]}
    return json.dumps(P.wind(coil, 1, [1.0], [0], []))


@functools.lru_cache(maxsize=None)
def lm(material, n):
    mag = {"core": json.loads(core_json(material)), "coil": json.loads(coil_json(material, n))}
    return P.calculate_inductance_matrix(mag, 100e3, {})["magnitude"]["Primary"]["Primary"]["nominal"]


@functools.lru_cache(maxsize=None)
def core_loss(material, f, n, v=200.0):
    core = json.loads(core_json(material))
    coil = json.loads(coil_json(material, n))
    T = 1 / f
    tu = np.linspace(0, T, 401)
    vv = np.where(tu < T / 2, v, -v)
    l_m = lm(material, n)
    lam = np.concatenate([[0.0], np.cumsum(0.5 * (vv[1:] + vv[:-1]) * np.diff(tu))])
    i = lam / l_m
    i -= 0.5 * (i.max() + i.min())
    op = {"name": "sq", "conditions": {"ambientTemperature": 25.0}, "excitationsPerWinding": [
        {"name": "Primary", "frequency": f,
         "current": {"waveform": {"data": list(map(float, i)), "time": list(map(float, tu))}},
         "voltage": {"waveform": {"data": list(map(float, vv)), "time": list(map(float, tu))}}}]}
    inputs = {"designRequirements": {"magnetizingInductance": {"nominal": l_m}, "turnsRatios": []},
              "operatingPoints": [op]}
    cl = P.calculate_core_losses(core, coil, inputs, {"coreLosses": "IGSE", "reluctance": "ZHANG"})
    return cl["coreLosses"], cl.get("magneticFluxDensityPeak")


def patch(material):
    """Point mp7109's Lm / core-loss / B functions (used by sweep.point) at this material."""
    if material == "MICROLITE 245 (bulletin)":
        import importlib
        importlib.reload(C)
        return
    C.lm_of_turns = lambda n, temp_c=25.0: lm(material, n) * (C.l_temp_factor(temp_c) if material.startswith("MICRO") else 1.0)
    C.core_loss_square = lambda v, f, n: core_loss(material, f, n, v)[0]
    C.bpk_square = lambda v, f, n: core_loss(material, f, n, v)[1]


if __name__ == "__main__":
    mats = json.loads(sys.argv[1]) if len(sys.argv) > 1 else ["MICROLITE 245"]
    for m in mats:
        pc, b = core_loss(m, 140e3, 26)
        print(f"{m:16s} AL {lm(m, 26)/676*1e9:6.1f} nH/N2  Lm(26 T) {lm(m, 26)*1e6:6.1f} uH  "
              f"140 kHz 26 T: B {b:.3f} T  Pcore {pc:5.1f} W", flush=True)
    print(f"bulletin formula, MP7109 pair, 26 T 140 kHz: B {C.bpk_square(200, 140e3, 26):.3f} T "
          f"Pcore {C.core_loss_square(200, 140e3, 26):.1f} W")
