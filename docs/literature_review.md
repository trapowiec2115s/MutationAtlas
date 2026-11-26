# Literature review

**Project:** Spatial Analysis of Discrepancies Between AlphaMissense Predictions and Experimental Variant Effect Measurements in BRCA1, PTEN, and MSH2
**Author:** Tomasz Żurawski (Silesian University of Technology)
**Compiled:** 2026-11-27. Citations use BibTeX keys from `docs/references.bib`.

**How the sources were checked.** Every key below has a DOI that was looked up in the Crossref REST API on 2026-11-27. The one exception is the AlphaMissense Zenodo dataset, which has a DataCite DOI and was checked through the DataCite API. Abstracts were read through Europe PMC. The full texts of `livesey2026agree` (PMC13620131 and its bioRxiv preprint) and of the conference regulations were also read. Claims about other papers are kept to what their abstracts state. Preprints are labelled as preprints. Wherever a number is quoted, it comes from the abstract of the cited paper.

---

## 1. Predictors and structural resources

### 1.1 AlphaMissense
AlphaMissense `cheng2023alphamissense` gives pathogenicity scores for every possible single-amino-acid substitution in the human proteome. It is built on AlphaFold-derived structure context and on evolutionary/population signals. The predictions are released as a dataset `cheng2023alphamissense_data`. It was trained partly on population-frequency labels and was benchmarked by its authors against MAVE/DMS data. Because of this, independent evaluations stress that results depend on which benchmark is used (see §3).

### 1.2 AlphaFold and AlphaFold DB
AlphaFold2 `jumper2021alphafold` and its application to the whole human proteome `tunyasuvunakool2021human` provide per-residue confidence (pLDDT). The structures are distributed through AlphaFold DB `varadi2022afdb`, `varadi2024afdb`, `afdb_web`. Low pLDDT is a well-known marker of intrinsic disorder `ruff2021alphafold`. This supports the project's choice to restrict the spatial analysis to residues with pLDDT ≥ 70 / ≥ 90, because Cα coordinates in low-confidence regions do not represent real 3D proximity.

### 1.3 UniProt
Domain and region annotations come from UniProtKB `uniprot2025`, `uniprot_web`. The UniProt release used should be recorded in the Methods.

## 2. Experimental variant-effect data (DMS / MAVE)

### 2.1 Background
Deep mutational scanning was introduced as a general strategy by `fowler2014dms`. MAVEs as a growing genotype–phenotype atlas are reviewed in `weile2018mave`. Data are shared through MaveDB `esposito2019mavedb`, `rubin2025mavedb`. The Atlas of Variant Effects Alliance `fowler2023ave` sets out the goal of nucleotide-resolution effect maps. ProteinGym `notin2023proteingym`, `proteingym_data` puts DMS assays into a standard format and benchmarks fitness predictors. The project uses its v1.3 substitution assays.

### 2.2 The four assays used
| Assay (ProteinGym ID) | Reference | Readout (from the paper's abstract) |
|---|---|---|
| BRCA1_HUMAN_Findlay_2018 | `findlay2018brca1` | Saturation genome editing (SGE) of BRCA1 in HAP1 cells. Cell fitness, because BRCA1 is essential in HAP1. Exons encoding the RING and BRCT domains. Includes splice effects because the variants are made in the endogenous locus. |
| PTEN_HUMAN_Mighell_2018 (primary) | `mighell2018pten` | Lipid phosphatase activity in a humanized yeast model. 7,244 single-amino-acid variants (86% of possible). The authors report solvent exposure as a key determinant of tolerance. |
| PTEN_HUMAN_Matreyek_2021 (secondary) | `matreyek2021pten` | VAMP-seq intracellular abundance (expanded and refined dataset). Combined with activity data, it identifies abundant but phosphatase-dead, possibly dominant-negative, variants. |
| MSH2_HUMAN_Jia_2020 | `jia2021msh2` | Loss-of-function screen in human cells (6-thioguanine resistance). Covers 94% of 17,746 possible variants. 89% of missense variants were functionally neutral. |

Implication for this project: the readouts differ (fitness after SGE, yeast lipid phosphatase activity, protein abundance, MMR-dependent drug sensitivity). Disagreement with AlphaMissense therefore mixes predictor error with assay-specific biology. Examples are splice effects in SGE `findlay2018brca1` and abundance assays that miss catalytic defects `matreyek2021pten`, `livesey2026agree`. The PTEN activity-versus-abundance comparison is a built-in control for this.

## 3. Benchmarking variant effect predictors (VEPs) against DMS

- `gray2018quantitative` showed early that large-scale mutagenesis data can be used to build and evaluate quantitative missense effect predictors.
- `livesey2020dms` and `livesey2023dms` benchmarked VEPs using DMS data to reduce data circularity. The 2023 update covered 55 VEPs and 26 human proteins and found that unsupervised methods (EVE `frazer2021eve`, DeepSequence, ESM-1v) were among the top performers. `livesey2025genomebiol` extended this to 97 VEPs and 36 proteins and reported a strong correspondence between DMS-based performance and clinical classification performance.
- ProteinGym `notin2023proteingym` is the standard large benchmark. The project's percentile-rank approach (Spearman-type, within-assay) follows its rank-based evaluation.
- `ljungdahl2023alphamissense` (**preprint**) compared AlphaMissense and 38 other predictors with multiplexed functional data for DDX3X, MSH2, PTEN, KCNQ4 and BRCA1. In its abstract and summaries, AlphaMissense had the highest correlation for PTEN and BRCA1 and the second highest for MSH2. These are the same genes this project studies, which makes this the most direct prior gene-level baseline.

## 4. Independent evaluations of AlphaMissense and structural determinants of accuracy

- `tordai2024alphamissense` evaluated AlphaMissense on ClinVar across protein groups and structural contexts (transmembrane, mitochondrial, high-confidence AlphaFold segments). MCC was mostly 0.6–0.74, and performance was lower for disordered datasets.
- `luppino2025disorder` found that VEPs, especially AlphaMissense and VARITY, have lower sensitivity in intrinsically disordered regions. `fawzy2025idp` (**preprint**, not read in full) addresses the same topic.
- `mcdonald2024cftr` benchmarked AlphaMissense on CFTR and found a high false-positive rate on CFTR2 variants. It also mapped residue-averaged scores onto structure.
- `ramadane2025brca1` studied BRCA1 missense variants using MAVE scores as proxies for pathogenicity. AlphaMissense outperformed BayesDel and FoldX ΔΔG, and BP4 evidence depended strongly on relative solvent accessibility (RSA ≤ 60%). This is direct evidence that structural context changes how AlphaMissense agrees with BRCA1 functional data.
- `yazaki2025ddr` evaluated AlphaMissense in DNA damage repair genes using a large clinical cancer cohort (abstract only: about 57,000 patients, six DDR genes).
- `vanderflier2024enzyme` showed, for enzymes, that how predictable variant effects are depends on burial, number of contacts, distance to the active site and secondary structure.
- `molotkov2024missense` is a recent review of the challenges in pathogenicity prediction.
- **Closest prior work:** `livesey2026agree` (Nature Communications 2026) and its preprint `livesey2025agree_preprint` (2025, which included AlphaMissense). See §7 and `docs/novelty_assessment.md`.

## 5. Clinical interpretation frameworks

- ACMG/AMP guidelines `richards2015acmg` define computational evidence (PP3/BP4) and functional evidence (PS3/BS3).
- ClinGen calibrated VEP score thresholds for PP3/BP4 up to Strong evidence `pejaver2022calibration`. Evidence yield in practice was assessed in `stenton2024evidence`. `bergquist2025calibration` calibrated **AlphaMissense**, ESM1b and VARITY. All three reached Strong for pathogenicity and Moderate for benignity, but with "at best only modest improvements" over previously recommended tools.
- `brnich2020ps3` gives ClinGen SVI recommendations for using functional assay evidence (PS3/BS3). This is relevant because the DMS assays used here (e.g., `jia2021msh2`) are themselves used as functional evidence in ClinVar, which creates possible circularity. `livesey2026agree` notes exactly this for MSH2.
- I found no separate 2024–2026 ClinGen SVI "statement" specific to AlphaMissense beyond `bergquist2025calibration` (searched 2026-11-27, not exhaustive).

Relevance: if disagreement clusters in particular 3D regions, then a single genome-wide PP3/BP4 threshold may be less reliable in those regions. This is a hypothesis-generating point and should not be stated as a clinical recommendation.

## 6. Spatial clustering of variants in 3D structure

- CLUMPS `kamburov2015clumps` measures whether cancer missense mutations cluster in protein structures. HotMAPS `tokheim2016hotmaps` finds 3D hotspot regions. mutation3D `meyer2016mutation3d` clusters coding variants at the atomic level. All three test clustering of **mutation occurrence (counts)**, not of continuous residuals.
- `gerasimavicius2022lof` showed that non-LOF (GOF/DN) pathogenic mutations have milder structural effects, are enriched at interfaces (DN), are underpredicted by nearly all VEPs, and tend to cluster in 3D. This gives a mechanistic reason to expect spatially coherent predictor failure.
- `iqbal2020positions` characterised structural features of positions carrying pathogenic versus population variants.
- `cagiada2023functional` combined sequence-based models with stability models, trained on MAVE data, to find functional sites. Conceptually this is "the part of the variant effect not explained by stability", which is close to treating discordance as a signal.

## 7. Analyses of VEP–MAVE discordance (closest prior work)

`livesey2026agree` (full text read via PMC13620131) compared MAVE data from 40 human proteins with 10 VEPs: five "clinical-trained" (VARITY_R, mvPPT, SNPred, MetaRNN, MutFormer) and five "population-free" (CPT-1, GEMME, ESCOTT, ESM-1v, SaProt). **The published version does not include AlphaMissense.** The bioRxiv v1 `livesey2025agree_preprint` (37 proteins; AlphaMissense, ESCOTT, ESM-1v, SaProt, VARITY_R) did include AlphaMissense, used normalised-rank differences (very close to this project's percentile-rank disagreement), and coloured AlphaFold structures by mean difference. The datasets include BRCA1 (Findlay SGE), MSH2 (the HAP1 6-TG screen of Jia et al.) and PTEN (the preprint cites Mighell et al.; I did not confirm which PTEN score set the published version uses). The method:
- normalises scores (z-scores in the published version; normalised ranks in the preprint) and computes per-variant MAVE−VEP differences;
- smooths along the sequence with moving windows and **maps residue-level differences onto AlphaFold structures (visually)**;
- correlates per-position differences with RSA, AIUPred disorder and conservation (Spearman);
- tests UniProt/InterPro annotated regions with Wilcoxon signed-rank tests. They report significant MAVE-leaning discordance, for example in the MSH2 region 300–516 and the PTEN C2 domain (Supplementary Fig. 6);
- case studies of BRCA1 splice-affecting variants and MSH2.

What I could not find in that paper is a formal **3D spatial autocorrelation statistic** of the discordance field (e.g., Moran's I on a distance-threshold graph with permutation inference), or a test of whether clustering exceeds what sequence proximity alone predicts. `jonsson2026disagreement` (**preprint**) studies disagreement *between VEPs* at the protein level, which is a different question.

## 8. Spatial autocorrelation methods

- Global Moran's I `moran1950notes` and local indicators (LISA) `anselin1995lisa` are the standard statistics. Permutation inference for Moran's I is standard practice in spatial statistics.
- In protein science, `nemoto2012lmic` adapted local Moran's I to measure 3D clustering of **sequence conservation** for functional-site prediction. This shows the statistic has been used on protein structures before, but not, as far as I found, on VEP–experiment residuals.
- Methodological caution for this project: residues close in sequence are also close in space (i→i+1 Cα distance is about 3.8 Å), and DMS/VEP scores are smooth along the sequence (window effects in `livesey2026agree`). A raw Moran's I on a distance graph is therefore inflated by sequence adjacency. The planned |i−j| ≤ k exclusion and the circular-shift/sequence-block null are the essential controls. A naive residue-label permutation null is too permissive.

## 9. Comparison table

| Study | Data | Method | Relation to this project |
|---|---|---|---|
| `cheng2023alphamissense` | Proteome-wide predictions; validated on ClinVar and MAVE | Deep model using AlphaFold-derived context and evolution | Source of predictor scores |
| `findlay2018brca1` | BRCA1 SGE, HAP1 | Saturation genome editing, fitness | Experimental reference (BRCA1) |
| `mighell2018pten` | PTEN, 7,244 variants | Humanized-yeast lipid phosphatase assay | Primary PTEN reference |
| `matreyek2021pten` | PTEN abundance (VAMP-seq) + activity | Integration of abundance/activity | Secondary PTEN reference; assay-readout control |
| `jia2021msh2` | MSH2, 94% of 17,746 variants | HAP1 LOF screen (6-TG) | Experimental reference (MSH2) |
| `notin2023proteingym` | >200 DMS assays | Standardised benchmark, rank metrics | Data source and rank-based framing |
| `livesey2023dms`, `livesey2025genomebiol` | 26 / 36 proteins, 55 / 97 VEPs | DMS-based VEP benchmarking | Justifies DMS as a reference; global, not spatial |
| `ljungdahl2023alphamissense` (preprint) | DDX3X, MSH2, PTEN, KCNQ4, BRCA1 | Correlation of 39 predictors with MAVEs | Same genes; gene-level baseline |
| `livesey2026agree` / `livesey2025agree_preprint` | 40 (37 in preprint) proteins incl. BRCA1, PTEN, MSH2; AlphaMissense only in preprint | MAVE−VEP z-score (preprint: normalised-rank) differences; RSA/disorder/conservation correlations; domain Wilcoxon tests; visual 3D mapping | **Closest prior work.** Overlaps with the rank-disagreement metric, the domain-level part and the structural correlates; no formal 3D autocorrelation test found |
| `tordai2024alphamissense` | ClinVar, protein groups | Stratified performance (MCC) by structural context | Structural determinants (ClinVar-based) |
| `luppino2025disorder` | ClinVar, IDRs | Sensitivity/specificity by disorder/pLDDT | Motivates pLDDT filtering |
| `ramadane2025brca1` | BRCA1 MAVE + BRIDGES | Likelihood ratios; RSA, ΔΔG, AlphaMissense | BRCA1 structure dependence of AlphaMissense |
| `bergquist2025calibration` | ClinVar | ClinGen calibration of AlphaMissense | Clinical context of discrepancies |
| `gerasimavicius2022lof` | Pathogenic mutations by mechanism | Structural effects, 3D clustering | Mechanistic reason for spatially clustered VEP failure |
| `kamburov2015clumps`, `tokheim2016hotmaps`, `meyer2016mutation3d` | Cancer somatic mutations | 3D clustering of mutation counts | Analogous spatial idea, different variable |
| `nemoto2012lmic` | Conservation scores | Local Moran's I on structure | Prior use of Moran's I on proteins (not residuals) |
| `moran1950notes`, `anselin1995lisa` | — | Global/local spatial autocorrelation | Statistical method |

## 10. Gaps this project can address (honestly framed)
1. A formal, permutation-tested 3D spatial-autocorrelation analysis of AlphaMissense–DMS rank disagreement, with explicit controls for sequence proximity. I did not find this in the searched literature.
2. A direct comparison of the PTEN activity versus abundance assays as references, to separate predictor error from assay readout.
3. Sensitivity to pLDDT thresholds and to the neighbourhood radius.

See `docs/novelty_assessment.md` for the search protocol and the recommended framing.
