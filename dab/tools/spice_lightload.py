"""Light-load SPICE scan: phase grid at a fixed dead time (the closed loop would pick the phase), R_off 3.3."""
import json, sys
import dab_spice as S
for v1, v2, P, td, phis in json.loads(sys.argv[1]):
    for ph in phis:
        try:
            phi, t, d = S.run(v1, v2, P, td, 4, phi=ph, r_off=3.3, reltol=1e-3)
            r = S.analyse(t, d, 4, td, phi, v1, v2)
            out = {"case": [v1, v2, P, td], "phi": ph, "P_out": round(r["P_out"], 1), "I1rms": round(r["I1rms"], 2)}
            for k in ("h1", "l1", "h2", "l2"):
                out[k] = {kk: round(vv, 2) for kk, vv in r[k].items()}
        except Exception as e:
            out = {"case": [v1, v2, P, td], "phi": ph, "error": str(e)[:200]}
        print(json.dumps(out), flush=True)
