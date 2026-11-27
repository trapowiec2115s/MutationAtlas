import { Card, SectionTitle } from "../components/ui";

const REPO = "https://github.com/trapowiec2115s/MutationAtlas";

export default function Methods() {
  return (
    <div className="space-y-5">
      <SectionTitle kicker="Methodology" title="How the analysis was done">
        Full details: <a className="text-teal-400 hover:underline" href={`${REPO}/blob/main/docs/methodology.md`}>docs/methodology.md</a> and the pre-registered{" "}
        <a className="text-teal-400 hover:underline" href={`${REPO}/blob/main/docs/statistical_analysis_plan.md`}>statistical analysis plan</a> (committed before any agreement or spatial statistic was computed).
      </SectionTitle>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="1 · Data and provenance">
          <ul className="list-disc space-y-1.5 pl-4 text-sm text-ink-300">
            <li>Experimental scores: ProteinGym v1.3 DMS substitution files (BRCA1 Findlay 2018; PTEN Mighell 2018 [primary] and Matreyek 2021 [secondary]; MSH2 Jia 2021). The primary assay per protein was chosen in advance by a fixed rule: a functional (non-abundance) readout with the most substitutions.</li>
            <li>AlphaMissense per-variant scores and AlphaFold DB v6 models (pLDDT, PAE) downloaded from AlphaFold DB; UniProtKB sequences and features from the UniProt REST API.</li>
            <li>Every file is recorded with URL, version, retrieval time and SHA-256 in <code className="font-mono text-xs">data/raw/manifest.json</code>.</li>
          </ul>
        </Card>
        <Card title="2 · Variant processing and validation">
          <ul className="list-disc space-y-1.5 pl-4 text-sm text-ink-300">
            <li>Single missense substitutions only (no synonymous, stop, indel, multi-mutant or non-standard residue); exclusions are logged per reason.</li>
            <li>Reference residues validated against UniProt canonical sequences. All three ProteinGym target sequences and AlphaFold models are identical to UniProt, so no renumbering was needed. Pipeline halts at &gt; 1 % mismatches.</li>
            <li>Duplicates are averaged (none found). Missing scores are excluded, not imputed.</li>
          </ul>
        </Card>
        <Card title="3 · Disagreement measure">
          <p className="text-sm text-ink-300">Both scores are oriented so that higher = more damaging: E = −DMS_score, A = AlphaMissense pathogenicity. Within each assay, mid-rank percentiles r = (rank − 0.5)/n are computed (ties averaged).</p>
          <p className="mt-2 font-mono text-sm text-violet-300">D = |r_A − r_E|  ∈ [0, 1)      S = r_A − r_E</p>
          <p className="mt-2 text-sm text-ink-300">Residue disagreement = median D over the residue's variants. Raw scores are never subtracted. Neither score is treated as ground truth, so no variant is called a “false positive” or “false negative”.</p>
        </Card>
        <Card title="4 · Spatial statistics">
          <ul className="list-disc space-y-1.5 pl-4 text-sm text-ink-300">
            <li>Moran's I on binary Cα–Cα contact graphs (≤ 10 Å primary; 8, 12, 15 Å sensitivity) using residues with ≥ 5 variants and pLDDT ≥ 70.</li>
            <li><strong className="text-ink-100">H2</strong>: full graph vs 9,999 random permutations (exchangeability). It cannot separate 3D from sequence proximity.</li>
            <li><strong className="text-ink-100">H1</strong>: long-range graph (|i−j| ≥ 5) vs all n−1 circular shifts of the profile along the sequence, which keeps the profile's sequence autocorrelation and breaks only its alignment with the 3D contact map.</li>
            <li>Holm correction within H1 and H2 (3 tests each); BH-FDR for exploratory analyses; fixed seed 20261127.</li>
            <li>Independent re-computation of Moran's I with esda/libpysal and of Spearman ρ with a separate implementation: identical to numerical precision.</li>
          </ul>
        </Card>
      </div>
      <Card title="Limitations">
        <ul className="grid list-disc gap-x-8 gap-y-1.5 pl-4 text-sm text-ink-300 md:grid-cols-2">
          <li>Three proteins and four assays: no generalisation to AlphaMissense as a whole.</li>
          <li>Each assay measures one phenotype in one system (yeast, HAP1, HEK293). Disagreement may reflect assay-specific biology or noise rather than model error.</li>
          <li>Structures are AlphaFold predictions; low-confidence regions are excluded, and inter-domain geometry is uncertain (PAE sensitivity analysis provided).</li>
          <li>BRCA1 SGE covers only SNV-accessible substitutions in RING/BRCT exons (≤ ~7 per residue).</li>
          <li>Disagreement correlates with pLDDT. After post-hoc adjustment for pLDDT and burial the PTEN/MSH2 signal is smaller but remains; this analysis is exploratory.</li>
          <li>The circular-shift null has p-value resolution 1/n and is affected by wrap-around and gaps between covered segments.</li>
          <li>AlphaMissense's score thresholds were calibrated against clinical variant labels. For well-studied genes such labels can partly rest on functional-assay evidence (e.g. MSH2), so the two sources may not be fully independent.</li>
          <li>Statistical associations are reported without causal or mechanistic interpretation.</li>
        </ul>
      </Card>
      <Card title="Reproducibility">
        <pre className="overflow-x-auto rounded bg-ink-950 p-3 font-mono text-xs text-ink-200">{`git clone ${REPO}.git && cd MutationAtlas
python -m venv .venv && .venv/Scripts/pip install -r requirements.txt   # (Linux/macOS: .venv/bin/pip)
python scripts/download_data.py          # downloads + checksums -> data/raw/manifest.json
cd analysis && python -m mutationatlas.pipeline && python -m mutationatlas.posthoc
python -m mutationatlas.verify && python -m mutationatlas.figures && python -m mutationatlas.export_web
python -m pytest`}</pre>
      </Card>
    </div>
  );
}
