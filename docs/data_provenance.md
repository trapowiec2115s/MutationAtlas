# Data provenance

The authoritative, machine-readable record is **`data/raw/manifest.json`**, written by `scripts/download_data.py`. It holds the URL, version, UTC retrieval time, size, SHA-256, licence and citation for each of the 27 files. Raw files are not committed (`.gitignore`); re-run the script to obtain byte-identical copies, verified against the manifest checksums.

| Source | What | Version | Licence | Cite |
|---|---|---|---|---|
| ProteinGym | `DMS_substitutions.csv` (metadata) | GitHub commit `144fe22b07dfaeec2b366f2346203a9838a55b4c` | MIT | Notin et al. 2023 |
| ProteinGym | `DMS_ProteinGym_substitutions.zip` → 4 assay CSVs | v1.3 (`marks.hms.harvard.edu/proteingym/ProteinGym_v1.3/`) | MIT (benchmark); measurements from the original publications | Notin et al. 2023 + assay papers |
| AlphaFold DB | model PDB, confidence JSON, PAE JSON for AF-P38398-F1, AF-P60484-F1, AF-P43246-F1 | model v6 (created 2025-08-01 per API) | CC BY 4.0 | Jumper et al. 2021; Varadi et al. 2024 |
| AlphaMissense | `AF-{acc}-F1-aa-substitutions.csv` via AlphaFold DB | as served by AFDB at retrieval | CC BY 4.0 (Zenodo 10.5281/zenodo.8208688) | Cheng et al. 2023 |
| UniProtKB | FASTA + JSON entries | release current at retrieval (2026-11-27) | CC BY 4.0 | UniProt Consortium |

## Assays (verified from ProteinGym metadata)

| DMS_id | Publication (DOI) | Readout | raw phenotype | raw directionality |
|---|---|---|---|---|
| BRCA1_HUMAN_Findlay_2018 | 10.1038/s41586-018-0461-z | Saturation genome editing, HAP1 cell fitness | function_score | +1 |
| PTEN_HUMAN_Mighell_2018 | 10.1016/j.ajhg.2018.03.018 | Yeast growth as a proxy for lipid-phosphatase activity | Fitness_score | +1 |
| PTEN_HUMAN_Matreyek_2021 | 10.1186/s13073-021-00984-x | VAMP-seq protein abundance | score_total | +1 |
| MSH2_HUMAN_Jia_2020 | 10.1016/j.ajhg.2020.12.003 | 6-thioguanine resistance (loss of MMR function) | LOF score | −1 (ProteinGym flips, so higher DMS_score = more functional) |

Note: ProteinGym's ID says "Jia_2020"; the article appeared in AJHG volume 108 (2021). It is cited as Jia et al. 2021.

## Redistribution in this repository
- `data/processed/` and `web/public/data/` contain **derived** per-variant tables: ProteinGym DMS scores, AlphaMissense scores and AlphaFold pLDDT, with ranks and disagreement. The three AlphaFold DB PDB files are included in `web/public/data/` for the 3D viewer. All of these are redistributed under their CC BY 4.0 / MIT terms, with attribution in the app, the README and this file.
- The full ProteinGym archive and other raw downloads are **not** committed.

## Integrity checks performed
- UniProt sequence = ProteinGym `target_seq` = AlphaFold DB model sequence for all three proteins.
- 0 reference-residue mismatches for DMS variants and for all AlphaMissense rows.
- pLDDT JSON matches PDB B-factors exactly.
- PAE matrix dimensions equal sequence length.
