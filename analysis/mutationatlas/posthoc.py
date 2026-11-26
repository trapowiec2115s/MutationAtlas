"""POST-HOC exploratory analyses (added 2026-11-27 AFTER the pre-registered results were seen).

Motivation (documented in SAP section 11): residue disagreement correlates with pLDDT, and both
pLDDT and burial are spatially autocorrelated; PTEN domains differ in median disagreement.
These analyses ask whether long-range spatial autocorrelation persists after removing
(a) linear effects of pLDDT and a burial proxy (C-alpha contact number), and
(b) domain-level mean differences (PTEN only; MSH2/BRCA1 lack comparable UniProt domain coverage).
They are NOT confirmatory and use their own BH-FDR family.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import stats as st
from .pipeline import ASSAYS, PRIMARY_CFG, PROC, RES, SEED, N_PERM, strip_null


def contact_number(struct: pd.DataFrame, radius: float = 10.0) -> pd.Series:
    xyz = struct[["x", "y", "z"]].to_numpy()
    D = st.distance_matrix(xyz)
    return pd.Series((D <= radius).sum(1) - 1, index=struct["pos"].to_numpy())


def residualise(y: np.ndarray, X: np.ndarray) -> np.ndarray:
    X1 = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    return y - X1 @ beta


def run_tests(vals, pos, xyz):
    cfg = PRIMARY_CFG
    W_full = st.contact_weights(xyz, pos, cfg["d"], 1)
    W_long = st.contact_weights(xyz, pos, cfg["d"], cfg["min_sep"])
    return {"full_graph_exchangeability": st.moran_permutation(vals, W_full, N_PERM, SEED),
            "long_range_circular_shift": st.moran_circular_shift(vals, W_long)}


def main():
    out = {"note": __doc__.strip(), "analyses": []}
    for assay, gene, role in ASSAYS:
        res = pd.read_csv(PROC / f"{assay}_residues.csv")
        struct = pd.read_csv(PROC / f"{gene}_structure.csv")
        cn = contact_number(struct)
        sel = res[res.included_primary].sort_values("pos").copy()
        sel["cn"] = sel["pos"].map(cn)
        pos, xyz = sel["pos"].to_numpy(), sel[["x", "y", "z"]].to_numpy()
        y = sel["D_res"].to_numpy()
        r_cn = float(pd.Series(y).corr(sel["cn"].reset_index(drop=True), method="spearman"))
        resid = residualise(y, sel[["plddt", "cn"]].to_numpy())
        out["analyses"].append({"assay": assay, "role": role, "adjustment": "OLS residual on pLDDT + contact number (10 A)",
                                "spearman_D_res_vs_contact_number": r_cn, "n_residues": int(len(sel)),
                                **run_tests(resid, pos, xyz)})
        if gene == "PTEN":
            dom = sel["domain"].to_numpy()
            centred = y - sel.groupby("domain")["D_res"].transform("median").to_numpy()
            out["analyses"].append({"assay": assay, "role": role,
                                    "adjustment": "domain-median centred (UniProt Phosphatase / C2 / unannotated)",
                                    "n_residues": int(len(sel)), "domains": sorted(set(dom)),
                                    **run_tests(centred, pos, xyz)})
    ps = [a[k]["p_one_sided"] for a in out["analyses"] for k in ("full_graph_exchangeability", "long_range_circular_shift")]
    qs = iter(st.benjamini_hochberg(ps))
    for a in out["analyses"]:
        for k in ("full_graph_exchangeability", "long_range_circular_shift"):
            a[k]["q_bh_posthoc"] = float(next(qs))
    (RES / "posthoc.json").write_text(json.dumps(strip_null(out), indent=2), encoding="utf-8")
    for a in out["analyses"]:
        f, c = a["full_graph_exchangeability"], a["long_range_circular_shift"]
        print(f"{a['assay']:28s} {a['adjustment'][:30]:30s} full I={f['I']:.3f} p={f['p_one_sided']:.4f} | "
              f"LR I={c['I']:.3f} p={c['p_one_sided']:.4f} q={c['q_bh_posthoc']:.4f}")


if __name__ == "__main__":
    main()
