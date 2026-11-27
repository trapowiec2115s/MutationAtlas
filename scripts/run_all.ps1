# Full reproducible run (PowerShell). Activate the virtual environment first: .venv\Scripts\Activate.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$env:PYTHONIOENCODING = "utf-8"
python scripts/download_data.py; if (-not $?) { exit 1 }
Push-Location analysis
foreach ($m in "pipeline", "posthoc", "verify", "summarize", "figures", "export_web") {
  python -m "mutationatlas.$m"; if ($LASTEXITCODE -ne 0) { Pop-Location; exit 1 }
}
python -m pytest -q; if ($LASTEXITCODE -ne 0) { Pop-Location; exit 1 }
Pop-Location
python conference/abstracts/build_abstracts.py
Write-Output "Done. See docs/results.md"
