# Reproducibility

## Environment
- Python 3.12 (tested 3.12.10, Windows 11; CI on Ubuntu). Exact package versions: `requirements.txt` (pip freeze of the analysis environment).
- Node.js ≥ 20 (tested 24.20). Exact versions: `web/package-lock.json`.
- Fixed seed **20261127** for all permutations and bootstraps. The circular-shift null is exhaustive and therefore deterministic.

## Full re-run (≈ 5 min analysis + downloads)
```bash
git clone https://github.com/trapowiec2115s/MutationAtlas.git
cd MutationAtlas
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py          # ~50 MB; verifies/records SHA-256 in data/raw/manifest.json
cd analysis
python -m mutationatlas.pipeline         # pre-registered analysis -> results/results.json
python -m mutationatlas.posthoc          # post-hoc exploratory -> results/posthoc.json
python -m mutationatlas.verify           # independent re-computation (exit code 1 on mismatch)
python -m mutationatlas.summarize        # docs/results.md
python -m mutationatlas.figures          # figures/*.png|svg|pdf
python -m mutationatlas.export_web       # web/public/data/
python -m pytest                         # 28 tests
cd ../web && npm ci && npm run lint && npm run typecheck && npm run build
npx playwright install chromium && npm run test:e2e
```
Or run `scripts/run_all.sh` (bash) / `scripts/run_all.ps1` (PowerShell).

## Conference materials
```bash
python conference/abstracts/build_abstracts.py   # re-checks every quoted number against results.json
python conference/poster/build_poster.py
cd web && npx vite preview --port 4173 &         # needed for 3D renders
node tools/capture_structures.mjs ../conference/poster/assets
node tools/render_poster.mjs ../conference/poster/poster_A0.html ../conference/poster
```

## Expected invariants
- `results/verification.json` → `"all_pass": true`.
- The download script warns if any upstream checksum changed. AlphaFold DB, UniProt and AlphaMissense files are served "latest", so future releases may differ. The SHA-256 values in the manifest identify the exact inputs used here.
- Upstream changes (e.g. an AlphaFold DB v7 model) can change results. Compare against the committed `results/results.json`.
