import { fetchJSON, useLoad, type Summary } from "../lib/data";
import { Card, ErrorBox, Loading, SectionTitle } from "../components/ui";

// Publications: each DOI verified via Crossref (see docs/references.bib).
const PUBS = [
  ["Cheng J. et al. (2023) Accurate proteome-wide missense variant effect prediction with AlphaMissense. Science 381:eadg7492", "10.1126/science.adg7492"],
  ["Findlay G.M. et al. (2018) Accurate classification of BRCA1 variants with saturation genome editing. Nature 562:217–222", "10.1038/s41586-018-0461-z"],
  ["Mighell T.L. et al. (2018) A saturation mutagenesis approach to understanding PTEN lipid phosphatase activity and genotype–phenotype relationships. Am J Hum Genet 102:943–955", "10.1016/j.ajhg.2018.03.018"],
  ["Matreyek K.A. et al. (2021) Integrating thousands of PTEN variant activity and abundance measurements reveals variant subgroups and new dominant negatives in cancers. Genome Med 13:165", "10.1186/s13073-021-00984-x"],
  ["Jia X. et al. (2021) Massively parallel functional testing of MSH2 missense variants conferring Lynch syndrome risk. Am J Hum Genet 108:163–175", "10.1016/j.ajhg.2020.12.003"],
  ["Notin P. et al. (2023) ProteinGym: large-scale benchmarks for protein fitness prediction and design. NeurIPS 36 (Datasets & Benchmarks)", "10.52202/075280-2810"],
  ["Jumper J. et al. (2021) Highly accurate protein structure prediction with AlphaFold. Nature 596:583–589", "10.1038/s41586-021-03819-2"],
  ["Varadi M. et al. (2024) AlphaFold Protein Structure Database in 2024. Nucleic Acids Res 52:D368–D375", "10.1093/nar/gkad1011"],
  ["Livesey B.J., Marsh J.A. — analyses of agreement/disagreement between variant effect predictors and MAVEs (see docs/literature_review.md)", null],
  ["Moran P.A.P. (1950) Notes on continuous stochastic phenomena. Biometrika 37:17–23", "10.1093/biomet/37.1-2.17"],
] as const;

export default function Sources() {
  const s = useLoad(() => fetchJSON<Summary>("summary.json"), []);
  return (
    <div className="space-y-5">
      <SectionTitle kicker="Sources and data availability" title="Publications, datasets, licences and software">
        Raw data are not redistributed in bulk; they are re-downloaded by <code className="font-mono text-ink-200">scripts/download_data.py</code>, which verifies SHA-256 checksums.
        Derived per-variant tables (including AlphaMissense scores, CC BY 4.0) are provided with attribution.
      </SectionTitle>
      <Card title="Key publications">
        <ol className="list-decimal space-y-1.5 pl-5 text-sm text-ink-300">
          {PUBS.map(([t, doi]) => (
            <li key={t}>{t}{doi && <> · <a className="font-mono text-xs text-teal-400 hover:underline" href={`https://doi.org/${doi}`} target="_blank" rel="noreferrer">doi:{doi}</a></>}</li>
          ))}
        </ol>
        <p className="mt-2 text-xs text-ink-400">Full verified bibliography: <a className="text-teal-400 hover:underline" href="https://github.com/trapowiec2115s/MutationAtlas/blob/main/docs/references.bib">docs/references.bib</a>.</p>
      </Card>
      <Card title="Licences">
        <ul className="space-y-1 text-sm text-ink-300">
          <li><strong className="text-ink-100">AlphaMissense predictions</strong>: CC BY 4.0 (Zenodo doi:10.5281/zenodo.8208688; accessed via AlphaFold DB).</li>
          <li><strong className="text-ink-100">AlphaFold DB models and confidence files</strong>: CC BY 4.0.</li>
          <li><strong className="text-ink-100">UniProtKB</strong>: CC BY 4.0.</li>
          <li><strong className="text-ink-100">ProteinGym</strong>: MIT (benchmark files); underlying measurements from the cited publications.</li>
          <li><strong className="text-ink-100">MutationAtlas code</strong>: MIT. Third-party data keep their own licences.</li>
        </ul>
      </Card>
      {s.status === "loading" && <Loading what="data manifest" />}
      {s.status === "error" && <ErrorBox error={s.error} />}
      {s.status === "ready" && (
        <>
          <Card title={`Data provenance manifest (${s.data.manifest.files.length} files, generated ${s.data.manifest.generated_utc})`}>
            <div className="max-h-[420px] overflow-auto">
              <table className="w-full min-w-[900px] text-left text-xs">
                <thead className="sticky top-0 bg-ink-900 text-[10px] uppercase tracking-wider text-ink-400">
                  <tr><th className="py-1.5">File</th><th>Version</th><th>Retrieved (UTC)</th><th className="text-right">Bytes</th><th>SHA-256</th></tr>
                </thead>
                <tbody>
                  {s.data.manifest.files.map((f) => (
                    <tr key={f.path} className="border-t border-ink-800">
                      <td className="py-1"><a className="font-mono text-teal-400 hover:underline" href={f.url.split("#")[0]} target="_blank" rel="noreferrer">{f.path.replace("data/raw/", "")}</a></td>
                      <td className="text-ink-300">{f.version}</td><td className="font-mono text-ink-400">{f.retrieved_utc}</td>
                      <td className="text-right font-mono text-ink-400">{f.bytes.toLocaleString()}</td><td className="font-mono text-ink-500" title={f.sha256}>{f.sha256.slice(0, 16)}…</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
          <Card title="Software environment of the analysis run">
            <ul className="font-mono text-xs text-ink-300">
              {Object.entries(s.data.results.environment).map(([k, v]) => <li key={k}>{k}: {v}</li>)}
              <li>esda/libpysal (verification) · matplotlib (figures) · React 18 · 3Dmol.js 2.4 · Plotly.js 2.35</li>
            </ul>
          </Card>
        </>
      )}
    </div>
  );
}
