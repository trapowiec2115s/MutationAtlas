#!/usr/bin/env bash
# Full reproducible run: download -> pre-registered analysis -> post hoc -> verification -> outputs -> tests.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python}
$PY scripts/download_data.py
cd analysis
$PY -m mutationatlas.pipeline
$PY -m mutationatlas.posthoc
$PY -m mutationatlas.verify
$PY -m mutationatlas.summarize
$PY -m mutationatlas.figures
$PY -m mutationatlas.export_web
$PY -m pytest -q
cd ..
PYTHONIOENCODING=utf-8 $PY conference/abstracts/build_abstracts.py
echo "Done. See docs/results.md"
