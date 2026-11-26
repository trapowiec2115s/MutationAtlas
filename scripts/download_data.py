"""Download all raw data used by MutationAtlas, with retries, caching and SHA-256 checksums.

Writes data/raw/manifest.json describing every file (URL, retrieval time, size,
sha256, source, license note, citation).  Re-running is idempotent: cached files
are kept unless --force is given; checksums are always recomputed and compared to
the previous manifest so silent upstream changes are detected.

Usage:  python scripts/download_data.py [--force]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import sys
import time
import zipfile
from pathlib import Path

import requests
try:  # use the OS certificate store (keeps TLS verification on; handles incomplete server chains)
    import truststore
    truststore.inject_into_ssl()
except ImportError:  # pragma: no cover
    pass

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFEST = RAW / "manifest.json"
UA = {"User-Agent": "MutationAtlas-research-downloader/1.0 (academic, non-commercial)"}

PROTEINS = {
    "BRCA1": "P38398",
    "PTEN": "P60484",
    "MSH2": "P43246",
}
# Pre-specified ProteinGym assays (see docs/statistical_analysis_plan.md, section 2).
ASSAYS = [
    "BRCA1_HUMAN_Findlay_2018",
    "PTEN_HUMAN_Mighell_2018",
    "PTEN_HUMAN_Matreyek_2021",
    "MSH2_HUMAN_Jia_2020",
]
PG_VERSION = "v1.3"
PG_COMMIT = "144fe22b07dfaeec2b366f2346203a9838a55b4c"  # pinned ProteinGym GitHub commit
PG_ZIP = f"https://marks.hms.harvard.edu/proteingym/ProteinGym_{PG_VERSION}/DMS_ProteinGym_substitutions.zip"
PG_REF = (f"https://raw.githubusercontent.com/OATML-Markslab/ProteinGym/{PG_COMMIT}/"
          "reference_files/DMS_substitutions.csv")
AFDB_API = "https://alphafold.ebi.ac.uk/api/prediction/{acc}"
UNIPROT_JSON = "https://rest.uniprot.org/uniprotkb/{acc}.json"
UNIPROT_FASTA = "https://rest.uniprot.org/uniprotkb/{acc}.fasta"

LICENSES = {
    "proteingym": "ProteinGym code/benchmark files: MIT (github.com/OATML-Markslab/ProteinGym). "
                  "Underlying DMS measurements originate from the cited publications; cite them.",
    "afdb": "AlphaFold DB structures and confidence files: CC BY 4.0 (alphafold.ebi.ac.uk). "
            "Cite Jumper et al. 2021 and Varadi et al.",
    "alphamissense": "AlphaMissense predictions as distributed via AlphaFold DB; see AlphaFold DB / "
                     "AlphaMissense terms (Cheng et al. 2023, Science). Cite Cheng et al. 2023.",
    "uniprot": "UniProtKB: CC BY 4.0 (uniprot.org). Cite The UniProt Consortium.",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: Path, force: bool = False, retries: int = 5) -> bool:
    """Download url -> dest (atomic). Returns True if downloaded, False if cached."""
    if dest.exists() and dest.stat().st_size > 0 and not force:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for attempt in range(1, retries + 1):
        try:
            with requests.get(url, headers=UA, stream=True, timeout=120) as r:
                r.raise_for_status()
                tmp = dest.with_suffix(dest.suffix + ".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                tmp.replace(dest)
            return True
        except Exception as e:  # noqa: BLE001 - report and retry any network error
            last = e
            wait = 2 ** attempt
            print(f"  ! attempt {attempt}/{retries} failed for {url}: {e}; retry in {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"Download failed after {retries} attempts: {url}\n  last error: {last}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-download even if cached")
    args = ap.parse_args()

    old = {}
    if MANIFEST.exists():
        old = {e["path"]: e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]}
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    entries = []

    def record(path: Path, url: str, source: str, citation: str, version: str, note: str = ""):
        rel = path.relative_to(ROOT).as_posix()
        digest = sha256(path)
        prev = old.get(rel)
        if prev and prev["sha256"] != digest:
            print(f"  WARNING: checksum changed for {rel} (upstream file changed)", file=sys.stderr)
        entries.append({
            "path": rel, "url": url, "source": source, "version": version,
            "retrieved_utc": prev["retrieved_utc"] if prev and prev["sha256"] == digest else now,
            "bytes": path.stat().st_size, "sha256": digest,
            "license": LICENSES[source], "citation": citation, "note": note,
        })
        print(f"  ok {rel}  sha256={digest[:12]}")

    # 1. ProteinGym reference metadata (pinned commit)
    print("ProteinGym reference file")
    p = RAW / "proteingym" / "DMS_substitutions.csv"
    fetch(PG_REF, p, args.force)
    record(p, PG_REF, "proteingym", "Notin et al. 2023, ProteinGym (NeurIPS Datasets & Benchmarks)",
           f"GitHub commit {PG_COMMIT}")

    # 2. ProteinGym DMS substitutions archive -> extract only the pre-specified assays
    print("ProteinGym DMS archive")
    zp = RAW / "proteingym" / f"DMS_ProteinGym_substitutions_{PG_VERSION}.zip"
    fetch(PG_ZIP, zp, args.force)
    record(zp, PG_ZIP, "proteingym", "Notin et al. 2023, ProteinGym", PG_VERSION,
           "Full archive kept locally only (not committed).")
    with zipfile.ZipFile(zp) as z:
        names = z.namelist()
        for a in ASSAYS:
            match = [n for n in names if n.endswith(f"/{a}.csv") or n == f"{a}.csv"]
            if len(match) != 1:
                raise RuntimeError(f"Assay {a} not found uniquely in archive: {match}")
            out = RAW / "proteingym" / "assays" / f"{a}.csv"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(z.read(match[0]))
            record(out, PG_ZIP + "#" + match[0], "proteingym",
                   "ProteinGym-processed DMS; original publication listed in DMS_substitutions.csv", PG_VERSION)

    # 3. Per-protein: UniProt entry + FASTA, AlphaFold DB model/confidence/PAE, AlphaMissense
    for gene, acc in PROTEINS.items():
        print(f"{gene} ({acc})")
        d = RAW / gene
        u = UNIPROT_JSON.format(acc=acc)
        fetch(u, d / f"uniprot_{acc}.json", args.force)
        record(d / f"uniprot_{acc}.json", u, "uniprot", "The UniProt Consortium, Nucleic Acids Res.",
               "UniProtKB REST (current release at retrieval)")
        u = UNIPROT_FASTA.format(acc=acc)
        fetch(u, d / f"uniprot_{acc}.fasta", args.force)
        record(d / f"uniprot_{acc}.fasta", u, "uniprot", "The UniProt Consortium", "UniProtKB REST")

        api_path = d / f"afdb_api_{acc}.json"
        fetch(AFDB_API.format(acc=acc), api_path, args.force)
        meta = json.loads(api_path.read_text(encoding="utf-8"))
        meta = [m for m in meta if m.get("uniprotAccession") == acc and m.get("modelEntityId", "").endswith("-F1")]
        if len(meta) != 1:
            raise RuntimeError(f"Expected one AFDB F1 model for {acc}, got {len(meta)}")
        m = meta[0]
        ver = f"AFDB model v{m['latestVersion']} ({m['modelEntityId']}, created {m['modelCreatedDate'][:10]})"
        record(api_path, AFDB_API.format(acc=acc), "afdb", "Varadi et al., AlphaFold DB", ver)
        for key, fname in [("pdbUrl", "model.pdb"), ("plddtDocUrl", "confidence.json"),
                           ("paeDocUrl", "pae.json")]:
            fetch(m[key], d / f"afdb_{fname}", args.force)
            record(d / f"afdb_{fname}", m[key], "afdb", "Jumper et al. 2021; Varadi et al.", ver)
        fetch(m["amAnnotationsUrl"], d / "alphamissense_aa_substitutions.csv", args.force)
        record(d / "alphamissense_aa_substitutions.csv", m["amAnnotationsUrl"], "alphamissense",
               "Cheng et al. 2023, Science 381:eadg7492", "AlphaMissense via AlphaFold DB")

    MANIFEST.write_text(json.dumps({"generated_utc": now, "files": entries}, indent=2), encoding="utf-8")
    print(f"\nManifest written: {MANIFEST.relative_to(ROOT)} ({len(entries)} files)")


if __name__ == "__main__":
    main()
