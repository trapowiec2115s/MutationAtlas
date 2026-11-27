# PROGRESS

Last updated: 2026-11-27

## Completed
- [x] Project set up on Desktop (`C:\Users\bogum\Desktop\MutationAtlas`); git; Python 3.12 venv; Node 24 / npm.
- [x] Literature review, verified BibTeX (52 entries, DOIs checked via Crossref), novelty assessment (closest prior work: Livesey & Marsh 2025/2026 → question refined to a formal 3D autocorrelation test with a sequence-aware null).
- [x] Conference regulations located (dated 20.11.2026) → `docs/conference_requirements.md`.
- [x] Statistical analysis plan v1.0 committed **before** analysis (commit `50e05c3`).
- [x] Data downloaded with retries, checksums and manifest (27 files). ProteinGym v1.3, AlphaFold DB v6, AlphaMissense, UniProt.
- [x] Validation: sequences identical to UniProt; 0 mismatches, 0 duplicates, 0 exclusions, 0 unmatched.
- [x] Pre-registered analysis run; H1 supported for PTEN and MSH2, not BRCA1.
- [x] Post-hoc analyses (pLDDT + burial adjustment; PTEN domain-centring), labelled and logged in SAP §11.
- [x] Independent re-computation (esda/libpysal, pandas): all pass.
- [x] 28 pytest tests pass. Web: ESLint, tsc, production build, and 5 Playwright tests pass locally.
- [x] Figures 1–8 (+5b) in PNG/SVG/PDF; auto-generated `docs/results.md`.
- [x] Web app (React/TS/Vite/Tailwind/3Dmol.js/Plotly): overview, explorer, inspector, statistics, comparison, methodology, sources.
- [x] Polish abstracts (5 lengths + regulation-compliant recommended version), every number checked programmatically.
- [x] A0 poster (HTML source → PDF + 150 DPI PNG), presentation notes (3-min and 2-min), jury Q&A, LinkedIn drafts (PL/EN).
- [x] Documentation set (README, README_PL, docs/*).
- [x] Public repo https://github.com/trapowiec2115s/MutationAtlas created and pushed; topics set.
- [x] GitHub Actions: `tests` (pytest + verify + lint/typecheck/build/Playwright) and `pages` succeeded on first push.
- [x] GitHub Pages live at https://trapowiec2115s.github.io/MutationAtlas/; verified headlessly (`web/tools/check_live.mjs`): data loads, 3D canvas renders, no page errors.

## Decisions
- Primary assay rule: functional readout with the most variants. PTEN abundance (Matreyek) is secondary.
- Disagreement = |percentile-rank difference|; residue median; n ≥ 5; pLDDT ≥ 70; 10 Å Cα graph.
- H1 null = exhaustive circular shift along sequence order. H2 = 9,999 random permutations.
- Colour scale for disagreement switched from a single-hue violet ramp to viridis (0–0.4) after visual inspection showed insufficient contrast. This is a display choice only and does not change any statistic.
- The conference logo is used on the poster because §5 of the regulations requires it and the organiser publishes it for that purpose. No university logos are used.

## Blockers / issues encountered
- `marks.hms.harvard.edu` sends an incomplete TLS chain → fixed by using the OS trust store (`truststore`), keeping verification enabled.
- AlphaFold DB returns 403 without a User-Agent → a generic research UA is sent.

## Remaining / requires human action
- [ ] Author review of all scientific content, interpretation and references.
- [ ] Verify the official Polish faculty name (marked `[DO WERYFIKACJI]` in the abstracts).
- [ ] Submit the abstract via the conference form and e-mail the poster PDF to biogenmed2@gmail.com by **30.11.2026** (not done automatically).
- [ ] Optional: confirm with the organisers that AI-assisted analysis code is acceptable under §5.12.
- [ ] Optional: Polish axis labels in the poster figures (currently English).
