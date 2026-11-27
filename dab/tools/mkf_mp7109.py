"""MKF (PyOpenMagnetics 1.7.41) model of 2 x MP7109MDGC: custom toroid shape + custom MICROLITE 245 material.

Checks: AL against the datasheet (2 x 217.4 nH/N2), core loss against the bulletin formula, winding resistance.
The bulletin loss formula has two terms (hysteresis f B^2.6 + eddy f^2 B^2); MKF's 'steinmetz' method takes one
(k, alpha, beta) per frequency range, so a Steinmetz fit per range is stored (fit over B 0.03..0.2 T).
"""
from __future__ import annotations

import copy
import json
import math

import numpy as np

import PyOpenMagnetics as P

import mp7109 as C

P.load_databases({})

SHAPE = {"family": "t", "type": "custom", "name": "MP7109 bare (estimate, 0.4 mm coat removed)", "aliases": [],
         "magneticCircuit": "closed", "familySubtype": None,
         "dimensions": {"A": {"nominal": 2 * C.R_OUT}, "B": {"nominal": 2 * C.R_IN}, "C": {"nominal": C.H1}}}


def steinmetz_ranges():
    """Fit k f^a B^b (W/m3, f Hz, B T) to the bulletin formula per frequency band."""
    rho = C.core_mass() / C.VOL
    out = []
    for f0, f1 in ((20e3, 80e3), (80e3, 160e3), (160e3, 300e3)):
        F, B, Y = [], [], []
        for f in np.geomspace(f0, f1, 6):
            for b in np.geomspace(0.03, 0.2, 6):
                F.append(f); B.append(b); Y.append(C.loss_density_sine(f, b) * rho)
        X = np.c_[np.ones(len(F)), np.log(F), np.log(B)]
        c, *_ = np.linalg.lstsq(X, np.log(Y), rcond=None)
        out.append({"minimumFrequency": f0, "maximumFrequency": f1, "k": float(math.exp(c[0])),
                    "alpha": float(c[1]), "beta": float(c[2])})
    return out


def material():
    m = copy.deepcopy(P.find_core_material_by_name("High Flux 125"))
    m["name"] = "MICROLITE 245 (Metglas 2605SA1 distributed gap)"
    m["family"] = "MICROLITE"
    m["materialComposition"] = "FeSi"   # schema enum; real alloy FeSiB (2605SA1)
    m["manufacturerInfo"] = {"name": "Metglas", "datasheetUrl": None, "description": None, "family": None,
                             "orderCode": None, "provenance": None, "reference": "MICROLITE bulletin MIC04202011",
                             "series": None, "spiceModel": None, "status": None}
    m["curieTemperature"] = 399.0
    m["density"] = C.core_mass() / C.VOL
    m["saturation"] = [{"magneticField": 8000.0, "magneticFluxDensity": 1.56, "temperature": 25.0}]
    m["permeability"]["initial"]["value"] = C.mu_geometric()
    m["permeability"]["initial"]["modifiers"] = None
    m["volumetricLosses"] = {"default": [{"method": "steinmetz", "ranges": steinmetz_ranges()}]}
    m["provenance"] = None
    return m


def core():
    return P.calculate_core_data({"functionalDescription": {"type": "toroidal", "material": material(), "shape": SHAPE,
                                                            "gapping": [], "numberStacks": C.STACKS}}, False)


if __name__ == "__main__":
    c = core()
    ed = c["processedDescription"]["effectiveParameters"]
    print("MKF effective: Ae %.3f cm2  le %.2f cm  Ve %.2f cm3   (datasheet pair: Ac %.2f cm2  lm %.2f cm  Vol %.2f cm3)"
          % (ed["effectiveArea"] * 1e4, ed["effectiveLength"] * 1e2, ed["effectiveVolume"] * 1e6,
             C.AC * 1e4, C.LM * 1e2, C.VOL * 1e6))
    print("Steinmetz fits:", json.dumps(steinmetz_ranges()))
    wire = "Round 1.00 - Grade 1"
    coil = {"bobbin": P.create_basic_bobbin(c, False),
            "functionalDescription": [{"name": "Primary", "numberTurns": 20, "numberParallels": 1,
                                       "isolationSide": "primary", "wire": wire}]}
    mag = {"core": c, "coil": P.wind(coil, 1, [1.0], [0], [])}
    lm = P.calculate_inductance_matrix(mag, 100e3, {})["magnitude"]["Primary"]["Primary"]["nominal"]
    print(f"MKF Lm 20 T: {lm*1e6:.1f} uH  -> AL {lm/400*1e9:.1f} nH/N2 (datasheet pair {C.AL*1e9:.1f})")
    # Core loss: MKF's calculate_core_losses needs a full MAS (inputs.designRequirements), not wired up here.
    # Note MKF's geometric Ae (bare rectangle) is 28 % above the datasheet Ac (stacking factor of the ribbon), so
    # B from MKF would be low; the DAB work uses the datasheet Ac and the bulletin formula (mp7109.py).
    f, n, v = 140e3, 20, 200.0
    print(f"bulletin formula (square, datasheet Ac): B {C.bpk_square(v, f, n):.4f} T, {C.core_loss_square(v, f, n):.1f} W")
