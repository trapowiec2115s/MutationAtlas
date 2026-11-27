import { useMemo, useState } from "react";
import MolViewer, { type Representation, type ResidueStyle } from "../components/MolViewer";
import { ASSAYS, UNIPROT, downloadText, fetchJSON, fetchText, fmt, useLoad, type AssayData, type Summary, type StructureData } from "../lib/data";
import { DOMAIN_PALETTE, GENE_COLOR, MISSING, SCALES, plddtColor, ramp, rampCss, type ColorMode } from "../lib/colors";
import { Badge, Card, Empty, ErrorBox, Loading, Plot } from "../components/ui";

const MODES: { id: ColorMode; label: string }[] = [
  { id: "disagreement", label: "Disagreement |r_A − r_E|" },
  { id: "signed", label: "Signed disagreement" },
  { id: "alphamissense", label: "AlphaMissense score" },
  { id: "experimental", label: "Experimental effect" },
  { id: "plddt", label: "Structural confidence (pLDDT)" },
  { id: "domain", label: "UniProt domain" },
];

export default function Explorer() {
  const [assayId, setAssayId] = useState(ASSAYS[1].id);
  const assay = ASSAYS.find((a) => a.id === assayId)!;
  const gene = assay.gene;
  const data = useLoad(async () => {
    const [a, s, pdb, sum] = await Promise.all([
      fetchJSON<AssayData>(`${assayId}.json`), fetchJSON<StructureData>(`${gene}_structure.json`),
      fetchText(`${gene}_AF-${UNIPROT[gene]}-F1.pdb`), fetchJSON<Summary>("summary.json"),
    ]);
    return { a, s, pdb, sum };
  }, [assayId]);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end gap-3">
        <div>
          <h1 className="text-xl font-semibold text-ink-100">Molecular explorer</h1>
          <p className="text-xs text-ink-400">AlphaFold DB predicted structures coloured by analysis outputs. Drag to rotate · scroll to zoom · click a residue.</p>
        </div>
        <div className="ml-auto flex flex-wrap gap-1.5" role="radiogroup" aria-label="Protein and assay">
          {ASSAYS.map((a) => (
            <button key={a.id} role="radio" aria-checked={a.id === assayId} onClick={() => setAssayId(a.id)}
              className={`rounded-md border px-3 py-1.5 text-left text-xs transition-colors ${a.id === assayId ? "border-teal-500 bg-ink-800 text-ink-100" : "border-ink-700 text-ink-400 hover:border-ink-500"}`}>
              <span className="font-semibold" style={{ color: GENE_COLOR[a.gene] }}>{a.gene}</span> · {a.short}
              {a.role === "secondary" && <span className="ml-1 text-ink-500">(secondary)</span>}
            </button>
          ))}
        </div>
      </div>
      {data.status === "loading" && <Loading what={`${gene} structure and ${assay.short} data`} />}
      {data.status === "error" && <ErrorBox error={data.error} />}
      {data.status === "ready" && <ExplorerBody key={assayId} {...data.data} />}
    </div>
  );
}

function ExplorerBody({ a, s, pdb, sum }: { a: AssayData; s: StructureData; pdb: string; sum: Summary }) {
  const [mode, setMode] = useState<ColorMode>("disagreement");
  const [rep, setRep] = useState<Representation>("cartoon");
  const [selected, setSelected] = useState<number | null>(null);
  const [focusAlt, setFocusAlt] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const meta = ASSAYS.find((x) => x.id === a.assay)!;
  const A = sum.results.assays[a.assay];

  const resIdx = useMemo(() => new Map(a.residues.pos.map((p, i) => [p, i])), [a]);
  const structIdx = useMemo(() => new Map(s.pos.map((p, i) => [p, i])), [s]);
  const domains = useMemo(() => Array.from(new Set(s.domain.filter((d) => d !== "unannotated"))), [s]);

  const colors = useMemo(() => {
    const m = new Map<number, ResidueStyle>();
    s.pos.forEach((p, si) => {
      const i = resIdx.get(p);
      let color = MISSING, analysed = false;
      if (mode === "plddt") { color = plddtColor(s.plddt[si]); analysed = true; }
      else if (mode === "domain") {
        const d = s.domain[si];
        color = d === "unannotated" ? MISSING : DOMAIN_PALETTE[domains.indexOf(d) % DOMAIN_PALETTE.length];
        analysed = d !== "unannotated";
      } else if (i !== undefined) {
        const sc = SCALES[mode];
        const val = mode === "disagreement" ? a.residues.D[i] : mode === "signed" ? a.residues.S[i]
          : mode === "alphamissense" ? a.residues.Amed[i] : a.residues.rEmed[i];
        const needsIncluded = mode === "disagreement" || mode === "signed";
        if (!needsIncluded || a.residues.included[i]) {
          color = ramp(sc.ramp, (val - sc.min) / (sc.max - sc.min)); analysed = true;
        }
      }
      m.set(p, { color, analysed });
    });
    return m;
  }, [mode, a, s, resIdx, domains]);

  const label = (p: number) => {
    const si = structIdx.get(p);
    const i = resIdx.get(p);
    const aa = si !== undefined ? s.aa[si] : "?";
    const parts = [`${aa}${p}`];
    if (i !== undefined) parts.push(`D=${fmt(a.residues.D[i], 2)}`, `n=${a.residues.nVar[i]}`);
    else parts.push("not measured");
    if (si !== undefined) parts.push(`pLDDT ${fmt(s.plddt[si], 0)}`);
    return parts.join(" · ");
  };

  const select = (p: number, alt: string | null = null) => { setSelected(p); setFocusAlt(alt); setMsg(null); };

  const onSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = query.trim().toUpperCase().replace(/^P\./, "");
    const m = q.match(/^([A-Z])?(\d+)([A-Z])?$/);
    if (!m) { setMsg("Use a position (e.g. 130), residue (R130) or substitution (R130G)."); return; }
    const p = Number(m[2]);
    const si = structIdx.get(p);
    if (si === undefined) { setMsg(`Position ${p} is outside the ${s.gene} sequence (1–${s.pos.length}).`); return; }
    if (m[1] && s.aa[si] !== m[1]) { setMsg(`Reference residue at ${p} is ${s.aa[si]} (UniProt ${s.uniprot}), not ${m[1]}.`); return; }
    select(p, m[3] ?? null);
    if (!resIdx.has(p)) setMsg(`${s.aa[si]}${p} has no measurements in ${meta.short}.`);
    else if (m[3] && !variantsAt(a, p).some((v) => v.alt === m[3])) setMsg(`${s.aa[si]}${p}${m[3]} was not measured in this assay.`);
  };

  const scale = mode === "plddt" || mode === "domain" ? null : SCALES[mode];
  const counts = { analysed: [...colors.values()].filter((c) => c.analysed).length, total: s.pos.length };

  return (
    <div className="grid gap-4 xl:grid-cols-[260px_minmax(0,1fr)_380px]">
      {/* controls */}
      <div className="space-y-4">
        <Card title="Colour by">
          <div className="space-y-1" role="radiogroup" aria-label="Colouring">
            {MODES.map((m) => (
              <label key={m.id} className="flex cursor-pointer items-center gap-2 rounded px-1.5 py-1 text-[13px] hover:bg-ink-800">
                <input type="radio" name="mode" checked={mode === m.id} onChange={() => setMode(m.id)} className="accent-teal-500" />
                {m.label}
              </label>
            ))}
          </div>
        </Card>
        <Card title="Representation">
          <div className="grid grid-cols-3 gap-1">
            {(["cartoon", "surface", "spheres"] as Representation[]).map((r) => (
              <button key={r} onClick={() => setRep(r)} aria-pressed={rep === r}
                className={`rounded border px-2 py-1 text-xs capitalize ${rep === r ? "border-teal-500 text-ink-100" : "border-ink-700 text-ink-400"}`}>{r === "spheres" ? "Cα" : r}</button>
            ))}
          </div>
        </Card>
        <Card title="Find residue or variant">
          <form onSubmit={onSearch} className="flex gap-1.5">
            <label htmlFor="q" className="sr-only">Residue or variant</label>
            <input id="q" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="e.g. R130G or 130"
              className="w-full rounded border border-ink-600 bg-ink-950 px-2 py-1.5 font-mono text-sm text-ink-100 placeholder:text-ink-500 focus:border-teal-500 focus:outline-none" />
            <button className="rounded border border-teal-500/60 px-2.5 text-xs text-teal-400">Go</button>
          </form>
          {msg && <p className="mt-2 text-xs text-amber-300" role="status">{msg}</p>}
        </Card>
        <Card title="Legend">
          {scale ? (
            <div>
              <div className="text-xs text-ink-300">{scale.label}</div>
              <div className="mt-2 h-3 rounded" style={{ background: rampCss(scale.ramp) }} />
              <div className="mt-1 flex justify-between font-mono text-[11px] text-ink-400"><span>{scale.min}</span><span>{(scale.min + scale.max) / 2}</span><span>{scale.max}</span></div>
              <p className="mt-2 text-[11px] leading-snug text-ink-400">{scale.note}</p>
            </div>
          ) : mode === "plddt" ? (
            <ul className="space-y-1 text-xs">
              {[["#0053d6", "Very high (≥ 90)"], ["#65cbf3", "Confident (70–90)"], ["#ffdb13", "Low (50–70)"], ["#ff7d45", "Very low (< 50)"]].map(([c, l]) => (
                <li key={l} className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm" style={{ background: c }} />{l}</li>))}
            </ul>
          ) : (
            <ul className="space-y-1 text-xs">
              {domains.map((d, i) => <li key={d} className="flex items-center gap-2"><span className="h-3 w-3 rounded-sm" style={{ background: DOMAIN_PALETTE[i % DOMAIN_PALETTE.length] }} />{d}</li>)}
              {domains.length === 0 && <li className="text-ink-400">No UniProt Domain features.</li>}
            </ul>
          )}
          <div className="mt-3 flex items-center gap-2 border-t border-ink-700 pt-2 text-[11px] text-ink-400">
            <span className="h-3 w-3 rounded-sm" style={{ background: MISSING }} />
            {mode === "disagreement" || mode === "signed" ? "Not analysed (unmeasured, < 5 variants, or pLDDT < 70)" : mode === "plddt" ? "—" : mode === "domain" ? "Unannotated" : "Not measured in this assay"}
          </div>
          <div className="mt-1 text-[11px] text-ink-500">{counts.analysed} of {counts.total} residues coloured</div>
        </Card>
      </div>

      {/* viewer + profile */}
      <div className="space-y-4">
        <div className="h-[min(68vh,700px)]">
          <MolViewer pdb={pdb} colors={colors} fallbackColor={MISSING} representation={rep} selected={selected} onSelect={(p) => select(p)} hoverLabel={label} />
        </div>
        <div className="flex flex-wrap items-center gap-2 text-[11px] text-ink-400">
          <Badge tone="amber">Predicted structure</Badge> {sum.results.structures[s.gene].model} v{sum.results.structures[s.gene].version} (AlphaFold DB), not an experimental structure.
          Low-pLDDT regions and relative domain placement are uncertain.
          <Badge tone="teal">Experimental data</Badge> {meta.short}, ProteinGym v1.3.
        </div>
        <Profile a={a} selected={selected} onSelect={(p) => select(p)} />
      </div>

      {/* inspector */}
      <Inspector a={a} s={s} selected={selected} focusAlt={focusAlt} assayMeta={meta} doi={A.qc.doi as string} />
    </div>
  );
}

function variantsAt(a: AssayData, p: number) {
  const out: { alt: string; dms: number; am: number; amClass: string; rE: number; rA: number; D: number; S: number }[] = [];
  a.variants.pos.forEach((q, i) => {
    if (q === p) out.push({ alt: a.variants.alt[i], dms: a.variants.dms[i], am: a.variants.am[i], amClass: a.variants.amClass[i],
      rE: a.variants.rE[i], rA: a.variants.rA[i], D: a.variants.D[i], S: a.variants.S[i] });
  });
  return out.sort((x, y) => y.D - x.D);
}

function Profile({ a, selected, onSelect }: { a: AssayData; selected: number | null; onSelect: (p: number) => void }) {
  const { data, layout } = useMemo(() => {
    const inc = a.residues.pos.map((_, i) => a.residues.included[i]);
    const tr = (included: boolean): Plotly.Data => ({
      type: "scattergl", mode: "markers", name: included ? "primary spatial set" : "excluded (pLDDT < 70 or n < 5)",
      x: a.residues.pos.filter((_, i) => inc[i] === included), y: a.residues.D.filter((_, i) => inc[i] === included),
      marker: included ? { size: 5, color: "#a78bfa" } : { size: 5, color: "rgba(0,0,0,0)", line: { color: "#5b616b", width: 1 } },
      hovertemplate: "residue %{x}<br>median |r_A − r_E| = %{y:.3f}<extra></extra>",
    });
    const d: Plotly.Data[] = [tr(true), tr(false)];
    if (selected !== null) {
      const i = a.residues.pos.indexOf(selected);
      if (i >= 0) d.push({ type: "scatter", mode: "markers", name: "selected", x: [selected], y: [a.residues.D[i]], marker: { size: 13, color: "rgba(0,0,0,0)", line: { color: "#fbbf24", width: 2 } }, hoverinfo: "skip" });
    }
    const l: Partial<Plotly.Layout> = {
      xaxis: { title: { text: "UniProt residue position" } }, yaxis: { title: { text: "median |r_A − r_E|" }, range: [0, 0.85] },
      shapes: [{ type: "line", xref: "paper", x0: 0, x1: 1, y0: 1 / 3, y1: 1 / 3, line: { color: "#5b616b", dash: "dash", width: 1 } }],
      margin: { l: 56, r: 10, t: 10, b: 44 }, legend: { orientation: "h", y: 1.12, x: 0 },
    };
    return { data: d, layout: l };
  }, [a, selected]);
  return (
    <Card title="Residue disagreement profile (click a point to select it in 3D)">
      <Plot data={data} layout={layout} height={230} onClick={(pt) => onSelect(Number(pt.x))} ariaLabel="Residue-level disagreement along the sequence" filename={`${a.assay}_profile`} />
      <p className="text-[11px] text-ink-500">Dashed line: 1/3, the expected mean |rank difference| if the two scores were independent.</p>
    </Card>
  );
}

function Inspector({ a, s, selected, focusAlt, assayMeta, doi }: { a: AssayData; s: StructureData; selected: number | null; focusAlt: string | null;
  assayMeta: (typeof ASSAYS)[number]; doi: string }) {
  if (selected === null) {
    return <Card title="Variant inspector"><Empty>Select a residue in the structure, profile or search box to inspect measured substitutions.</Empty></Card>;
  }
  const si = s.pos.indexOf(selected);
  const i = a.residues.pos.indexOf(selected);
  const vars = i >= 0 ? variantsAt(a, selected) : [];
  const ref = s.aa[si];
  const exportCsv = () => {
    const rows = ["gene,uniprot,assay,variant,position,ref,alt,dms_score,experimental_rank_rE,alphamissense,am_class,am_rank_rA,abs_rank_disagreement_D,signed_S,plddt,domain"];
    vars.forEach((v) => rows.push([s.gene, s.uniprot, a.assay, `${ref}${selected}${v.alt}`, selected, ref, v.alt, v.dms, v.rE, v.am, v.amClass, v.rA, v.D, v.S, s.plddt[si], `"${s.domain[si]}"`].join(",")));
    downloadText(`${s.gene}_${ref}${selected}_${a.assay}.csv`, rows.join("\n"));
  };
  return (
    <Card title={<span>Residue <span className="font-mono text-amber-300">{ref}{selected}</span> · {s.gene}</span>}
      actions={vars.length > 0 && <button onClick={exportCsv} className="rounded border border-ink-600 px-2 py-0.5 text-[11px] text-ink-300 hover:border-teal-500">Export CSV</button>}>
      <dl className="grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs">
        <dt className="text-ink-400">UniProt position</dt><dd className="font-mono">{selected} ({s.uniprot})</dd>
        <dt className="text-ink-400">Domain (UniProt)</dt><dd>{s.domain[si]}</dd>
        <dt className="text-ink-400">pLDDT (predicted)</dt><dd className="font-mono">{fmt(s.plddt[si], 1)}</dd>
        <dt className="text-ink-400">Variants measured</dt><dd className="font-mono">{i >= 0 ? a.residues.nVar[i] : 0}</dd>
        <dt className="text-ink-400">Median |r_A − r_E|</dt><dd className="font-mono">{i >= 0 ? fmt(a.residues.D[i]) : "—"}</dd>
        <dt className="text-ink-400">Median r_A − r_E</dt><dd className="font-mono">{i >= 0 ? fmt(a.residues.S[i]) : "—"}</dd>
        <dt className="text-ink-400">In spatial analysis</dt><dd>{i >= 0 && a.residues.included[i] ? "yes (primary set)" : "no"}</dd>
      </dl>
      <div className="mt-3 text-[11px] text-ink-400">Assay: {assayMeta.short} — {assayMeta.readout}. DMS_score: higher = more functional (ProteinGym convention).</div>
      {vars.length === 0 ? <div className="mt-3"><Empty>No substitutions at this residue were measured in this assay.</Empty></div> : (
        <div className="mt-3 max-h-[380px] overflow-auto rounded border border-ink-700">
          <table className="w-full text-right font-mono text-[11.5px]">
            <thead className="sticky top-0 bg-ink-850 text-[10px] uppercase tracking-wider text-ink-400">
              <tr><th className="px-2 py-1.5 text-left">Variant</th><th className="px-2">DMS</th><th className="px-2">r_E</th><th className="px-2">AM</th><th className="px-2">r_A</th><th className="px-2">|Δr|</th></tr>
            </thead>
            <tbody>
              {vars.map((v) => (
                <tr key={v.alt} className={`border-t border-ink-800 ${focusAlt === v.alt ? "bg-amber-400/10 text-amber-200" : ""}`}>
                  <td className="px-2 py-1 text-left">{ref}{selected}{v.alt}</td>
                  <td className="px-2">{fmt(v.dms, 2)}</td><td className="px-2">{fmt(v.rE, 2)}</td>
                  <td className="px-2" title={`AlphaMissense class: ${v.amClass}`}>{fmt(v.am, 3)}</td><td className="px-2">{fmt(v.rA, 2)}</td>
                  <td className="px-2"><span className="mr-1.5 inline-block h-2.5 w-2.5 rounded-sm align-middle" style={{ background: ramp("disagreement", v.D / 0.4) }} aria-hidden="true" />{fmt(v.D, 2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <p className="mt-3 text-[11px] leading-snug text-ink-400">
        These values compare two research measurements. They are not a clinical classification of any variant and must not be used for diagnosis or risk estimation.
      </p>
      <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11px]">
        <a className="text-teal-400 underline-offset-2 hover:underline" href={`https://www.uniprot.org/uniprotkb/${s.uniprot}/entry`} target="_blank" rel="noreferrer">UniProt</a>
        <a className="text-teal-400 underline-offset-2 hover:underline" href={`https://alphafold.ebi.ac.uk/entry/${s.uniprot}`} target="_blank" rel="noreferrer">AlphaFold DB</a>
        <a className="text-teal-400 underline-offset-2 hover:underline" href={`https://doi.org/${doi}`} target="_blank" rel="noreferrer">Assay publication</a>
        <a className="text-teal-400 underline-offset-2 hover:underline" href="https://proteingym.org/" target="_blank" rel="noreferrer">ProteinGym</a>
        <a className="text-teal-400 underline-offset-2 hover:underline" href="https://doi.org/10.1126/science.adg7492" target="_blank" rel="noreferrer">AlphaMissense</a>
      </div>
    </Card>
  );
}
