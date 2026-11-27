import { ASSAYS, fetchJSON, fmt, fmtP, useLoad, type Summary } from "../lib/data";
import { GENE_COLOR } from "../lib/colors";
import { Card, ErrorBox, Loading, Plot, SectionTitle } from "../components/ui";

export default function Compare() {
  const s = useLoad(() => fetchJSON<Summary>("summary.json"), []);
  if (s.status === "loading") return <Loading />;
  if (s.status === "error") return <ErrorBox error={s.error} />;
  const R = s.data.results;
  const names = ASSAYS.map((a) => `${a.gene} · ${a.short}`);
  const colors = ASSAYS.map((a) => GENE_COLOR[a.gene]);
  const rho = ASSAYS.map((a) => R.assays[a.id].global);
  const I = (k: "full_graph_exchangeability" | "long_range_circular_shift") => ASSAYS.map((a) => R.assays[a.id].spatial_primary[k]!);

  return (
    <div className="space-y-5">
      <SectionTitle kicker="Comparative analysis" title="Proteins side by side">
        <span className="text-amber-300">Caution:</span> the four assays measure different phenotypes (cell fitness, enzymatic activity in yeast, drug resistance, protein abundance) on different scales,
        with different coverage and noise. Rank-based statistics make the numbers dimensionless, but they are <strong>not</strong> directly comparable measures of model quality, and three proteins
        do not support general claims about AlphaMissense.
      </SectionTitle>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card title="Spearman ρ with residue-cluster bootstrap 95% CI">
          <Plot height={300} ariaLabel="Spearman correlation per assay with confidence intervals" filename="compare_spearman"
            data={[{ type: "scatter", mode: "markers", x: rho.map((r) => r.spearman_rho), y: names, marker: { size: 11, color: colors },
              error_x: { type: "data", symmetric: false, array: rho.map((r) => r.ci_high - r.spearman_rho), arrayminus: rho.map((r) => r.spearman_rho - r.ci_low), color: "#8a909a", thickness: 1.5 },
              hovertemplate: "%{y}<br>ρ = %{x:.3f}<extra></extra>" }]}
            layout={{ xaxis: { title: { text: "Spearman ρ (E vs AlphaMissense)" }, range: [0, 1] }, yaxis: { autorange: "reversed" }, margin: { l: 150, r: 10, t: 10, b: 44 } }} />
        </Card>
        <Card title="Moran's I of residue disagreement (primary configuration)">
          <Plot height={300} ariaLabel="Moran's I per assay for full and long-range graphs" filename="compare_moran"
            data={[
              { type: "bar", orientation: "h", name: "full 10 Å graph", x: I("full_graph_exchangeability").map((t) => t.I), y: names, marker: { color: "#2dd4bf" } },
              { type: "bar", orientation: "h", name: "long-range graph (|i−j| ≥ 5)", x: I("long_range_circular_shift").map((t) => t.I), y: names, marker: { color: "#a78bfa" } },
            ]}
            layout={{ barmode: "group", xaxis: { title: { text: "Moran's I" }, zeroline: true }, yaxis: { autorange: "reversed" }, margin: { l: 150, r: 10, t: 10, b: 60 }, legend: { orientation: "h", y: -0.25 } }} />
        </Card>
      </div>
      <Card title="Summary table">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[880px] text-right font-mono text-xs">
            <thead className="text-[10px] uppercase tracking-wider text-ink-400">
              <tr><th className="py-1.5 text-left font-sans">Assay</th><th>ρ</th><th>95% CI</th><th>mean |Δr|</th><th>spatial n</th><th>I full</th><th>Holm p (H2)</th><th>I long-range</th><th>Holm p (H1)</th><th className="text-left font-sans">H1</th></tr>
            </thead>
            <tbody>
              {ASSAYS.map((a) => {
                const A = R.assays[a.id];
                const f = A.spatial_primary.full_graph_exchangeability!, l = A.spatial_primary.long_range_circular_shift!;
                const ok = a.role === "primary" ? (l.p_holm_H1! < 0.05 ? "supported" : "not supported") : "secondary: exploratory only";
                return (
                  <tr key={a.id} className="border-t border-ink-800">
                    <td className="py-1.5 text-left font-sans" style={{ color: GENE_COLOR[a.gene] }}>{a.gene} · {a.short}</td>
                    <td>{fmt(A.global.spearman_rho)}</td><td>{fmt(A.global.ci_low)}–{fmt(A.global.ci_high)}</td><td>{fmt(A.disagreement.mean_D)}</td>
                    <td>{l.n_nodes}</td><td>{fmt(f.I)}</td><td>{a.role === "primary" ? fmtP(f.p_holm_H2) : `q ${fmtP(f.q_bh_exploratory)}`}</td>
                    <td>{fmt(l.I)}</td><td>{a.role === "primary" ? fmtP(l.p_holm_H1) : `q ${fmtP(l.q_bh_exploratory)}`}</td>
                    <td className="text-left font-sans text-ink-300">{ok}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-[11px] text-ink-400">Moran's I depends on the contact graph (size and shape of each protein, the residue set), so its magnitude is not a calibrated effect size across proteins. Compare it with each protein's own null distribution (z-scores on the Statistics page).</p>
      </Card>
    </div>
  );
}
