"""Step 7: MAS JSON of the recommended design (MICROLITE rewind, 26 T : 26 T, 6 P + 6 S sectors, 1500 x 0.05 litz).

MKF's winder cannot place sector windings on a toroid (plan section 5), so the coil is built here by hand:
- 12 sectors on a 30 deg pitch, P at 0, 60, ... 300 deg, S at 30, 90, ... 330 deg (sector centres);
  turns per sector 5, 4, 4, 5, 4, 4 (both windings; the 5-turn sectors opposite each other);
- inside diameter: 2 turns per layer side by side (28 deg arc at the ID holds 2 x 3.4 mm), layers nest inwards,
  the 5th turn on a third layer; outside diameter: one layer, turns spread over the sector's 28 deg;
- every turn's coordinates (ID position) / additionalCoordinates (OD position) / rotation follow MKF's toroid
  convention as produced by PyOpenMagnetics' own wind() (cartesian, metres, rotation in degrees).
The core is the custom MKF core of mkf_mp7109.py. The wire is MKF's Elektrisola 1000 x 0.05 double-served litz entry
changed to 1500 strands, 3.4 mm OD (user stock, silk served; OD from the user's "about 3.4 mm" [est]).
The P <-> S barrier is 3 layers of tape (user construction), not described in the coil. Operating points: 2 kW 400/400 V and 4 kW 400/360 V at 140 kHz from
dab_wave (winding voltages ±V/2 and currents, both into the dotted terminal: i1 + i2 = magnetising current; Lm 330 uH hot,
Ls 6.34 uH incl. 0.5 uH leads: 4 deg sector gap with the tape between the windings).
MKF checks printed at the end: its inductance matrix (Lm) and its leakage, which for this toroid is not trusted
(see DAB_4KW.md section 4).

Writes dab/mas/dab_4kw_microlite_26t_6s6.json.
"""
from __future__ import annotations

import copy
import json
import math
import os

import numpy as np

import PyOpenMagnetics as P

import dab_wave as W
import mkf_mp7109 as MK
import mp7109 as C
from sweep import wave_at

N = 26
PAIRS = 6
PITCH = 360.0 / (2 * PAIRS)
GAP = 2.0
D = 3.4e-3
TURNS = [5, 4, 4, 5, 4, 4]
F = 140e3
LS, LM = 6.34e-6, C.lm_of_turns(N, 100.0)
OUT = os.path.join(os.path.dirname(__file__), "..", "mas", "dab_4kw_microlite_26t_6s6.json")


def wire():
    w = copy.deepcopy(P.find_wire_by_name("Litz 1000x0.05 - Grade 1 - Double Served"))
    w["name"] = "Litz 1500x0.05 silk served (user stock, OD about 3.4 mm)"
    w["numberConductors"] = 1500
    w["outerDiameter"] = {"nominal": D}
    return w


def sector_turns(winding, k, n, centre):
    """Turn dicts of one sector."""
    r_id0 = C.ID_CASE / 2 - D / 2
    r_od = C.OD_CASE / 2 + D / 2
    span = PITCH - GAP
    turns = []
    for j in range(n):
        layer, pos = divmod(j, 2)
        in_layer = min(2, n - 2 * layer)
        r_id = r_id0 - layer * D * math.sqrt(3) / 2
        step = math.degrees(D / r_id)
        a_id = centre + (pos - (in_layer - 1) / 2) * step
        a_od = centre + (j - (n - 1) / 2) * span / n
        a = math.radians(a_id)
        b = math.radians(a_od)
        turns.append({
            "name": f"{winding} sector {k} turn {j}", "winding": winding, "parallel": 0,
            "section": f"{winding} sector {k}", "layer": f"{winding} sector {k} layer {layer}",
            "coordinateSystem": "cartesian", "coordinates": [r_id * math.cos(a), r_id * math.sin(a)],
            "additionalCoordinates": [[r_od * math.cos(b), r_od * math.sin(b)]],
            "rotation": a_id, "orientation": "clockwise", "crossSectionalShape": "round",
            "dimensions": [D, D], "length": 2 * ((C.OD_CASE - C.ID_CASE) / 2 + D + 2 * C.HT_CASE + D)})
    return turns


def coil(core):
    w = wire()
    fdesc = [{"name": "Primary", "numberTurns": N, "numberParallels": 1, "isolationSide": "primary", "wire": w},
             {"name": "Secondary", "numberTurns": N, "numberParallels": 1, "isolationSide": "secondary", "wire": w}]
    sections, layers, turns = [], [], []
    for k in range(2 * PAIRS):
        winding = "Primary" if k % 2 == 0 else "Secondary"
        idx = k // 2
        n = TURNS[idx]
        centre = k * PITCH
        name = f"{winding} sector {idx}"
        pw = [{"winding": winding, "parallelsProportion": [1.0], "connections": None}]
        sections.append({"name": name, "type": "conduction", "coordinateSystem": "polar",
                         "coordinates": [D, centre], "dimensions": [2 * D, PITCH - GAP],
                         "partialWindings": pw, "layersOrientation": "overlapping",
                         "windingStyle": "windByConsecutiveTurns", "group": "Default group",
                         "margin": [0.0, 0.0], "fillingFactor": None, "layersAlignment": None,
                         "numberLayers": math.ceil(n / 2), "windingOrder": None, "windingWindow": None})
        for layer in range(math.ceil(n / 2)):
            layers.append({"name": f"{name} layer {layer}", "section": name, "type": "conduction",
                           "coordinateSystem": "polar", "coordinates": [D / 2 + layer * D, centre],
                           "dimensions": [D, PITCH - GAP], "partialWindings": pw, "orientation": "overlapping",
                           "turnsAlignment": "centered", "windingStyle": "windByConsecutiveTurns",
                           "fillingFactor": None, "insulationMaterial": None, "additionalCoordinates": None})
        turns += sector_turns(winding, idx, n, centre)
    group = {"name": "Default group", "type": "wound", "coordinateSystem": "polar",
             "coordinates": [C.R_IN, 0.0], "dimensions": [C.R_IN, 360.0], "sectionsOrientation": "contiguous",
             "partialWindings": [{"winding": w_, "parallelsProportion": [1.0], "connections": None}
                                 for w_ in ("Primary", "Secondary")], "pcb": None, "windingWindow": None}
    return {"bobbin": P.create_basic_bobbin(core, False), "functionalDescription": fdesc,
            "groupsDescription": [group], "sectionsDescription": sections, "layersDescription": layers,
            "turnsDescription": turns}


def operating_point(name, p, v1, v2):
    L = W.coupled_L(LS, LM, 1.0, 0.5)
    phi, w = wave_at(L, F, p, v1, v2)
    t = np.asarray(w["t"]) - w["t"][0]
    T = 1 / F
    sel = t <= T
    t, i1, i2 = t[sel], np.asarray(w["i1"])[sel], np.asarray(w["i2"])[sel]
    vp = np.where(t < T / 2, v1 / 2, -v1 / 2)
    sh = phi / 360 * T
    vs = np.where(((t - sh) % T) < T / 2, v2 / 2, -v2 / 2)
    ex = lambda nm, i, v: {"name": nm, "frequency": F,
                           "current": {"waveform": {"time": t.tolist(), "data": i.tolist()}},
                           "voltage": {"waveform": {"time": t.tolist(), "data": v.tolist()}}}
    return {"name": f"{name}: {p / 1e3:.0f} kW {v1}/{v2} V, phase {phi:.1f} deg",
            "conditions": {"ambientTemperature": 60.0},
            "excitationsPerWinding": [ex("Primary", i1, vp), ex("Secondary", i2, vs)]}


def build():
    core = MK.core()
    inputs = {"designRequirements": {
        "name": "DAB transformer with integrated series inductance (sector-wound toroid)",
        "magnetizingInductance": {"nominal": LM},
        "turnsRatios": [{"nominal": 1.0}],
        "leakageInductance": [{"nominal": LS - 0.5e-6, "minimum": 4.5e-6, "maximum": 7.0e-6}],
        "insulation": {"standards": ["IEC 61010-1"], "insulationType": "Reinforced", "pollutionDegree": "P2",
                       "overvoltageCategory": "OVC-II", "altitude": {"maximum": 2000}, "mainSupplyVoltage":
                       {"nominal": 230}, "cti": "Group IIIA"},
        "topology": "Dual Active Bridge Converter"},
        "operatingPoints": [operating_point("continuous", 2000, 400, 400),
                            operating_point("1 s peak, low corner", 4000, 400, 360)]}
    mas = {"inputs": inputs, "magnetic": {"core": core, "coil": coil(core),
                                          "manufacturerInfo": {"name": "hand wound",
                                                               "reference": "dab-4kw step 7"}}}
    return mas


if __name__ == "__main__":
    mas = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(mas, fh, indent=1)
    print("wrote", os.path.relpath(OUT), "turns:", len(mas["magnetic"]["coil"]["turnsDescription"]))
    mag = mas["magnetic"]
    for what, fn in (("inductance matrix", lambda: P.calculate_inductance_matrix(mag, 100e3, {})),
                     ("leakage", lambda: P.calculate_leakage_inductance(mag, 100e3, 0))):
        try:
            r = fn()
            if what == "leakage":
                print("MKF leakage per winding (uH):",
                      [round(x["nominal"] * 1e6, 2) for x in r["leakageInductancePerWinding"]])
            else:
                m = r["magnitude"]
                print("MKF L11 %.1f uH, L12 %.1f uH" % (m["Primary"]["Primary"]["nominal"] * 1e6,
                                                         m["Primary"]["Secondary"]["nominal"] * 1e6))
        except Exception as e:                                     # MKF checks are informative only
            print(what, "failed:", str(e)[:200])
