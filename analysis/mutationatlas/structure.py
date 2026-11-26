"""AlphaFold DB model parsing: C-alpha coordinates, pLDDT, PAE, UniProt features."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

THREE_TO_ONE = {
    "ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G",
    "HIS": "H", "ILE": "I", "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S",
    "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V",
}


def parse_ca(pdb_path: Path, chain: str = "A") -> pd.DataFrame:
    rows = []
    with open(pdb_path, encoding="utf-8") as f:
        for line in f:
            if line.startswith("ATOM") and line[12:16].strip() == "CA" and line[21] == chain:
                if line[16] not in (" ", "A"):  # altloc
                    continue
                rows.append({
                    "pos": int(line[22:26]), "resname": line[17:20],
                    "aa": THREE_TO_ONE.get(line[17:20], "X"),
                    "x": float(line[30:38]), "y": float(line[38:46]), "z": float(line[46:54]),
                    "bfactor": float(line[60:66]),
                })
    return pd.DataFrame(rows)


def load_plddt(conf_path: Path) -> pd.DataFrame:
    c = json.loads(Path(conf_path).read_text(encoding="utf-8"))
    if isinstance(c, list):
        c = c[0]
    return pd.DataFrame({"pos": c["residueNumber"], "plddt": c["confidenceScore"],
                         "plddt_category": c["confidenceCategory"]})


def load_pae(pae_path: Path) -> np.ndarray:
    p = json.loads(Path(pae_path).read_text(encoding="utf-8"))
    if isinstance(p, list):
        p = p[0]
    return np.asarray(p["predicted_aligned_error"], dtype=np.float32)


def structure_table(pdb_path: Path, conf_path: Path, reference_seq: str) -> tuple[pd.DataFrame, dict]:
    """Merge CA coordinates with pLDDT; validate residue identity against the reference sequence."""
    ca = parse_ca(pdb_path)
    pl = load_plddt(conf_path)
    t = ca.merge(pl, on="pos", how="outer", validate="1:1")
    ref_aa = t["pos"].map(lambda p: reference_seq[p - 1] if 1 <= p <= len(reference_seq) else "?")
    mism = int((t["aa"] != ref_aa).sum())
    bf_diff = float(np.nanmax(np.abs(t["bfactor"] - t["plddt"])))
    report = {
        "n_residues_model": int(len(ca)), "reference_length": len(reference_seq),
        "n_residue_identity_mismatch": mism, "max_abs_bfactor_minus_plddt": bf_diff,
        "fraction_plddt_ge70": float((t["plddt"] >= 70).mean()),
        "fraction_plddt_ge90": float((t["plddt"] >= 90).mean()),
    }
    if mism:
        raise RuntimeError(f"{mism} structure residues do not match the reference sequence")
    return t.sort_values("pos").reset_index(drop=True), report


DOMAIN_TYPES = {"Domain", "Zinc finger", "Repeat", "Region", "Motif"}


def uniprot_domains(uniprot_json: Path) -> pd.DataFrame:
    u = json.loads(Path(uniprot_json).read_text(encoding="utf-8"))
    rows = []
    for ft in u.get("features", []):
        if ft["type"] not in DOMAIN_TYPES:
            continue
        desc = ft.get("description", "")
        if ft["type"] == "Region" and desc.lower().startswith("disordered"):
            continue
        try:
            s, e = int(ft["location"]["start"]["value"]), int(ft["location"]["end"]["value"])
        except (KeyError, TypeError):
            continue
        ev = ";".join(sorted({x.get("evidenceCode", "") for x in ft.get("evidences", [])}))
        rows.append({"type": ft["type"], "description": desc, "start": s, "end": e, "evidence": ev})
    return pd.DataFrame(rows, columns=["type", "description", "start", "end", "evidence"])


def assign_domain(pos: int, domains: pd.DataFrame) -> str:
    """Assign the most specific (shortest) Domain/Zinc finger/Repeat feature; else Region; else unannotated."""
    hits = domains[(domains.start <= pos) & (domains.end >= pos)]
    if hits.empty:
        return "unannotated"
    primary = hits[hits.type.isin(["Domain", "Zinc finger", "Repeat"])]
    pool = primary if not primary.empty else hits[hits.type == "Region"]
    if pool.empty:
        return "unannotated"
    best = pool.assign(L=pool.end - pool.start).sort_values("L").iloc[0]
    return f"{best.description} ({best.start}-{best.end})"
