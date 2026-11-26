#!/usr/bin/env python3
"""Minimal PyOpenMagnetics (1.7.41) toroid example: two windings on stacked toroids, inductance matrix and leakage.

Findings of 2026-11-26 (planning session), keep them in mind:
- P.wind() on a toroid fails with bobbin "Dummy" ("Turns not created: the winding does not fit its window").
  It works with a bobbin from P.create_basic_bobbin(core, False).
- sectionsOrientation "contiguous" and "overlapping" give the SAME result here: both windings are spread over the
  full 360 degrees and Lsc is about 1.3 uH for 20:20. MKF did not sector the windings, so this does NOT model a
  sector-wound toroid (primary on one arc, secondary on the other), which is what gives the DAB its series inductance.
- Shape / material below are stand-ins (T 57/35/14, High Flux 125): MKF has no MP7109 shape and no MICROLITE
  material ("Amorphous" in MKF is Magnetics' mu 4000 cut-core alloy). Define both as custom entries.
"""
import PyOpenMagnetics as P


def magnetic(n1=20, n2=20, stacks=2, orient="contiguous", wire="Round 1.00 - Grade 1",
             shape="T 57/35/14", material="High Flux 125"):
    core = P.calculate_core_data({"functionalDescription": {"type": "toroidal", "material": material, "shape": shape,
                                                            "gapping": [], "numberStacks": stacks}}, False)
    coil = {"bobbin": P.create_basic_bobbin(core, False),
            "functionalDescription": [
                {"name": "Primary", "numberTurns": n1, "numberParallels": 1, "isolationSide": "primary", "wire": wire},
                {"name": "Secondary", "numberTurns": n2, "numberParallels": 1, "isolationSide": "secondary", "wire": wire}],
            "sectionsOrientation": orient, "layersOrientation": "overlapping"}
    return {"core": core, "coil": P.wind(coil, 1, [0.5, 0.5], [0, 1], [])}


def matrix(mag, f=100e3):
    names = [w["name"] for w in mag["coil"]["functionalDescription"]]
    lm = P.calculate_inductance_matrix(mag, f, {})["magnitude"]
    return [[lm[a][b]["nominal"] for b in names] for a in names]


if __name__ == "__main__":
    for orient in ("contiguous", "overlapping"):
        L = matrix(magnetic(orient=orient))
        print(f"{orient:11s} L11 {L[0][0]*1e6:6.1f} uH  Lsc {(L[0][0]-L[0][1]**2/L[1][1])*1e6:5.2f} uH")
