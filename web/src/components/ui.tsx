import { useEffect, useRef, type ReactNode } from "react";
import Plotly from "plotly.js-dist-min";

export function Loading({ what = "data" }: { what?: string }) {
  return (
    <div role="status" className="flex items-center gap-3 p-6 text-sm text-ink-300">
      <span className="h-4 w-4 animate-spin rounded-full border-2 border-ink-600 border-t-teal-400" />
      Loading {what}…
    </div>
  );
}
export function ErrorBox({ error }: { error: string }) {
  return (
    <div role="alert" className="m-4 rounded-md border border-red-500/40 bg-red-950/30 p-4 text-sm text-red-200">
      <strong className="font-semibold">Could not load data.</strong> {error}
      <div className="mt-1 text-red-300/80">No values are shown in place of missing data.</div>
    </div>
  );
}
export function Empty({ children }: { children: ReactNode }) {
  return <div className="rounded-md border border-dashed border-ink-600 p-4 text-sm text-ink-400">{children}</div>;
}

export function Card({ title, children, className = "", actions }: { title?: ReactNode; children: ReactNode; className?: string; actions?: ReactNode }) {
  return (
    <section className={`rounded-lg border border-ink-700 bg-ink-900 ${className}`}>
      {title && (
        <header className="flex items-center justify-between gap-2 border-b border-ink-700 px-4 py-2.5">
          <h3 className="text-[13px] font-semibold tracking-wide text-ink-100">{title}</h3>
          {actions}
        </header>
      )}
      <div className="p-4">{children}</div>
    </section>
  );
}

export function Stat({ label, value, sub, accent = "text-ink-100" }: { label: string; value: ReactNode; sub?: ReactNode; accent?: string }) {
  return (
    <div className="rounded-lg border border-ink-700 bg-ink-900 px-4 py-3">
      <div className="text-[11px] uppercase tracking-wider text-ink-400">{label}</div>
      <div className={`mt-1 font-mono text-2xl font-medium ${accent}`}>{value}</div>
      {sub && <div className="mt-1 text-xs text-ink-400">{sub}</div>}
    </div>
  );
}

export function Badge({ children, tone = "neutral" }: { children: ReactNode; tone?: "neutral" | "teal" | "violet" | "amber" | "red" }) {
  const t = {
    neutral: "border-ink-600 text-ink-300", teal: "border-teal-500/50 text-teal-400",
    violet: "border-violet-400/50 text-violet-300", amber: "border-amber-400/50 text-amber-300", red: "border-red-400/50 text-red-300",
  }[tone];
  return <span className={`inline-flex items-center rounded border px-1.5 py-0.5 text-[11px] font-medium ${t}`}>{children}</span>;
}

export const PLOT_LAYOUT: Partial<Plotly.Layout> = {
  paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
  font: { family: "Inter, system-ui, sans-serif", size: 11, color: "#b4b9c1" },
  margin: { l: 56, r: 16, t: 28, b: 48 },
  xaxis: { gridcolor: "#23272d", zerolinecolor: "#3a3f47", linecolor: "#3a3f47" },
  yaxis: { gridcolor: "#23272d", zerolinecolor: "#3a3f47", linecolor: "#3a3f47" },
  hoverlabel: { bgcolor: "#121417", bordercolor: "#3a3f47", font: { family: "JetBrains Mono, monospace", size: 11, color: "#eceef1" } },
  legend: { orientation: "h", y: -0.2 },
};

export function Plot({ data, layout, height = 320, onClick, filename = "mutationatlas_plot", ariaLabel }: {
  data: Plotly.Data[]; layout?: Partial<Plotly.Layout>; height?: number;
  onClick?: (pt: Plotly.PlotDatum) => void; filename?: string; ariaLabel: string;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const clickRef = useRef(onClick);
  clickRef.current = onClick;
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const merged = {
      ...PLOT_LAYOUT, ...layout, height,
      xaxis: { ...PLOT_LAYOUT.xaxis, ...(layout?.xaxis ?? {}) },
      yaxis: { ...PLOT_LAYOUT.yaxis, ...(layout?.yaxis ?? {}) },
    } as Partial<Plotly.Layout>;
    Plotly.react(el, data, merged, {
      responsive: true, displaylogo: false,
      toImageButtonOptions: { format: "png", filename, scale: 3 },
      modeBarButtonsToRemove: ["lasso2d", "select2d"],
    });
    const handler = (ev: Plotly.PlotMouseEvent) => { if (clickRef.current && ev.points[0]) clickRef.current(ev.points[0]); };
    (el as unknown as Plotly.PlotlyHTMLElement).on("plotly_click", handler);
    return () => { (el as unknown as Plotly.PlotlyHTMLElement).removeAllListeners?.("plotly_click"); };
  }, [data, layout, height, filename]);
  useEffect(() => {
    const el = ref.current;
    return () => { if (el) Plotly.purge(el); };
  }, []);
  return <div ref={ref} role="img" aria-label={ariaLabel} className="w-full" />;
}

export function SectionTitle({ kicker, title, children }: { kicker?: string; title: string; children?: ReactNode }) {
  return (
    <div className="mb-5">
      {kicker && <div className="text-[11px] font-semibold uppercase tracking-[0.18em] text-teal-400">{kicker}</div>}
      <h2 className="mt-1 text-2xl font-semibold text-ink-100">{title}</h2>
      {children && <div className="mt-2 max-w-3xl text-sm leading-relaxed text-ink-300">{children}</div>}
    </div>
  );
}
