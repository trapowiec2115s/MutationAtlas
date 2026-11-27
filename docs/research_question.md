# Research question

## Working titles
- **PL:** „Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2”
- **EN:** "Spatial Analysis of Discrepancies Between AlphaMissense Predictions and Experimental Variant Effect Measurements in BRCA1, PTEN, and MSH2"

## Question (as refined after the literature review)
Livesey & Marsh (2025 preprint; Nat Commun 2026; see `novelty_assessment.md`) have already described where variant effect predictors and multiplexed assays agree and disagree. Their work covers these genes and assays, maps disagreement onto structures and links it to burial, disorder and domains. So this project does **not** claim to be the first to study predictor–assay disagreement in a structural context.

The refined question asks something narrower:

> Is residue-level rank disagreement between AlphaMissense and experimental DMS measurements **spatially autocorrelated in the predicted 3D structure**, and does any autocorrelation remain after accounting for **linear sequence proximity**? This is tested formally with Moran's I and a sequence-order-preserving (circular-shift) null, separately for BRCA1, PTEN and MSH2.

## Hypotheses
See `statistical_analysis_plan.md` §1. H1 (primary): long-range 3D autocorrelation exceeds a sequence-preserving null. H2 (secondary): autocorrelation exceeds complete exchangeability.

## Out of scope
- Building or training a new pathogenicity predictor.
- Clinical classification of any variant, diagnosis, or risk estimation.
- Generalising to AlphaMissense as a whole, or to proteins other than these three.

## Answer (from `results.md`)
- **H1 supported for PTEN and MSH2; not supported for BRCA1** (Holm-adjusted).
- Post-hoc adjustment for pLDDT and burial attenuates but does not remove the PTEN/MSH2 effect (exploratory).
