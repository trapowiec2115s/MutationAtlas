// Colour scales. Disagreement uses viridis (perceptually uniform, CVD-safe); other sequential scales are single-hue,
// ordered by luminance (brighter = larger value on the dark surface).
// Missing / not analysed = neutral grey. pLDDT uses the AlphaFold DB convention bands.
export const MISSING = "#4a4f57";
export const GENE_COLOR = { BRCA1: "#338ced", PTEN: "#e76624", MSH2: "#00a888" } as const;

export type ColorMode = "disagreement" | "alphamissense" | "experimental" | "plddt" | "domain" | "signed";

type Stop = [number, string];
const RAMPS: Record<string, Stop[]> = {
  disagreement: [[0, "#440154"], [0.125, "#482878"], [0.25, "#3e4989"], [0.375, "#31688e"], [0.5, "#26828e"], [0.625, "#1f9e89"], [0.75, "#35b779"], [0.875, "#6ece58"], [1, "#fde725"]],  // viridis
  alphamissense: [[0, "#3b2a08"], [0.35, "#8a5a05"], [0.7, "#e0a00e"], [1, "#ffe7a3"]],
  experimental: [[0, "#06302b"], [0.35, "#0d6e62"], [0.7, "#20b8a3"], [1, "#b8f5ea"]],
  signed: [[0, "#1f6fd6"], [0.5, "#5a5f68"], [1, "#e2564f"]],
};

function hexToRgb(h: string) { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
function rgbToHex(r: number[]) { return "#" + r.map((v) => Math.round(v).toString(16).padStart(2, "0")).join(""); }

export function ramp(name: keyof typeof RAMPS, t: number): string {
  const stops = RAMPS[name];
  const x = Math.max(0, Math.min(1, t));
  for (let i = 1; i < stops.length; i++) {
    if (x <= stops[i][0]) {
      const [t0, c0] = stops[i - 1], [t1, c1] = stops[i];
      const f = (x - t0) / (t1 - t0);
      const a = hexToRgb(c0), b = hexToRgb(c1);
      return rgbToHex(a.map((v, k) => v + (b[k] - v) * f));
    }
  }
  return stops[stops.length - 1][1];
}
export const rampCss = (name: keyof typeof RAMPS) =>
  `linear-gradient(90deg, ${RAMPS[name].map(([t, c]) => `${c} ${t * 100}%`).join(", ")})`;

export function plddtColor(p: number | null | undefined) {
  if (p === null || p === undefined) return MISSING;
  if (p >= 90) return "#0053d6";
  if (p >= 70) return "#65cbf3";
  if (p >= 50) return "#ffdb13";
  return "#ff7d45";
}
export const DOMAIN_PALETTE = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#9887ef"];

export interface ScaleSpec { label: string; min: number; max: number; ramp: keyof typeof RAMPS; note: string }
export const SCALES: Record<Exclude<ColorMode, "plddt" | "domain">, ScaleSpec> = {
  disagreement: { label: "Median |r_A − r_E| per residue", min: 0, max: 0.4, ramp: "disagreement", note: "viridis; 0 = identical ranks; 1/3 ≈ expected under independence; values > 0.4 shown at 0.4" },
  alphamissense: { label: "Median AlphaMissense pathogenicity", min: 0, max: 1, ramp: "alphamissense", note: "model prediction (0–1)" },
  experimental: { label: "Median experimental damage percentile r_E", min: 0, max: 1, ramp: "experimental", note: "within-assay rank of −DMS_score; 1 = most damaging in this assay" },
  signed: { label: "Median signed disagreement r_A − r_E", min: -0.5, max: 0.5, ramp: "signed", note: "red: AM ranks more damaging than assay · blue: assay ranks more damaging than AM" },
};
