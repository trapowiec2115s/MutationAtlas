"""Software tests.  ALL DATA IN THIS FILE ARE SYNTHETIC FIXTURES for testing code behaviour only;
they are not research data and no scientific conclusion is drawn from them."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from mutationatlas import stats as st
from mutationatlas.structure import assign_domain, parse_ca, structure_table
from mutationatlas.variants import build_position_map, classify_mutant, process_assay

ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------- variant parsing
@pytest.mark.parametrize("s,reason", [
    ("A12G", "ok"), ("M1V", "ok"), ("A12A", "synonymous"), ("A12*", "stop_or_ambiguous"),
    ("A12G:C13D", "multiple_substitution"), ("A12X", "stop_or_ambiguous"), ("B12G", "unparseable_or_nonstandard_residue"),
    ("A0G", "invalid_position"), ("", "missing_mutant_string"), ("p.A12G", "unparseable_or_nonstandard_residue"),
    ("A12_C13del", "indel_or_frameshift"),
])
def test_classify_mutant(s, reason):
    mv, r = classify_mutant(s)
    assert r == reason
    assert (mv is not None) == (reason == "ok")


def test_reference_validation_and_duplicates():
    seq = "MKTAYIAKQR"  # synthetic
    df = pd.DataFrame({"mutant": ["M1A", "K2E", "K2E", "T3A", "A4G", "Q9R", "R10*"],
                       "DMS_score": [1.0, 2.0, 4.0, np.nan, 0.5, 0.1, 0.0]})
    with pytest.raises(RuntimeError):  # T3A ok, A4G: seq[3]=A ok... make a mismatch heavy table
        process_assay(pd.DataFrame({"mutant": ["K1A", "M2A"], "DMS_score": [1, 2]}), seq, seq)
    clean, excl, rep = process_assay(df, seq, seq)
    assert rep["n_duplicate_rows_collapsed"] == 1
    assert clean.loc[clean.variant == "K2E", "dms_score"].item() == pytest.approx(3.0)  # mean aggregation
    assert set(excl.reason) == {"missing_score", "stop_or_ambiguous"}
    assert rep["n_reference_mismatch"] == 0


def test_mismatch_is_logged_not_shifted():
    seq = "MKTAYIAKQR" * 20
    muts = ["K2A"] * 1 + [f"{seq[i-1]}{i}A" if seq[i-1] != "A" else f"{seq[i-1]}{i}G" for i in range(3, 200)]
    muts.append("W5A")  # wrong ref -> mismatch (1 of 199 < 1 %)
    clean, excl, rep = process_assay(pd.DataFrame({"mutant": muts, "DMS_score": range(len(muts))}), seq, seq)
    assert rep["n_reference_mismatch"] == 1
    assert "W5A" not in set(clean.variant)


def test_sequence_mapping_alignment():
    target = "MKTAYIAKQRQISFVKSHFSRQ"
    query = target[3:]  # assay numbering offset by 3
    mp, method = build_position_map(query, target)
    assert method == "global_alignment_BLOSUM62"
    assert mp[1] == 4 and mp[len(query)] == len(target)
    mp2, m2 = build_position_map(target, target)
    assert m2 == "identical_sequences" and mp2[5] == 5


# ---------------------------------------------------------------- ranks & disagreement
def test_midrank_ties_and_range():
    r = st.midrank_percentile(np.array([1.0, 2.0, 2.0, 3.0]))
    assert np.allclose(r, [0.125, 0.5, 0.5, 0.875])
    with pytest.raises(ValueError):
        st.midrank_percentile(np.array([1.0, np.nan]))


def test_disagreement_orientation():
    e = np.array([0.1, 0.5, 0.9, 1.5])
    rE, rA, D, S = st.disagreement(e, e * 10)  # perfectly concordant
    assert np.allclose(D, 0)
    rE, rA, D, S = st.disagreement(e, -e)  # perfectly discordant
    assert D.max() == pytest.approx(0.75) and S[0] > 0  # (n-1)/n for n=4; least damaging exp ranked most damaging by AM
    assert st.spearman(e, -e) == pytest.approx(-1)


def test_spearman_implementations_agree():
    rng = np.random.default_rng(0)
    x = rng.normal(size=200); y = x + rng.normal(size=200)
    x[:10] = 0  # ties
    assert st.spearman(x, y) == pytest.approx(st.spearman_manual(x, y), abs=1e-12)


def test_cluster_bootstrap_reproducible():
    rng = np.random.default_rng(1)
    df = pd.DataFrame({"pos": np.repeat(np.arange(40), 5), "x": rng.normal(size=200)})
    df["y"] = df.x + rng.normal(size=200)
    a = st.cluster_bootstrap_spearman(df, "x", "y", B=200, seed=7)
    b = st.cluster_bootstrap_spearman(df, "x", "y", B=200, seed=7)
    assert a == b and a["ci_low"] < st.spearman(df.x, df.y) < a["ci_high"] and a["n_clusters"] == 40


# ---------------------------------------------------------------- spatial
def line_coords(n, spacing=3.8):
    return np.column_stack([np.arange(n) * spacing, np.zeros(n), np.zeros(n)])


def test_contact_weights_threshold_and_sequence_exclusion():
    pos = np.arange(1, 11)
    W = st.contact_weights(line_coords(10), pos, d_max=8.0)  # neighbours at 3.8 and 7.6 A
    assert W[0, 1] == 1 and W[0, 2] == 1 and W[0, 3] == 0 and np.allclose(W, W.T) and W.trace() == 0
    W2 = st.contact_weights(line_coords(10), pos, d_max=8.0, min_seq_sep=2)
    assert W2[0, 1] == 0 and W2[0, 2] == 1
    pae = np.full((10, 10), 5.0); pae[0, 2] = 30.0
    W3 = st.contact_weights(line_coords(10), pos, 8.0, 1, pae, 10.0)
    assert W3[0, 2] == 0 and W3[2, 0] == 0 and W3[0, 1] == 1


def test_morans_i_known_values():
    W = st.sequence_weights(np.arange(1, 7), 1)  # path graph
    assert st.morans_i(np.array([1, 1, 1, 0, 0, 0.]), W) > 0.5
    assert st.morans_i(np.array([1, 0, 1, 0, 1, 0.]), W) == pytest.approx(-1.0)


def test_permutation_null_calibrated_and_reproducible():
    rng = np.random.default_rng(3)
    pos = np.arange(1, 121)
    xyz = rng.normal(scale=10, size=(120, 3))
    W = st.contact_weights(xyz, pos, 8.0)
    ps = [st.moran_permutation(rng.normal(size=120), W, 199, seed=s)["p_one_sided"] for s in range(60)]
    assert 0.25 < np.mean(ps) < 0.75  # roughly uniform under H0
    v = rng.normal(size=120)
    a, b = st.moran_permutation(v, W, 499, seed=11), st.moran_permutation(v, W, 499, seed=11)
    assert a["p_one_sided"] == b["p_one_sided"] and np.array_equal(a["null_sample"], b["null_sample"])


def test_permutation_detects_clustered_signal():
    pos = np.arange(1, 101)
    vals = np.sin(np.arange(100) / 8.0)  # smooth along a line
    W = st.contact_weights(line_coords(100), pos, 8.0)
    assert st.moran_permutation(vals, W, 999, seed=1)["p_one_sided"] < 0.01


def test_circular_shift_controls_pure_sequence_smoothness():
    """On a straight line, 3D contacts == sequence neighbours, so a smooth profile has no excess
    3D clustering beyond sequence order: the shift null must NOT reject (unlike exchangeability)."""
    pos = np.arange(1, 201)
    vals = np.sin(np.arange(200) / 6.0)
    W = st.contact_weights(line_coords(200), pos, 8.0)
    assert st.moran_permutation(vals, W, 999, seed=1)["p_one_sided"] < 0.01
    cs = st.moran_circular_shift(vals, W)
    assert cs["p_one_sided"] > 0.05 and cs["n_null"] == 199


def test_circular_shift_detects_true_3d_signal():
    """Synthetic 'hairpin': two antiparallel strands in contact; values shared across strands."""
    n = 60
    a = line_coords(n // 2)
    b = a[::-1] + np.array([0, 5.0, 0])
    xyz = np.vstack([a, b])
    pos = np.arange(1, n + 1)
    rng = np.random.default_rng(5)
    half = rng.normal(size=n // 2)
    vals = np.concatenate([half, half[::-1]]) + rng.normal(scale=0.1, size=n)
    W = st.contact_weights(xyz, pos, 6.0, min_seq_sep=5)
    assert st.moran_circular_shift(vals, W)["p_one_sided"] < 0.05


def test_multiple_testing():
    p = [0.01, 0.04, 0.03, 0.2]
    assert np.allclose(st.holm(p), [0.04, 0.09, 0.09, 0.2])
    assert np.allclose(st.benjamini_hochberg(p), [0.04, 0.0533333, 0.0533333, 0.2], atol=1e-6)
    assert all(st.holm(p) >= st.benjamini_hochberg(p) - 1e-12)


# ---------------------------------------------------------------- structure
def test_structure_parsing(tmp_path):
    pdb = tmp_path / "x.pdb"
    pdb.write_text(
        "ATOM      1  N   MET A   1      11.104   6.134  -6.504  1.00 55.00           N\n"
        "ATOM      2  CA  MET A   1      11.639   6.071  -5.147  1.00 55.00           C\n"
        "ATOM      3  CA  LYS A   2      13.000   7.000  -4.000  1.00 91.00           C\n")
    conf = tmp_path / "c.json"
    conf.write_text(json.dumps({"residueNumber": [1, 2], "confidenceScore": [55.0, 91.0],
                                "confidenceCategory": ["L", "H"]}))
    ca = parse_ca(pdb)
    assert list(ca.pos) == [1, 2] and ca.x.iloc[0] == pytest.approx(11.639)
    t, rep = structure_table(pdb, conf, "MK")
    assert rep["max_abs_bfactor_minus_plddt"] == 0
    with pytest.raises(RuntimeError):
        structure_table(pdb, conf, "MA")


def test_assign_domain_prefers_specific():
    doms = pd.DataFrame([{"type": "Region", "description": "R", "start": 1, "end": 100, "evidence": ""},
                         {"type": "Domain", "description": "D", "start": 10, "end": 50, "evidence": ""}])
    assert assign_domain(20, doms) == "D (10-50)"
    assert assign_domain(70, doms) == "R (1-100)"
    assert assign_domain(200, doms) == "unannotated"


# ---------------------------------------------------------------- real-output consistency (skipped if not run)
RESULTS = ROOT / "results" / "results.json"


@pytest.mark.skipif(not RESULTS.exists(), reason="pipeline not run yet")
def test_results_consistency_with_processed_tables():
    r = json.loads(RESULTS.read_text(encoding="utf-8"))
    for assay, A in r["assays"].items():
        v = pd.read_csv(ROOT / "data" / "processed" / f"{assay}_variants.csv")
        assert A["global"]["n_variants"] == len(v)
        assert A["global"]["n_residues"] == v.pos.nunique()
        assert A["global"]["spearman_rho"] > 0  # orientation: both scores 'higher = more damaging'
        assert v.D.between(0, 1).all() and v.r_E.between(0, 1).all()
        assert A["qc"]["n_reference_mismatch"] == 0
