# Novelty assessment

**Date of search:** 2026-11-27
**Question:** Has anyone already analysed the **3D spatial autocorrelation** of the disagreement (residuals) between AlphaMissense and DMS/MAVE measurements, in particular for BRCA1, PTEN or MSH2?

## 1. Search protocol

Tools: a general web search engine (standard and "extended" modes), Crossref REST API bibliographic queries, Europe PMC REST API (abstracts and the full text of the closest paper), and the bioRxiv full text of the closest preprint.

Queries used (web search unless marked):
1. `AlphaMissense evaluation deep mutational scanning multiplexed assays of variant effect benchmark`
2. `spatial autocorrelation Moran's I variant effect predictor residuals protein structure deep mutational scanning`
3. `AlphaMissense discordance DMS structural context spatial clustering of prediction errors`
4. `AlphaMissense BRCA1 saturation genome editing comparison PTEN MSH2 functional assay concordance`
5. `"AlphaMissense" "deep mutational scanning" disagreement residues structure buried surface pLDDT accuracy study 2024 2025`
6. `"Moran's I" protein structure residues spatial autocorrelation conservation OR mutational OR "deep mutational"`
7. `variant effect prediction errors cluster in 3D protein structure neighbouring residues residual analysis DMS predictor`
8. `"spatial autocorrelation" "deep mutational scanning" protein structure`
9. `AlphaMissense Moran's I OR "spatial autocorrelation" OR "3D clustering" discrepancy experimental PTEN OR BRCA1 OR MSH2`
10. `AlphaMissense Lynch syndrome mismatch repair MSH2 MLH1 performance evaluation`
11. `AlphaMissense hereditary cancer genes BRCA1 BRCA2 PTEN performance calibration study`
12. `AlphaMissense CFTR false predictions no clustering structural areas AlphaFold structure`
13. `ClinGen AlphaMissense PP3 BP4 calibration thresholds 2024 2025`
14. `Livesey Marsh "Why variant effect predictors and multiplexed assays agree and disagree" published 2026`
15. Crossref `query.bibliographic`: "Why variant effect predictors and multiplexed assays agree and disagree", "spatial autocorrelation Moran protein structure residues", "Disagreement among variant effect predictors guides experimental prioritization", and others.
16. Full-text keyword search of `livesey2026agree` (PMC13620131) for *Moran, autocorrel, spatial, cluster, neighbo, contact, window, permutation, AlphaMissense, BRCA1, PTEN, MSH2*.

**Limitations.** This search is **not exhaustive or systematic**. I did not search Scopus, Web of Science or Google Scholar directly, did not check citation graphs, and did not read most supplementary materials. Some paywalled full texts were not accessible (e.g., nature.com redirected to a login). Preprints, theses, conference abstracts and non-English work may have been missed. Work published shortly before 2026-11-27 may not yet be indexed.

## 2. What was found

### Closest prior work
**Livesey & Marsh, "Why variant effect predictors and multiplexed assays agree and disagree"**: bioRxiv 2025 `livesey2025agree_preprint` and Nature Communications 17:10295 (2026) `livesey2026agree`.

| Aspect | Livesey & Marsh | This project | Overlap |
|---|---|---|---|
| Proteins | 37 (preprint) / 40 (published), **including BRCA1 (Findlay SGE), MSH2 (Jia), PTEN** | BRCA1, PTEN, MSH2 | **High** |
| Predictor | Preprint: AlphaMissense + 4 others. Published: 10 VEPs, **AlphaMissense not included** | AlphaMissense only | High for preprint, partial for published |
| Disagreement metric | Preprint: difference of per-protein normalised ranks. Published: z-score differences | Absolute percentile-rank difference, residue median | **High** (almost the same idea) |
| Structural correlates | Spearman with RSA, AIUPred disorder, conservation; surface/interior/interface classes | pLDDT filtering; (optionally) burial | Partial |
| Domain analysis | UniProt/InterPro regions, Wilcoxon signed-rank; e.g., MSH2 300–516, PTEN C2 domain | UniProt domain comparison | **High** |
| 3D mapping | Visual colouring of AlphaFold structures; sequence moving windows | Cα distance graph | Partial |
| **Formal 3D spatial autocorrelation** (Moran's I, permutation, sequence-separation control) | **Not found** in the full text (keyword search of the published version; preprint read via WebFetch summary) | Core of the project | **None found** |

### Other related work
- `ljungdahl2023alphamissense` (preprint): AlphaMissense vs functional assays for BRCA1, PTEN, MSH2 (plus DDX3X, KCNQ4). Gene-level correlation only, with no spatial analysis.
- `ramadane2025brca1`: AlphaMissense vs BRCA1 MAVE. Evidence strength depends on RSA. Stratification by domain "did not reveal major differences" (abstract). No spatial-autocorrelation analysis.
- `tordai2024alphamissense`, `luppino2025disorder`: performance by structural context and disorder (ClinVar-based).
- `mcdonald2024cftr`: AlphaMissense on CFTR with residue-averaged scores on structure (descriptive). Unverified secondary summary: one search summary said that a CFTR analysis found no clustering of false predictions in specific structural areas. I could not confirm this in the source, so it is **not cited as a finding**.
- `gerasimavicius2022lof`: non-LOF pathogenic mutations are underpredicted by VEPs and cluster in 3D. This is mechanistic support for the hypothesis.
- 3D clustering of mutation *counts*: `kamburov2015clumps`, `tokheim2016hotmaps`, `meyer2016mutation3d`. Moran's I on *conservation* in 3D: `nemoto2012lmic`.
- `jonsson2026disagreement` (preprint): disagreement *among* VEPs at protein level. A different question.

## 3. Assessment

- The **descriptive core** of the project has been done before for these exact genes and assays, including with AlphaMissense in the preprint. That core is: rank-based AlphaMissense–DMS disagreement, residue aggregation, mapping to AlphaFold structures, domain-level comparison with UniProt, and links to burial and disorder. The project must cite `livesey2026agree` / `livesey2025agree_preprint` and must **not** present these elements as new.
- In the sources searched, I did **not** find a formal test of whether AlphaMissense–DMS disagreement is **spatially autocorrelated in 3D beyond what sequence proximity explains**. Such a test would use global (and optionally local) Moran's I on Cα distance-threshold graphs, permutation inference, exclusion of |i−j| ≤ k neighbours, and a circular-shift/sequence-block null. This is the contribution the project can honestly claim, with the wording "to our knowledge" and an explicit note that the search was not exhaustive.
- Do **not** claim "first". Do not claim clinical implications beyond hypothesis generation.

## 4. Specific contribution that can honestly be claimed

> "Building on prior descriptive analyses of VEP–MAVE discordance (Livesey & Marsh 2025/2026), we quantify whether AlphaMissense–DMS rank disagreement in BRCA1, PTEN and MSH2 is spatially autocorrelated in AlphaFold 3D structures, using Moran's I with permutation tests and controls that remove sequence-local neighbours and preserve sequence autocorrelation (circular-shift null)."

Secondary contributions:
- Comparing two PTEN readouts (activity vs abundance) as references for the same predictor, which separates predictor-related from assay-related discordance.
- Sensitivity of the result to the pLDDT threshold (70 vs 90), the distance threshold, and k.

## 5. Recommended refinements to the research question

1. **Reframe** the question from "where does AlphaMissense disagree?" (already described) to: *"Is AlphaMissense–DMS disagreement spatially clustered in 3D beyond what is expected from sequence proximity, and is this robust to assay choice and model confidence?"*
2. **Make the sequence-aware null the primary test.** Report the k-excluded Moran's I with the circular-shift/block null as the main result. Report the naive permutation result only as secondary, because it is inflated by sequence autocorrelation.
3. **Separate the two directions of disagreement.** Use signed disagreement (AlphaMissense more damaging vs DMS more damaging) as well as absolute disagreement. Livesey & Marsh show that the two directions have different structural causes (buried/hydrophobic vs disordered/surface).
4. **Adjust for known covariates.** Test whether clustering persists after regressing out RSA/burial and pLDDT (or check whether residuals of that regression remain autocorrelated). Otherwise a positive Moran's I may only reflect the known burial effect.
5. **Account for assay artefacts.** For BRCA1 SGE, flag or exclude splice-affecting variants. Livesey & Marsh show that these drive BRCA1 discordance. For MSH2, note possible circularity (the MAVE is used as ClinVar evidence).
6. **Treat proteins separately.** Three proteins are too few for a pooled inference. Present results per protein, with multiple-testing correction across parameter settings.
7. **Wording for the poster:** "to our knowledge", "in the literature we searched (2026-11-27)", "complements Livesey & Marsh (2026)".
