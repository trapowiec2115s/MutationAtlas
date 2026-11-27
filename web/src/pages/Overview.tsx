import { ASSAYS, fetchJSON, fmt, fmtInt, fmtP, supported, useLoad, type Summary } from "../lib/data";
import { GENE_COLOR } from "../lib/colors";
import { Badge, Card, ErrorBox, Loading, SectionTitle, Stat } from "../components/ui";

export default function Overview() {
  const s = useLoad(() => fetchJSON<Summary>("summary.json"), []);
  if (s.status === "loading") return <Loading what="analysis summary" />;
  if (s.status === "error") return <ErrorBox error={s.error} />;
  const R = s.data.results;
  const prim = ASSAYS.filter((a) => a.role === "primary");
  const totalVar = prim.reduce((acc, a) => acc + R.assays[a.id].global.n_variants, 0);
  const totalRes = prim.reduce((acc, a) => acc + R.assays[a.id].global.n_residues, 0);
  const h1 = prim.map((a) => ({ a, t: R.assays[a.id].spatial_primary.long_range_circular_shift! }));
  const h1Supported = h1.filter((x) => supported(x.t.p_holm_H1)).map((x) => x.a.gene);
  const h1Not = h1.filter((x) => !supported(x.t.p_holm_H1)).map((x) => x.a.gene);

  return (
    <div className="space-y-8">
      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-[0.18em] text-teal-400">Research question</div>
          <h1 className="mt-2 text-3xl font-semibold leading-tight text-ink-100 md:text-[34px]">
            Is disagreement between AlphaMissense and experimental variant-effect assays spatially organised in protein structures?
          </h1>
          <p className="mt-4 max-w-3xl text-[15px] leading-relaxed text-ink-300">
            For BRCA1, PTEN and MSH2 we rank-transform experimental deep-mutational-scanning scores and AlphaMissense
            predictions, measure per-variant rank disagreement, aggregate it per residue, and test with Moran's I whether
            residues that are close in the AlphaFold-predicted structure have similar disagreement, including a
            sequence-preserving null that separates 3D proximity from linear sequence proximity. This is not a new
            predictor; it characterises where an existing model and experiments diverge.
          </p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Badge tone="teal">Pre-registered analysis plan</Badge>
            <Badge tone="violet">{R.n_perm.toLocaleString()} permutations · seed {R.seed}</Badge>
            <Badge tone="amber">Independent re-computation: {s.data.verification.all_pass ? "all checks passed" : "FAILED"}</Badge>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3 self-start">
          <Stat label="Primary assays" value={prim.length} sub="+1 secondary (PTEN abundance)" />
          <Stat label="Variants analysed" value={fmtInt(totalVar)} sub="matched missense, primary assays" accent="text-teal-400" />
          <Stat label="Residues measured" value={fmtInt(totalRes)} sub="distinct positions, primary assays" />
          <Stat label="H1 supported" value={`${h1Supported.length} / ${prim.length}`} sub={`Holm-adjusted α = 0.05`} accent="text-violet-300" />
        </div>
      </div>

      <Card title="Main findings (generated from results/results.json)">
        <ul className="space-y-2 text-sm leading-relaxed text-ink-300">
          {prim.map((a) => {
            const A = R.assays[a.id];
            return (
              <li key={a.id}><strong style={{ color: GENE_COLOR[a.gene] }}>{a.gene}</strong> ({a.short}): Spearman ρ = {fmt(A.global.spearman_rho)}{" "}
                [95% CI {fmt(A.global.ci_low)}–{fmt(A.global.ci_high)}], n = {fmtInt(A.global.n_variants)} variants / {A.global.n_residues} residues.
                Long-range 3D Moran's I = {fmt(A.spatial_primary.long_range_circular_shift!.I)} (Holm p = {fmtP(A.spatial_primary.long_range_circular_shift!.p_holm_H1)}).
              </li>
            );
          })}
          <li>
            The primary hypothesis H1 (spatial autocorrelation beyond sequence order) is{" "}
            <strong className="text-ink-100">supported for {h1Supported.join(" and ") || "none"}</strong>
            {h1Not.length > 0 && <> and <strong className="text-ink-100">not supported for {h1Not.join(", ")}</strong></>}. Results differ between
            proteins and are not generalised beyond these three assays.
          </li>
          <li>Post-hoc (exploratory) adjustment for pLDDT and a burial proxy weakens but does not remove the PTEN and MSH2 signal; see Statistics.</li>
        </ul>
      </Card>

      <div>
        <SectionTitle kicker="Datasets" title="Verified assays and structures" />
        <div className="overflow-x-auto rounded-lg border border-ink-700">
          <table className="w-full min-w-[820px] text-left text-sm">
            <thead className="bg-ink-900 text-[11px] uppercase tracking-wider text-ink-400">
              <tr><th className="px-3 py-2">Protein</th><th className="px-3 py-2">Assay (ProteinGym ID)</th><th className="px-3 py-2">Readout</th>
                <th className="px-3 py-2 text-right">Variants</th><th className="px-3 py-2 text-right">Residues</th>
                <th className="px-3 py-2 text-right">Primary spatial set</th><th className="px-3 py-2">Structure</th></tr>
            </thead>
            <tbody>
              {ASSAYS.map((a) => {
                const A = R.assays[a.id];
                const st = R.structures[a.gene];
                return (
                  <tr key={a.id} className="border-t border-ink-800">
                    <td className="px-3 py-2 font-semibold" style={{ color: GENE_COLOR[a.gene] }}>{a.gene} <span className="font-mono text-xs font-normal text-ink-400">{A.qc.uniprot as string}</span></td>
                    <td className="px-3 py-2 font-mono text-xs">{a.id} {a.role === "secondary" && <Badge>secondary</Badge>}</td>
                    <td className="px-3 py-2 text-ink-300">{a.readout}</td>
                    <td className="px-3 py-2 text-right font-mono">{fmtInt(A.global.n_variants)}</td>
                    <td className="px-3 py-2 text-right font-mono">{A.global.n_residues}</td>
                    <td className="px-3 py-2 text-right font-mono">{A.qc.n_residues_primary_set as number}</td>
                    <td className="px-3 py-2 text-xs text-ink-400">{st.model} v{st.version} · predicted · mean pLDDT {fmt(st.mean_plddt, 1)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-xs text-ink-400">Experimental scores measure a molecular or cellular phenotype in a specific assay. They are not clinical pathogenicity labels. BRCA1 coverage is limited to the regions targeted by saturation genome editing (RING and BRCT exons).</p>
      </div>
    </div>
  );
}
