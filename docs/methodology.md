# Methodology

This document describes what the code in `analysis/mutationatlas/` does. The binding analysis plan is `statistical_analysis_plan.md` (v1.0, committed in git before any agreement or spatial statistic was computed). Deviations are listed in its §11.

## 1. Data acquisition (`scripts/download_data.py`)
- **ProteinGym v1.3** `DMS_ProteinGym_substitutions.zip` (only the four pre-specified assay CSVs are extracted). The reference metadata `DMS_substitutions.csv` is pinned to GitHub commit `144fe22b`.
- **AlphaFold DB** (API `/api/prediction/{acc}`): model v6 PDB, per-residue confidence JSON (pLDDT), PAE JSON, and the AlphaMissense per-protein substitution table (`AF-{acc}-F1-aa-substitutions.csv`).
- **UniProtKB REST**: canonical FASTA and JSON (features) for P38398, P60484, P43246.
- Retries with exponential back-off and atomic writes. The OS certificate store is used (`truststore`), so TLS verification stays on. Every file gets a SHA-256 in `data/raw/manifest.json`, and re-runs warn if an upstream file changed.

## 2. Assay selection (pre-specified)
Per protein: a functional (non-abundance) readout with the most single substitutions is primary; others are secondary and analysed separately, never pooled. Result: BRCA1 Findlay 2018 (SGE, HAP1 fitness), PTEN Mighell 2018 (yeast lipid-phosphatase activity), MSH2 Jia 2021 (6-TG resistance). PTEN Matreyek 2021 (VAMP-seq abundance) is secondary.

## 3. Variant processing (`variants.py`)
- Regex parsing of `^[20 aa]\d+[20 aa]$`. Exclusions are logged with a reason: multi-mutant, stop/ambiguous, indel, non-standard residue, synonymous, missing score, unmappable position, reference mismatch.
- Mapping: if the assay `target_seq` equals the UniProt sequence, identity mapping is used; otherwise Needleman–Wunsch/BLOSUM62 alignment with explicit position maps. No silent offsets. The pipeline stops if >1 % of variants mismatch the reference.
- In practice all three ProteinGym target sequences and all AlphaFold DB model sequences were identical to UniProt; 0 exclusions, 0 duplicates and 0 unmatched AlphaMissense variants.
- Duplicate aggregation rule: mean of `DMS_score` (none occurred).
- AlphaMissense reference residues are validated against UniProt.

## 4. Orientation and disagreement (`stats.py`)
- ProteinGym `DMS_score`: higher = fitter (ProteinGym applies `raw_DMS_directionality`). E = −DMS_score.
- A = AlphaMissense `am_pathogenicity`.
- Mid-rank percentile r = (average rank − 0.5)/n within each assay's matched set.
- D = |r_A − r_E| (absolute); S = r_A − r_E (signed; S > 0 means AM ranks the variant as more damaging than the assay does).
- Residue level: median D (and S) over measured substitutions; n_var recorded.

## 5. Global agreement
Spearman ρ(E, A). The 95 % CI comes from a residue-cluster bootstrap (positions resampled with all their variants; B = 2,000; seed 20261127), because variants at one residue are not independent.

## 6. Structure (`structure.py`)
- Cα coordinates from AlphaFold DB v6 models (predicted structures). pLDDT is taken from the confidence JSON and cross-checked against B-factors (max difference 0). Residue identity is checked against UniProt.
- Primary residue set: n_var ≥ 5 and pLDDT ≥ 70.
- PAE matrix used for an edge-filter sensitivity analysis ((PAE_ij + PAE_ji)/2 ≤ 10 Å).

## 7. Spatial statistics
- Binary contact weights: Cα–Cα ≤ d (d = 10 Å primary; 8, 12, 15 Å sensitivity).
- Moran's I = (n/S0) · zᵀWz / zᵀz.
- **H2:** full graph; 9,999 random permutations (exchangeability null).
- **H1:** long-range graph (|i − j| ≥ 5); null = all n − 1 circular shifts of the residue profile along sequence order (keeps sequence autocorrelation, breaks only the alignment with 3D contacts). Exhaustive, so p resolution is 1/n.
- Context and exploratory analyses: sequence-only graph (1 ≤ |i − j| ≤ 4); block permutation (10-residue blocks); sensitivity to d, pLDDT ≥ 90 or ≥ 50, n_var ≥ 3 or ≥ 10, k ∈ {2, 8, 12}, PAE filter, signed disagreement.
- Multiple testing: Holm within the H1 and H2 families (3 primary assays each); BH-FDR across the exploratory family (all other p-values).

## 8. Post-hoc analyses (`posthoc.py`, added after seeing primary results)
Residualisation of D_res on pLDDT and Cα contact number (burial proxy, 10 Å), plus domain-median centring for PTEN. These have their own BH family and are exploratory.

## 9. Domain analysis
UniProtKB Domain / Zinc finger / Repeat features (most specific feature wins), with Region as fallback ("Disordered" regions excluded). Kruskal–Wallis with ε² among groups of ≥ 10 residues; bootstrap CIs of group medians. Exploratory. MSH2 has no UniProt Domain features.

## 10. Verification (`verify.py`)
Moran's I is recomputed with `esda`/`libpysal`, and Spearman with pandas and a manual rank-Pearson. Rank disagreement and residue medians are recomputed from processed tables. All matched to within 1e-9 (`results/verification.json`).

## 11. Outputs
`data/processed/*.csv`, `results/results.json`, `results/posthoc.json`, `results/null_distributions.npz`, `results/verification.json`, `docs/results.md` (auto-generated), `figures/*` (PNG/SVG/PDF), `web/public/data/*` (app data).
