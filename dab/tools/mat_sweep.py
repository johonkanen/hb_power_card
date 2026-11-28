"""Step 5 sweep: sweep.point per material (materials.patch), f x N x pairs x gap x litz."""
import json, sys
import materials as M
import sweep as S

spec = json.loads(sys.argv[1])
for mat in spec["materials"]:
    M.patch(mat)
    for f in spec["f"]:
        for N in spec["N"]:
            for p in spec["pairs"]:
                for g in spec["gap"]:
                    for lz in spec["litz"]:
                        try:
                            r = S.point(f * 1e3, N, p, g, lz)
                        except Exception as e:
                            print(json.dumps({"material": mat, "f_kHz": f, "N": N, "pairs": p, "gap_deg": g,
                                              "error": str(e)[:200]}), flush=True)
                            continue
                        r["material"] = mat
                        print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}),
                              flush=True)
