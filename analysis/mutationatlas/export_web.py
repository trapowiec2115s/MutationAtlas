"""Export compact static JSON for the web application (web/public/data/).
Every number shown in the app comes from these files, which are derived only from pipeline outputs."""
from __future__ import annotations

import json
import shutil

import numpy as np
import pandas as pd

from .pipeline import ASSAYS, PROC, RAW, RES, ROOT, PROTEINS

OUT = ROOT / "web" / "public" / "data"


def r4(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 4)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = json.loads((RES / "results.json").read_text(encoding="utf-8"))
    posthoc = json.loads((RES / "posthoc.json").read_text(encoding="utf-8"))
    verification = json.loads((RES / "verification.json").read_text(encoding="utf-8"))
    manifest = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
    nulls = dict(np.load(RES / "null_distributions.npz"))

    for gene, acc in PROTEINS.items():
        shutil.copyfile(RAW / gene / "afdb_model.pdb", OUT / f"{gene}_AF-{acc}-F1.pdb")
        s = pd.read_csv(PROC / f"{gene}_structure.csv")
        (OUT / f"{gene}_structure.json").write_text(json.dumps({
            "gene": gene, "uniprot": acc,
            "pos": s.pos.tolist(), "aa": "".join(s.aa), "plddt": [r4(x) for x in s.plddt],
            "domain": s.domain.tolist()}), encoding="utf-8")

    for assay, gene, role in ASSAYS:
        v = pd.read_csv(PROC / f"{assay}_variants.csv")
        res = pd.read_csv(PROC / f"{assay}_residues.csv")
        payload = {
            "assay": assay, "gene": gene, "role": role,
            "variants": {"ref": "".join(v.ref), "pos": v.pos.tolist(), "alt": "".join(v.alt),
                         "dms": [r4(x) for x in v.dms_score], "am": [r4(x) for x in v.A],
                         "amClass": v.am_class.tolist(), "rE": [r4(x) for x in v.r_E],
                         "rA": [r4(x) for x in v.r_A], "D": [r4(x) for x in v.D], "S": [r4(x) for x in v.S]},
            "residues": {"pos": res.pos.tolist(), "nVar": res.n_var.tolist(),
                         "D": [r4(x) for x in res.D_res], "S": [r4(x) for x in res.S_res],
                         "Emed": [r4(x) for x in res.E_med], "rEmed": [r4(x) for x in res.rE_med], "Amed": [r4(x) for x in res.A_med],
                         "plddt": [r4(x) for x in res.plddt], "domain": res.domain.tolist(),
                         "included": res.included_primary.astype(bool).tolist()},
            "nulls": {k.split("|")[1]: [r4(x) for x in arr] for k, arr in nulls.items() if k.startswith(assay + "|")},
        }
        (OUT / f"{assay}.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    summary = {"results": results, "posthoc": posthoc, "verification": verification,
               "manifest": manifest, "generated_from": "results/results.json, results/posthoc.json"}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("exported to", OUT)


if __name__ == "__main__":
    main()
