# Statistical Analysis Plan (SAP)

**Project:** MutationAtlas — spatial analysis of discrepancies between AlphaMissense predictions and experimental variant-effect measurements in BRCA1, PTEN and MSH2.
**Version:** 1.0, fixed 2026-11-27 **before** any agreement, disagreement or spatial statistic was computed.
At the time of writing only raw-file integrity checks had been run (column names, score ranges, sequence identity, parse success). Any later change to this plan is listed in §11 with a reason and date.

---

## 1. Research question and hypotheses

**Question.** Do residue-level discrepancies between AlphaMissense (AM) scores and experimental functional measurements show non-random spatial organisation in the predicted 3D structure, and does it go beyond what linear sequence proximity alone explains?

The study is descriptive and hypothesis-testing for **three proteins only**. Results are not generalised beyond these proteins and assays.

| ID | Hypothesis (alternative) | Status |
|---|---|---|
| H1 (primary) | Residue-level disagreement is positively spatially autocorrelated on a *long-range* 3D contact graph (Cα–Cα ≤ 10 Å **and** sequence separation ≥ 5) **beyond** the autocorrelation expected from its sequence-order structure (circular-shift null, §7.3). | Confirmatory, one-sided, Holm across 3 primary assays |
| H2 (secondary) | Residue-level disagreement is positively spatially autocorrelated on the full 3D contact graph (Cα–Cα ≤ 10 Å), against complete exchangeability (§7.2). | Confirmatory-secondary, one-sided, Holm across 3 primary assays |
| — | Everything else in §8–§9 | Exploratory, BH-FDR within the exploratory family |

H2 alone **cannot** show a specifically three-dimensional effect, because residues next to each other in sequence are also next to each other in space. Only H1 addresses that.

## 2. Data and pre-specified assay selection

Data: ProteinGym v1.3 DMS substitution files (pinned reference-file commit `144fe22b`); AlphaMissense per-variant scores distributed by AlphaFold DB; AlphaFold DB v6 models (pLDDT, PAE) for UniProt P38398, P60484, P43246; UniProtKB feature annotations.

**Primary-assay selection rule (fixed in advance):** for each protein, among ProteinGym v1.3 assays, choose the assay that (a) reads out protein *function* (activity / cellular fitness) rather than abundance only, and (b) has the largest number of single amino-acid substitutions. Every other assay for the same protein is analysed separately as a secondary assay and is never pooled.

| Protein | Primary assay | Readout | Secondary |
|---|---|---|---|
| BRCA1 | BRCA1_HUMAN_Findlay_2018 | Saturation genome editing, HAP1 cell fitness | — |
| PTEN | PTEN_HUMAN_Mighell_2018 | Yeast-based lipid phosphatase activity | PTEN_HUMAN_Matreyek_2021 (VAMP-seq abundance) |
| MSH2 | MSH2_HUMAN_Jia_2020 | 6-thioguanine resistance (loss of MMR function) | — |

## 3. Variant processing

1. Parse `mutant` with `^([ACDEFGHIKLMNPQRSTVWY])(\d+)([ACDEFGHIKLMNPQRSTVWY])$`. Exclude (with a logged reason) unparseable strings, multi-mutants (`:`), stop (`*`), synonymous (ref = alt) and non-standard residues.
2. Validate that the reference residue equals the UniProt canonical residue at that 1-based position. If ProteinGym `target_seq` ≠ UniProt sequence, align globally (Needleman–Wunsch, BLOSUM62) and map positions explicitly. **No silent offsets.** If more than 1 % of variants mismatch after mapping, stop.
3. Duplicates (same ref/pos/alt): aggregate by the arithmetic mean of `DMS_score`, and report the count.
4. Match to AlphaMissense by exact `protein_variant` string after mapping. Unmatched variants are excluded and counted.
5. Start-codon (M1) substitutions are kept, because there is no pre-specified reason to drop them.

## 4. Score orientation

- ProteinGym convention: **higher `DMS_score` = higher fitness / function** (raw directionality already applied by ProteinGym; verified per assay from `raw_DMS_directionality`).
- Experimental damage score: **E = −DMS_score** (higher = more functionally damaging in this assay).
- AlphaMissense: **A = am_pathogenicity** (higher = more likely pathogenic as predicted).
- After alignment, agreement means a **positive** Spearman correlation.
- E describes an *experimental functional effect in a given assay*, not clinical pathogenicity.

## 5. Global agreement

- Spearman ρ(E, A) over matched variants for each assay.
- 95 % CI: **residue-cluster bootstrap**. Resample positions with replacement and keep all of a position's variants; B = 2,000; percentile interval; seed 20261127.
- Report n variants and n distinct residues. The asymptotic Spearman p-value is reported only as descriptive, because variants are not independent.

## 6. Variant- and residue-level disagreement

- Within each assay's matched set (n variants), compute mid-ranks with ties averaged: `r_X = (rank_avg(X) − 0.5) / n` ∈ (0, 1) for X ∈ {E, A}.
- **Absolute rank disagreement:** `D = |r_A − r_E|` ∈ [0, 1). Under independence its expectation is ≈ 1/3; under perfect agreement it is 0.
- **Signed disagreement:** `S = r_A − r_E`. S > 0 means AM ranks the variant as more damaging than the assay does; S < 0 means the assay ranks it as more damaging than AM.
- Ranks are computed over **all** matched variants of the assay before any structural filtering.
- Missing values: variants missing E or A are excluded before ranking. No imputation.
- Residue summary: `D_res = median(D)` over the variants at the position, with `n_var` recorded. Also `S_res = median(S)`.
- **Coverage criterion:** primary n_var ≥ 5; sensitivity n_var ≥ 3 and ≥ 10.
- Terminology: no "false positive / false negative". Neither score is treated as ground truth.

Limitations noted in advance: rank disagreement depends on the assay's dynamic range and noise. Ties at assay floors or ceilings compress ranks. D is bounded and has a non-uniform null distribution. Residue medians of few variants are noisy.

## 7. Structural mapping and spatial statistics

### 7.1 Structure and graph
- AlphaFold DB v6 model (predicted, **not** experimental). Cα coordinates. pLDDT from the confidence JSON, cross-checked against B-factors.
- Primary residue set: n_var ≥ 5 **and** pLDDT ≥ 70. Sensitivity: pLDDT ≥ 90; pLDDT ≥ 50.
- Binary weights: `w_ij = 1` if Cα–Cα distance ≤ d Å, i ≠ j. Primary d = 10 Å; sensitivity d ∈ {8, 12, 15} Å.
- Long-range graph: additionally require `|i − j| ≥ 5`, i.e. exclude sequence neighbours within k = 4. Sensitivity k ∈ {2, 8, 12}.
- PAE sensitivity: keep an edge only if `(PAE_ij + PAE_ji)/2 ≤ 10 Å`.

### 7.2 Moran's I and the exchangeability null (H2)
`I = (n / S0) · Σ_ij w_ij z_i z_j / Σ_i z_i²`, where z = D_res − mean(D_res) and S0 = Σ w_ij.
Null: D_res values are exchangeable across the included residues, so position carries no information at all. Monte-Carlo permutation with **9,999** permutations, seed 20261127. One-sided p = (1 + #{I_perm ≥ I_obs}) / (1 + 9,999). Effect size: I and z = (I − mean_null)/sd_null.

### 7.3 Sequence-preserving null (H1)
Order the included residues by sequence position. Apply every non-zero **circular shift** s = 1 … n−1 of D_res along that order (exhaustive), and recompute I on the long-range graph each time.
Null: the alignment between the disagreement profile and the 3D contact map is arbitrary *given the profile's own sequence-order autocorrelation*. Because the shift preserves sequence-local similarity, any excess observed I is attributable to 3D proximity beyond sequence order.
p = (1 + #{I_shift ≥ I_obs}) / n. Resolution is 1/n. The wrap-around junction and gaps between non-contiguous segments are acknowledged limitations.
A **block-permutation** null (contiguous blocks of 10 residues shuffled; 9,999 permutations) is a pre-specified exploratory check.

### 7.4 Sequence-only comparison
Moran's I on a pure sequence graph (`w_ij = 1` if 1 ≤ |i − j| ≤ 4) quantifies sequence autocorrelation and is reported for context.

## 8. Domain-level analysis (exploratory)
UniProtKB features of type Domain / Zinc finger / Repeat / Region (excluding "Disordered") define domains. Residues outside every feature are labelled "unannotated". Among groups with ≥ 10 included residues: Kruskal–Wallis test, effect size ε² = H/(n−1), per-group median D_res with residue-bootstrap 95 % CI (B = 2,000). Exploratory only.

## 9. Other exploratory analyses
Secondary assay (PTEN Matreyek 2021); all §7 sensitivities; signed disagreement S_res; Spearman between D_res and pLDDT and between D_res and n_var; block-permutation null.

## 10. Multiple testing and reporting
- H1: Holm over the 3 primary assays. H2: Holm over the 3 primary assays (separate family).
- Exploratory p-values: Benjamini–Hochberg FDR within the exploratory family, labelled *exploratory*.
- Report exact p-values (not just thresholds), effect sizes, n and all non-significant results.
- α = 0.05 (one-sided for H1/H2 as stated).
- No cross-protein generalisation. No clinical interpretation.
- Independent re-implementation: Moran's I is recomputed with `esda`/`libpysal` and Spearman with a manual rank-Pearson implementation. Results must agree to numerical precision.

## 11. Deviations log

1. **2026-11-27 — post-hoc additions after seeing the primary results.** No pre-registered method was changed, and the H1/H2 tests and their outcomes are reported exactly as planned. Two analyses were *added* after the primary results and the literature review were available (`analysis/mutationatlas/posthoc.py`, `results/posthoc.json`):
   (a) Moran's I on residuals of D_res after OLS on pLDDT and Cα contact number (a burial proxy).
   (b) For PTEN, D_res centred on its UniProt-domain median.
   Reason: D_res correlates with pLDDT, both pLDDT and burial are spatially autocorrelated, and PTEN domains differ, so the primary result could partly reflect these covariates. These analyses are **post hoc and exploratory**, have their own BH-FDR family, and must not be presented as confirmatory.
2. **Not tested as planned:** BRCA1 sensitivity n_var ≥ 10 left fewer than 10 residues. Saturation genome editing reaches only SNV-accessible substitutions, so a residue has at most ~6–7 variants. This is reported as "not testable", not as a result.
3. **Domain analysis for MSH2:** UniProtKB lists no Domain features for MSH2, only the region "Interaction with EXO1". The domain comparison therefore contrasts only that region with the unannotated remainder and is not a real domain analysis. Other domain sources (InterPro/Pfam) were not substituted, because the SAP specified UniProt.

