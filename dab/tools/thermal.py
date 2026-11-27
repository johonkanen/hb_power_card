"""Thermal network of the transformer pressed against the heatsink wall through a thermal gap pad (user 2026-11-27).

Geometry: the toroid stands with one flat face (the winding turns crossing that face) on the pad; the pad sits on the
heatsink (PE). Heat paths (all [est], low / nominal / high bounds below):
  core --(epoxy coat + wire jacket, line contacts of all turns)--> winding copper
  winding copper --(along the strands to the pad-side face of each turn)--> pad-side turns
  pad-side turns --(wire jacket on the pad side + pad)--> heatsink
  plus free convection from the other surfaces of the part, in parallel, to the box air (taken = heatsink temp).
Copper loss is generated in the winding node, core loss in the core node. The far-side copper hot spot is the
winding node plus the along-strand drop.
"""
from __future__ import annotations

import math

COAT_T, COAT_K = 0.4e-3, 0.5          # epoxy case of the MICROLITE core
JACKET_T, JACKET_K = 0.3e-3, 0.25     # litz jacket (PTFE / silicone class)
CU_K = 390.0


def network(n_turns_total, a_cu, turn_len, pad_t=2e-3, pad_k=3.0, face_contact=1.5e-3, core_contact_w=1.0e-3,
            h_conv=8.0, a_conv=0.013):
    """Returns thermal resistances in K/W.
    n_turns_total: both windings; a_cu: copper area per turn; face_contact: m2 of turns touching the pad (through the
    conformed pad); core_contact_w: effective contact width of a round wire on the flat core surface."""
    a_core = n_turns_total * turn_len * core_contact_w
    r_core_w = (COAT_T / COAT_K + JACKET_T / JACKET_K) / a_core
    # along-strand: a uniformly heated half turn conducting to the pad face: L/(3 k A) per turn, turns in parallel
    r_along = (turn_len / 2) / (3 * CU_K * a_cu) / n_turns_total
    r_face = (JACKET_T / JACKET_K + pad_t / pad_k) / face_contact
    r_conv = 1 / (h_conv * a_conv)
    return {"core_w": r_core_w, "along": r_along, "face": r_face, "conv": r_conv}


def temps(p_core, p_cu, r):
    """Rise above the heatsink of the pad-side winding, the far-side copper and the core."""
    # winding node -> (face || conv) -> heatsink; the copper hot spot adds the along-strand drop for p_cu + p_core
    r_out = 1 / (1 / (r["face"] + r["along"]) + 1 / r["conv"])
    t_w = (p_core + p_cu) * r_out
    t_core = t_w + p_core * r["core_w"]
    return {"winding": t_w, "core": t_core}


BOUNDS = {
    "low (good pad, good contact)": dict(pad_t=1.0e-3, pad_k=5.0, face_contact=2.0e-3, core_contact_w=1.5e-3),
    "nominal": dict(pad_t=2.0e-3, pad_k=3.0, face_contact=1.5e-3, core_contact_w=1.0e-3),
    "high (thick soft pad, poor contact)": dict(pad_t=3.0e-3, pad_k=1.5, face_contact=1.0e-3, core_contact_w=0.5e-3),
}


if __name__ == "__main__":
    a_cu = 2.36e-6
    tl = 0.091
    cases = [("built: 20 T 4+4, 0.1 litz", 40, 17.4, 15.3), ("built, 0.04 litz", 40, 17.4, 7.4),
             ("140 kHz 26 T 6+6, 0.04 litz", 52, 9.1, 9.2), ("140 kHz 24 T 5+5, 0.04 litz", 48, 11.1, 8.5)]
    for bname, kw in BOUNDS.items():
        print("==", bname)
        for name, n, pc, pcu in cases:
            r = network(n, a_cu, tl, **kw)
            t = temps(pc, pcu, r)
            print(f"  {name:30s} core {pc:4.1f} W cu {pcu:4.1f} W | R face {r['face']:.2f} along {r['along']:.2f} "
                  f"core-w {r['core_w']:.2f} conv {r['conv']:.1f} K/W | rise: winding {t['winding']:4.0f} K, "
                  f"core {t['core']:4.0f} K")
