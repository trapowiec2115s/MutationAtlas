# Data dictionary

## `data/processed/{assay}_variants.csv` (one row per unique missense variant)
| Column | Type | Meaning |
|---|---|---|
| ref, pos, alt | str, int, str | UniProt reference residue, 1-based UniProt position, substituted residue |
| dms_score | float | ProteinGym `DMS_score` (higher = more functional in this assay) |
| n_dup | int | number of input rows aggregated (mean) into this variant |
| variant | str | `{ref}{pos}{alt}` |
| A | float | AlphaMissense `am_pathogenicity` (0–1; higher = more likely pathogenic, as predicted) |
| am_class | str | AlphaMissense class label (`LBen`, `Amb`, `LPath`) as distributed |
| E | float | −dms_score (higher = more damaging in this assay) |
| r_E, r_A | float | within-assay mid-rank percentiles (rank − 0.5)/n of E and A |
| D | float | absolute rank disagreement |r_A − r_E| |
| S | float | signed rank disagreement r_A − r_E (> 0: AM ranks the variant as more damaging than the assay) |
| plddt | float | AlphaFold DB pLDDT of the residue (predicted-structure confidence, 0–100) |
| domain | str | UniProt feature assigned (see methodology §9) or `unannotated` |

## `data/processed/{assay}_residues.csv` (one row per measured residue)
| Column | Meaning |
|---|---|
| pos, ref | position, reference residue |
| n_var | variants measured at the residue |
| D_res, S_res | median D, median S |
| E_med, A_med, rE_med, rA_med | medians of E, A, r_E, r_A |
| x, y, z | Cα coordinates (Å) in the AlphaFold DB model |
| plddt, plddt_category | pLDDT and AFDB category (VL/L/M/H) |
| domain | UniProt feature label |
| included_primary | True if n_var ≥ 5 and pLDDT ≥ 70 (primary spatial set) |

## `data/processed/{assay}_excluded.csv`
`mutant`, `reason`: every excluded input row with its reason (empty for all four assays).

## `data/processed/{gene}_structure.csv`
All residues of the AlphaFold model: pos, resname, aa, x, y, z, bfactor, plddt, plddt_category, domain.

## `results/results.json`
Per assay: `qc` (counts, filtering, metadata), `global` (ρ, CI, n), `disagreement` (summaries), `spatial_primary` (Moran tests: I, z, p_one_sided, null mean/sd, n_nodes, n_edges, n_isolates, Holm p for H1/H2, BH q for the others), `spatial_sensitivity` (list), `domains`, `exploratory_correlations`. Top level: seed, permutations, environment.

## `results/posthoc.json`, `results/verification.json`, `results/null_distributions.npz`
Post-hoc tests (own BH family); independent re-computation checks; null samples keyed `"{assay}|{test}"`.

## `web/public/data/*.json`
Compact column-oriented copies of the above for the web app (rounded to 4 decimals for display; statistics are not recomputed in the browser).
