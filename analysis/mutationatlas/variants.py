"""Variant parsing, reference validation and sequence mapping."""
from __future__ import annotations

import re
from dataclasses import dataclass

import pandas as pd

AA20 = "ACDEFGHIKLMNPQRSTVWY"
MISSENSE_RE = re.compile(rf"^([{AA20}])(\d+)([{AA20}])$")


@dataclass(frozen=True)
class Missense:
    ref: str
    pos: int
    alt: str

    @property
    def label(self) -> str:
        return f"{self.ref}{self.pos}{self.alt}"


def classify_mutant(s: str) -> tuple[Missense | None, str]:
    """Return (Missense, 'ok') or (None, exclusion_reason)."""
    if not isinstance(s, str) or not s.strip():
        return None, "missing_mutant_string"
    s = s.strip()
    if ":" in s:
        return None, "multiple_substitution"
    if "*" in s or s.endswith("X") and not MISSENSE_RE.match(s):
        return None, "stop_or_ambiguous"
    if re.search(r"(ins|del|dup|fs)", s, flags=re.I):
        return None, "indel_or_frameshift"
    m = MISSENSE_RE.match(s)
    if not m:
        return None, "unparseable_or_nonstandard_residue"
    ref, pos, alt = m.group(1), int(m.group(2)), m.group(3)
    if pos < 1:
        return None, "invalid_position"
    if ref == alt:
        return None, "synonymous"
    return Missense(ref, pos, alt), "ok"


def needleman_wunsch_map(query: str, target: str) -> dict[int, int]:
    """Global alignment (BLOSUM62, gap open -10, extend -0.5); returns 1-based query->target map
    for aligned (non-gap) positions.  Used only if sequences differ."""
    from Bio import Align
    from Bio.Align import substitution_matrices

    aligner = Align.PairwiseAligner()
    aligner.mode = "global"
    aligner.substitution_matrix = substitution_matrices.load("BLOSUM62")
    aligner.open_gap_score = -10
    aligner.extend_gap_score = -0.5
    aln = aligner.align(query, target)[0]
    mapping: dict[int, int] = {}
    for (qs, qe), (ts, te) in zip(*aln.aligned):
        for k in range(qe - qs):
            mapping[qs + k + 1] = ts + k + 1
    return mapping


def build_position_map(assay_seq: str, reference_seq: str) -> tuple[dict[int, int], str]:
    """Explicit mapping from assay numbering to reference (UniProt) numbering."""
    if assay_seq == reference_seq:
        return {i: i for i in range(1, len(reference_seq) + 1)}, "identical_sequences"
    return needleman_wunsch_map(assay_seq, reference_seq), "global_alignment_BLOSUM62"


def process_assay(df: pd.DataFrame, reference_seq: str, assay_seq: str,
                  mutant_col: str = "mutant", score_col: str = "DMS_score",
                  max_mismatch_frac: float = 0.01) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Parse, validate and deduplicate an assay table.

    Returns (clean, excluded, report).  `clean` has columns ref,pos,alt,variant,dms_score,n_dup.
    Raises RuntimeError if reference mismatches exceed max_mismatch_frac (analysis must stop).
    """
    pos_map, map_method = build_position_map(assay_seq, reference_seq)
    rows, excl = [], []
    for raw, score in zip(df[mutant_col], df[score_col]):
        mv, reason = classify_mutant(raw)
        if mv is None:
            excl.append({"mutant": raw, "reason": reason})
            continue
        if pd.isna(score):
            excl.append({"mutant": raw, "reason": "missing_score"})
            continue
        ref_pos = pos_map.get(mv.pos)
        if ref_pos is None or ref_pos > len(reference_seq):
            excl.append({"mutant": raw, "reason": "position_not_mappable"})
            continue
        if reference_seq[ref_pos - 1] != mv.ref:
            excl.append({"mutant": raw, "reason": "reference_mismatch"})
            continue
        rows.append({"ref": mv.ref, "pos": ref_pos, "alt": mv.alt, "dms_score": float(score)})
    clean = pd.DataFrame(rows, columns=["ref", "pos", "alt", "dms_score"])
    excluded = pd.DataFrame(excl, columns=["mutant", "reason"])
    n_mismatch = int((excluded["reason"] == "reference_mismatch").sum()) if len(excluded) else 0
    n_total = len(df)
    if n_total and n_mismatch / n_total > max_mismatch_frac:
        raise RuntimeError(f"{n_mismatch}/{n_total} reference mismatches exceed {max_mismatch_frac:.0%}; "
                           "stopping (sequence/numbering incompatibility).")
    n_before_dedup = len(clean)
    if len(clean):
        clean = (clean.groupby(["ref", "pos", "alt"], as_index=False)
                 .agg(dms_score=("dms_score", "mean"), n_dup=("dms_score", "size")))
    else:
        clean["n_dup"] = []
    clean["variant"] = clean["ref"] + clean["pos"].astype(str) + clean["alt"]
    report = {
        "n_input_rows": n_total,
        "position_mapping": map_method,
        "n_excluded": int(len(excluded)),
        "excluded_by_reason": excluded["reason"].value_counts().to_dict() if len(excluded) else {},
        "n_reference_mismatch": n_mismatch,
        "n_valid_before_dedup": n_before_dedup,
        "n_duplicate_rows_collapsed": int(n_before_dedup - len(clean)),
        "n_unique_missense": int(len(clean)),
    }
    return clean.sort_values(["pos", "alt"]).reset_index(drop=True), excluded, report
