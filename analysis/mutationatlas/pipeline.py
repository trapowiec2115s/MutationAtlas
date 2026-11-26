"""MutationAtlas analysis pipeline.  Implements docs/statistical_analysis_plan.md (v1.0).

Run:  python -m mutationatlas.pipeline   (from the analysis/ directory, or via scripts/run_all.ps1/.sh)
"""
from __future__ import annotations

import json
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as ss

from . import stats as st
from .structure import assign_domain, load_pae, structure_table, uniprot_domains
from .variants import process_assay

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
RES = ROOT / "results"
SEED = 20261127
N_PERM = 9999
N_BOOT = 2000

PROTEINS = {"BRCA1": "P38398", "PTEN": "P60484", "MSH2": "P43246"}
ASSAYS = [  # (assay id, gene, role) -- pre-specified in SAP section 2
    ("BRCA1_HUMAN_Findlay_2018", "BRCA1", "primary"),
    ("PTEN_HUMAN_Mighell_2018", "PTEN", "primary"),
    ("MSH2_HUMAN_Jia_2020", "MSH2", "primary"),
    ("PTEN_HUMAN_Matreyek_2021", "PTEN", "secondary"),
]
PRIMARY_CFG = dict(d=10.0, min_sep=5, plddt=70.0, nvar=5, pae=None)
SENSITIVITY = [  # (label, overrides) -- SAP sections 6-7 and 9
    ("d=8A", dict(d=8.0)), ("d=12A", dict(d=12.0)), ("d=15A", dict(d=15.0)),
    ("pLDDT>=90", dict(plddt=90.0)), ("pLDDT>=50", dict(plddt=50.0)),
    ("n_var>=3", dict(nvar=3)), ("n_var>=10", dict(nvar=10)),
    ("seq-excl k=2", dict(min_sep=3)), ("seq-excl k=8", dict(min_sep=9)), ("seq-excl k=12", dict(min_sep=13)),
    ("PAE<=10A edges", dict(pae=10.0)),
]


def read_seq(fasta: Path) -> str:
    lines = fasta.read_text(encoding="utf-8").strip().splitlines()
    return "".join(l.strip() for l in lines if not l.startswith(">"))


def load_assay(assay: str, gene: str, ref_meta: pd.DataFrame):
    acc = PROTEINS[gene]
    useq = read_seq(RAW / gene / f"uniprot_{acc}.fasta")
    meta = ref_meta.loc[assay]
    raw = pd.read_csv(RAW / "proteingym" / "assays" / f"{assay}.csv")
    clean, excluded, rep = process_assay(raw, useq, meta["target_seq"])
    am = pd.read_csv(RAW / gene / "alphamissense_aa_substitutions.csv")
    am = am.rename(columns={"protein_variant": "variant", "am_pathogenicity": "A", "am_class": "am_class"})
    # AlphaMissense numbering must be on the same UniProt sequence: validate ref residues.
    am_ref_ok = am["variant"].str[0].to_numpy() == np.array(
        [useq[int(v[1:-1]) - 1] for v in am["variant"]])
    if not am_ref_ok.all():
        raise RuntimeError(f"{(~am_ref_ok).sum()} AlphaMissense ref residues disagree with UniProt {acc}")
    m = clean.merge(am, on="variant", how="left", validate="1:1")
    n_unmatched = int(m["A"].isna().sum())
    m = m.dropna(subset=["A"]).reset_index(drop=True)
    m["E"] = -m["dms_score"]  # SAP section 4: higher = more damaging
    m["r_E"], m["r_A"], m["D"], m["S"] = st.disagreement(m["E"].to_numpy(), m["A"].to_numpy())
    rep.update({
        "uniprot": acc, "uniprot_length": len(useq),
        "assay_seq_identical_to_uniprot": bool(meta["target_seq"] == useq),
        "alphamissense_rows": int(len(am)), "alphamissense_ref_mismatches": 0,
        "n_unmatched_to_alphamissense": n_unmatched, "n_matched": int(len(m)),
        "n_residues_matched": int(m["pos"].nunique()),
        "raw_DMS_directionality": int(meta["raw_DMS_directionality"]),
        "raw_DMS_phenotype_name": str(meta["raw_DMS_phenotype_name"]),
        "selection_assay": str(meta["selection_assay"]), "first_author": str(meta["first_author"]),
        "year": int(meta["year"]), "doi": str(meta["jo"]), "title": str(meta["title"]),
        "dms_score_min": float(m["dms_score"].min()), "dms_score_max": float(m["dms_score"].max()),
        "dms_n_tied_values": int(m["dms_score"].duplicated(keep=False).sum()),
    })
    return m, excluded, rep, useq


def residue_table(m: pd.DataFrame, struct: pd.DataFrame, domains: pd.DataFrame) -> pd.DataFrame:
    r = (m.groupby("pos").agg(ref=("ref", "first"), n_var=("D", "size"), D_res=("D", "median"),
                              S_res=("S", "median"), E_med=("E", "median"), A_med=("A", "median"),
                              rE_med=("r_E", "median"), rA_med=("r_A", "median"))
         .reset_index())
    r = r.merge(struct[["pos", "x", "y", "z", "plddt", "plddt_category"]], on="pos", how="left")
    r["domain"] = r["pos"].map(lambda p: assign_domain(p, domains))
    return r


def spatial_suite(res: pd.DataFrame, pae_full: np.ndarray, cfg: dict, value: str = "D_res",
                  with_block: bool = False) -> dict:
    sel = res[(res.n_var >= cfg["nvar"]) & (res.plddt >= cfg["plddt"]) & res.x.notna()].sort_values("pos")
    pos = sel["pos"].to_numpy()
    xyz = sel[["x", "y", "z"]].to_numpy()
    vals = sel[value].to_numpy()
    pae = pae_full[np.ix_(pos - 1, pos - 1)] if cfg.get("pae") else None
    out = {"config": cfg, "n_residues": int(len(sel)), "value": value}
    if len(sel) < 10 or np.allclose(vals, vals[0]):
        out["error"] = "fewer than 10 residues or constant values; not tested"
        return out
    W_full = st.contact_weights(xyz, pos, cfg["d"], 1, pae, cfg.get("pae"))
    W_long = st.contact_weights(xyz, pos, cfg["d"], cfg["min_sep"], pae, cfg.get("pae"))
    out["full_graph_exchangeability"] = st.moran_permutation(vals, W_full, N_PERM, SEED)
    out["long_range_exchangeability"] = st.moran_permutation(vals, W_long, N_PERM, SEED)
    out["long_range_circular_shift"] = st.moran_circular_shift(vals, W_long)
    out["sequence_only_k4"] = st.moran_permutation(vals, st.sequence_weights(pos, 4), N_PERM, SEED)
    if with_block:
        out["long_range_block_permutation"] = st.moran_block_permutation(vals, W_long, 10, N_PERM, SEED)
    return out


def domain_analysis(res: pd.DataFrame, cfg: dict) -> dict:
    sel = res[(res.n_var >= cfg["nvar"]) & (res.plddt >= cfg["plddt"]) & res.x.notna()]
    counts = sel["domain"].value_counts()
    groups = [g for g, c in counts.items() if c >= 10]
    rng = np.random.default_rng(SEED)
    summary = []
    for g in counts.index:
        v = sel.loc[sel.domain == g, "D_res"].to_numpy()
        row = {"domain": g, "n_residues": int(len(v)), "median_D": float(np.median(v)),
               "mean_n_var": float(sel.loc[sel.domain == g, "n_var"].mean())}
        if len(v) >= 10:
            bs = [np.median(rng.choice(v, len(v))) for _ in range(N_BOOT)]
            row["ci_low"], row["ci_high"] = map(float, np.percentile(bs, [2.5, 97.5]))
        summary.append(row)
    out = {"groups": summary, "groups_tested": groups}
    if len(groups) >= 2:
        samples = [sel.loc[sel.domain == g, "D_res"].to_numpy() for g in groups]
        H, p = ss.kruskal(*samples)
        n = sum(len(s) for s in samples)
        out.update({"kruskal_H": float(H), "p": float(p), "epsilon_squared": float(H / (n - 1)), "n": int(n)})
    else:
        out["note"] = "fewer than two annotated groups with >=10 residues; no test performed"
    return out


def strip_null(d):
    if isinstance(d, dict):
        return {k: strip_null(v) for k, v in d.items() if k != "null_sample"}
    if isinstance(d, list):
        return [strip_null(x) for x in d]
    return d


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    ref_meta = pd.read_csv(RAW / "proteingym" / "DMS_substitutions.csv").set_index("DMS_id")
    manifest = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
    results = {"sap_version": "1.0", "seed": SEED, "n_perm": N_PERM, "n_boot": N_BOOT,
               "primary_config": PRIMARY_CFG, "assays": {}, "structures": {}}
    nulls = {}
    struct_cache = {}
    for assay, gene, role in ASSAYS:
        print(f"== {assay} ({role})", flush=True)
        m, excluded, rep, useq = load_assay(assay, gene, ref_meta)
        if gene not in struct_cache:
            s_tab, s_rep = structure_table(RAW / gene / "afdb_model.pdb", RAW / gene / "afdb_confidence.json", useq)
            pae = load_pae(RAW / gene / "afdb_pae.json")
            if pae.shape != (len(useq), len(useq)):
                raise RuntimeError(f"PAE shape {pae.shape} != sequence length {len(useq)}")
            api = json.loads((RAW / gene / f"afdb_api_{PROTEINS[gene]}.json").read_text(encoding="utf-8"))[0]
            s_rep.update({"model": api["modelEntityId"], "version": api["latestVersion"],
                          "created": api["modelCreatedDate"][:10], "mean_plddt": api["globalMetricValue"]})
            doms = uniprot_domains(RAW / gene / f"uniprot_{PROTEINS[gene]}.json")
            struct_cache[gene] = (s_tab, pae, doms)
            results["structures"][gene] = {**s_rep, "domains": doms.to_dict("records")}
            s_tab.assign(domain=s_tab.pos.map(lambda p: assign_domain(p, doms))).to_csv(
                PROC / f"{gene}_structure.csv", index=False)
        s_tab, pae, doms = struct_cache[gene]
        m = m.merge(s_tab[["pos", "plddt"]], on="pos", how="left")
        m["domain"] = m["pos"].map(lambda p: assign_domain(p, doms))
        res = residue_table(m.drop(columns=["plddt"]), s_tab, doms)
        cfg = PRIMARY_CFG
        res["included_primary"] = (res.n_var >= cfg["nvar"]) & (res.plddt >= cfg["plddt"]) & res.x.notna()
        m.to_csv(PROC / f"{assay}_variants.csv", index=False)
        res.to_csv(PROC / f"{assay}_residues.csv", index=False)
        excluded.to_csv(PROC / f"{assay}_excluded.csv", index=False)

        # A. global agreement
        rho = st.spearman(m.E, m.A)
        rho_manual = st.spearman_manual(m.E, m.A)
        ci = st.cluster_bootstrap_spearman(m, "E", "A", "pos", N_BOOT, SEED)
        p_asym = float(ss.spearmanr(m.E, m.A).pvalue)
        # flow counts
        rep.update({
            "n_residues_nvar_ge5": int((res.n_var >= 5).sum()),
            "n_residues_with_coords": int(res.x.notna().sum()),
            "n_residues_plddt_ge70": int((res.plddt >= 70).sum()),
            "n_residues_primary_set": int(res.included_primary.sum()),
            "n_variants_primary_set": int(res.loc[res.included_primary, "n_var"].sum()),
            "n_residues_plddt_ge90_nvar_ge5": int(((res.plddt >= 90) & (res.n_var >= 5)).sum()),
        })
        a = {"gene": gene, "role": role, "qc": rep,
             "global": {"spearman_rho": rho, "spearman_rho_manual": rho_manual, **ci,
                        "p_asymptotic_descriptive": p_asym, "n_variants": int(len(m)),
                        "n_residues": int(m.pos.nunique())},
             "disagreement": {
                 "mean_D": float(m.D.mean()), "median_D": float(m.D.median()),
                 "expected_mean_D_independence": 1 / 3,
                 "mean_S": float(m.S.mean()), "frac_D_gt_0.5": float((m.D > 0.5).mean()),
                 "residue_median_D_primary_set": float(res.loc[res.included_primary, "D_res"].median()),
             }}
        print(f"   rho={rho:.3f} [{ci['ci_low']:.3f},{ci['ci_high']:.3f}] n={len(m)} res={m.pos.nunique()}", flush=True)

        # E. spatial: primary + sensitivity
        prim = spatial_suite(res, pae, PRIMARY_CFG, "D_res", with_block=True)
        a["spatial_primary"] = prim
        for key in ("full_graph_exchangeability", "long_range_circular_shift", "long_range_block_permutation",
                    "sequence_only_k4"):
            if key in prim:
                nulls[f"{assay}|{key}"] = prim[key]["null_sample"]
        print("   primary:", {k: (round(v["I"], 4), round(v["p_one_sided"], 5)) for k, v in prim.items()
                               if isinstance(v, dict) and "I" in v}, flush=True)
        sens = []
        for label, ov in SENSITIVITY:
            cfg_s = {**PRIMARY_CFG, **ov}
            sens.append({"label": label, **spatial_suite(res, pae, cfg_s, "D_res")})
        sens.append({"label": "signed disagreement S_res", **spatial_suite(res, pae, PRIMARY_CFG, "S_res")})
        a["spatial_sensitivity"] = sens
        # F. domains
        a["domains"] = domain_analysis(res, PRIMARY_CFG)
        # other exploratory correlations
        rr = res[(res.n_var >= 5) & res.plddt.notna()]
        a["exploratory_correlations"] = {
            "D_res_vs_plddt": {"rho": float(ss.spearmanr(rr.D_res, rr.plddt).statistic),
                               "p": float(ss.spearmanr(rr.D_res, rr.plddt).pvalue), "n": int(len(rr))},
            "D_res_vs_n_var": {"rho": float(ss.spearmanr(rr.D_res, rr.n_var).statistic),
                               "p": float(ss.spearmanr(rr.D_res, rr.n_var).pvalue), "n": int(len(rr))},
        }
        results["assays"][assay] = a

    # G. multiple testing
    prim_ids = [a for a, _, r in ASSAYS if r == "primary"]
    p_h1 = [results["assays"][a]["spatial_primary"]["long_range_circular_shift"]["p_one_sided"] for a in prim_ids]
    p_h2 = [results["assays"][a]["spatial_primary"]["full_graph_exchangeability"]["p_one_sided"] for a in prim_ids]
    for a, h1, h2 in zip(prim_ids, st.holm(p_h1), st.holm(p_h2)):
        results["assays"][a]["spatial_primary"]["long_range_circular_shift"]["p_holm_H1"] = float(h1)
        results["assays"][a]["spatial_primary"]["full_graph_exchangeability"]["p_holm_H2"] = float(h2)
    # exploratory family: every other p-value
    expl = []
    for a, _, role in ASSAYS:
        A = results["assays"][a]
        for k in ("long_range_exchangeability", "long_range_block_permutation", "sequence_only_k4"):
            expl.append((a, "primary-config", k, A["spatial_primary"][k]))
        if role == "secondary":
            for k in ("full_graph_exchangeability", "long_range_circular_shift"):
                expl.append((a, "primary-config", k, A["spatial_primary"][k]))
        for s in A["spatial_sensitivity"]:
            for k in ("full_graph_exchangeability", "long_range_circular_shift"):
                if k in s:
                    expl.append((a, s["label"], k, s[k]))
        if "p" in A["domains"]:
            expl.append((a, "domains", "kruskal", A["domains"]))
        for k, v in A["exploratory_correlations"].items():
            expl.append((a, "correlation", k, v))
    raw_p = [x[3].get("p_one_sided", x[3].get("p")) for x in expl]
    bh = st.benjamini_hochberg(raw_p)
    for (a, lab, k, d), q in zip(expl, bh):
        d["q_bh_exploratory"] = float(q)
    results["exploratory_family_size"] = len(expl)
    results["environment"] = {"python": sys.version.split()[0], "platform": platform.platform(),
                              "numpy": np.__version__, "pandas": pd.__version__,
                              "scipy": __import__("scipy").__version__}
    results["data_manifest_generated_utc"] = manifest["generated_utc"]

    (RES / "results.json").write_text(json.dumps(strip_null(results), indent=2), encoding="utf-8")
    np.savez_compressed(RES / "null_distributions.npz", **{k: v for k, v in nulls.items()})
    print("written results/results.json")


if __name__ == "__main__":
    main()
