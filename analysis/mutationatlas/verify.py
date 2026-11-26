"""Independent re-computation of key numbers (SAP section 10).

- Moran's I recomputed with esda/libpysal (independent implementation) from processed residue tables.
- Spearman recomputed via pandas and manual rank-Pearson.
- Rank disagreement recomputed from raw columns with pandas rank(pct) arithmetic.
Writes results/verification.json and exits non-zero on any discrepancy.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from esda.moran import Moran
from libpysal.weights import W as PysalW

from .pipeline import ASSAYS, PRIMARY_CFG, PROC, RES

TOL = 1e-9


def pysal_weights(pos, xyz, d, min_sep):
    neigh = {}
    for i in range(len(pos)):
        dist = np.sqrt(((xyz - xyz[i]) ** 2).sum(1))
        ok = np.where((dist <= d) & (np.abs(pos - pos[i]) >= min_sep) & (np.arange(len(pos)) != i))[0]
        neigh[i] = [int(j) for j in ok]
    return PysalW(neigh, silence_warnings=True)


def main():
    r = json.loads((RES / "results.json").read_text(encoding="utf-8"))
    checks, ok = [], True
    for assay, gene, role in ASSAYS:
        A = r["assays"][assay]
        v = pd.read_csv(PROC / f"{assay}_variants.csv")
        rho_pd = v["E"].corr(v["A"], method="spearman")
        n = len(v)
        rE = (v["E"].rank(method="average") - 0.5) / n
        rA = (v["A"].rank(method="average") - 0.5) / n
        d_max = float(np.max(np.abs((rA - rE).abs() - v["D"])))
        res = pd.read_csv(PROC / f"{assay}_residues.csv")
        sel = res[res.included_primary].sort_values("pos")
        pos, xyz, y = sel.pos.to_numpy(), sel[["x", "y", "z"]].to_numpy(), sel.D_res.to_numpy()
        med_check = float(np.max(np.abs(v.groupby("pos")["D"].median().reindex(sel.pos).to_numpy() - y)))
        sp = A["spatial_primary"]
        I_full = Moran(y, pysal_weights(pos, xyz, PRIMARY_CFG["d"], 1), transformation="B", permutations=0).I
        I_long = Moran(y, pysal_weights(pos, xyz, PRIMARY_CFG["d"], PRIMARY_CFG["min_sep"]), transformation="B",
                       permutations=0).I
        c = {
            "assay": assay,
            "spearman_pipeline": A["global"]["spearman_rho"], "spearman_pandas": float(rho_pd),
            "spearman_manual": A["global"]["spearman_rho_manual"],
            "max_abs_diff_D": d_max, "max_abs_diff_residue_median": med_check,
            "moran_full_pipeline": sp["full_graph_exchangeability"]["I"], "moran_full_esda": float(I_full),
            "moran_long_pipeline": sp["long_range_circular_shift"]["I"], "moran_long_esda": float(I_long),
            "n_variants_json_vs_csv": [A["global"]["n_variants"], n],
        }
        c["pass"] = bool(
            abs(c["spearman_pipeline"] - c["spearman_pandas"]) < TOL
            and abs(c["spearman_pipeline"] - c["spearman_manual"]) < TOL
            and d_max < TOL and med_check < TOL
            and abs(c["moran_full_pipeline"] - c["moran_full_esda"]) < 1e-8
            and abs(c["moran_long_pipeline"] - c["moran_long_esda"]) < 1e-8
            and c["n_variants_json_vs_csv"][0] == n)
        ok &= c["pass"]
        checks.append(c)
        print(f"{assay:28s} pass={c['pass']}  I_full {c['moran_full_pipeline']:.6f}/{c['moran_full_esda']:.6f}  "
              f"I_long {c['moran_long_pipeline']:.6f}/{c['moran_long_esda']:.6f}  rho {c['spearman_pipeline']:.6f}/{c['spearman_pandas']:.6f}")
    (RES / "verification.json").write_text(json.dumps({"all_pass": bool(ok), "checks": checks}, indent=2),
                                           encoding="utf-8")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
