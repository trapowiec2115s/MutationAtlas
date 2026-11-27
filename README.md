# MutationAtlas

**Spatial analysis of discrepancies between AlphaMissense predictions and experimental variant-effect measurements in BRCA1, PTEN and MSH2.**

[![tests](https://github.com/trapowiec2115s/MutationAtlas/actions/workflows/tests.yml/badge.svg)](https://github.com/trapowiec2115s/MutationAtlas/actions/workflows/tests.yml)
[![pages](https://github.com/trapowiec2115s/MutationAtlas/actions/workflows/pages.yml/badge.svg)](https://github.com/trapowiec2115s/MutationAtlas/actions/workflows/pages.yml)

**Interactive explorer:** https://trapowiec2115s.github.io/MutationAtlas/ · **Polish version:** [README_PL.md](README_PL.md)

> ⚠️ **Research use only.** MutationAtlas compares a computational predictor with experimental functional assays. It does not diagnose disease or estimate anyone's cancer risk. An experimental functional effect is not the same as clinical pathogenicity. Structures are AlphaFold *predictions*.

![Molecular explorer](docs/screenshots/explorer.png)

## Question
Where AlphaMissense and deep-mutational-scanning (DMS) experiments disagree, is that disagreement scattered randomly over the protein, or does it cluster in 3D space beyond what linear sequence proximity explains?

## Main results
All numbers come from [`docs/results.md`](docs/results.md), which is generated from `results/results.json`.

| Protein · assay | Variants | Residues | Spearman ρ [95% CI] | Long-range Moran's I (H1) | Holm p | H1 |
|---|---:|---:|---|---:|---:|---|
| BRCA1 · Findlay 2018 (SGE) | 1,837 | 326 | 0.580 [0.522, 0.627] | −0.035 | 0.769 | not supported |
| PTEN · Mighell 2018 (activity) | 7,260 | 403 | 0.539 [0.488, 0.584] | 0.196 | 0.0065 | supported |
| MSH2 · Jia 2021 (6-TG resistance) | 16,749 | 934 | 0.416 [0.382, 0.450] | 0.111 | 0.0036 | supported |
| PTEN · Matreyek 2021 (abundance, secondary) | 5,083 | 383 | 0.477 [0.422, 0.530] | 0.284 | BH q 0.005 | exploratory |

- **H1** (pre-registered, primary): long-range contact graph (Cα ≤ 10 Å, |i−j| ≥ 5, pLDDT ≥ 70, ≥ 5 variants/residue) tested against a **sequence-order-preserving circular-shift null**.
- Disagreement clusters in 3D for **PTEN and MSH2** but **not BRCA1**. The PTEN/MSH2 effects are robust across 8–15 Å thresholds, pLDDT ≥ 90, sequence-exclusion windows and a PAE filter (exploratory).
- Disagreement correlates negatively with pLDDT. Post-hoc adjustment for pLDDT and burial attenuates the PTEN/MSH2 signal (I = 0.132 and 0.069) but does not remove it (exploratory).
- Key statistics were re-computed with an independent implementation (esda/libpysal) and match exactly.

**Relation to prior work.** Livesey & Marsh (2025 preprint; Nat Commun 2026) described predictor–assay agreement and disagreement, including these genes, in structural terms. This project adds a formal spatial-autocorrelation test with a sequence-aware null; it does not claim priority. See [`docs/novelty_assessment.md`](docs/novelty_assessment.md).

## Repository layout
```
analysis/mutationatlas/   pipeline.py · posthoc.py · verify.py · figures.py · summarize.py · export_web.py
analysis/tests/           28 pytest tests (synthetic fixtures, clearly labelled)
scripts/                  download_data.py (retries, caching, SHA-256 manifest) · run_all.sh/.ps1
data/raw/                 downloads (git-ignored) + manifest.json
data/processed/           validated per-variant / per-residue tables (derived, CC BY 4.0 inputs)
results/                  results.json · posthoc.json · verification.json · null_distributions.npz
figures/                  8 figures (+5b) as PNG / SVG / PDF
web/                      React + TypeScript + Vite + Tailwind + 3Dmol.js + Plotly (static, GitHub Pages)
docs/                     SAP, methodology, provenance, literature, novelty, limitations, audits
conference/               Polish abstracts, A0 poster (HTML source + PDF), presentation notes
```

## Reproduce
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
bash scripts/run_all.sh                                 # download → analysis → verify → figures → tests
```
Details: [`docs/reproducibility.md`](docs/reproducibility.md). Web app: `cd web && npm ci && npm run dev`.

## Documentation
[Research question](docs/research_question.md) · [Statistical analysis plan (pre-registered)](docs/statistical_analysis_plan.md) · [Methodology](docs/methodology.md) · [Results](docs/results.md) · [Limitations](docs/limitations.md) · [Data provenance](docs/data_provenance.md) · [Data dictionary](docs/data_dictionary.md) · [Literature review](docs/literature_review.md) · [Novelty assessment](docs/novelty_assessment.md) · [Medical claims audit](docs/medical_claims_audit.md) · [AI disclosure](docs/ai_disclosure.md) · [References (BibTeX)](docs/references.bib)

## Data and licences
- ProteinGym v1.3 (MIT; measurements from Findlay 2018, Mighell 2018, Matreyek 2021, Jia 2021).
- AlphaMissense predictions (CC BY 4.0, doi:10.5281/zenodo.8208688), obtained from AlphaFold DB.
- AlphaFold DB v6 models (CC BY 4.0).
- UniProtKB (CC BY 4.0).

Third-party data keep their own licences. **Code:** MIT (see `LICENSE`).

## Author
Tomasz Żurawski, Silesian University of Technology, Faculty of Applied Mathematics, Data Engineering and Artificial Intelligence. Contact: tomasz.zurawski161@gmail.com.
Prepared for the II Silesian Biochemical and Genetic Conference BIO-GEN MED (Medical University of Silesia). Generative AI assistance is disclosed in [`docs/ai_disclosure.md`](docs/ai_disclosure.md).
