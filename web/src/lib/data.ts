import { useEffect, useState } from "react";

export type Gene = "BRCA1" | "PTEN" | "MSH2";

export interface MoranTest {
  I: number; null: string; n_nodes: number; n_edges: number; n_isolates: number; mean_degree: number;
  null_mean: number; null_sd: number; z: number; p_one_sided: number; n_null: number;
  p_holm_H1?: number; p_holm_H2?: number; q_bh_exploratory?: number; q_bh_posthoc?: number;
}
export interface SpatialSuite {
  label?: string; config: Record<string, number | null>; n_residues: number; value: string; error?: string;
  full_graph_exchangeability?: MoranTest; long_range_exchangeability?: MoranTest;
  long_range_circular_shift?: MoranTest; sequence_only_k4?: MoranTest; long_range_block_permutation?: MoranTest;
}
export interface AssayResult {
  gene: Gene; role: "primary" | "secondary";
  qc: Record<string, number | string | boolean | Record<string, number>>;
  global: { spearman_rho: number; spearman_rho_manual: number; ci_low: number; ci_high: number; B: number;
    n_variants: number; n_residues: number; p_asymptotic_descriptive: number };
  disagreement: Record<string, number>;
  spatial_primary: SpatialSuite; spatial_sensitivity: SpatialSuite[];
  domains: { groups: { domain: string; n_residues: number; median_D: number; ci_low?: number; ci_high?: number; mean_n_var: number }[];
    kruskal_H?: number; p?: number; epsilon_squared?: number; q_bh_exploratory?: number; note?: string };
  exploratory_correlations: Record<string, { rho: number; p: number; n: number; q_bh_exploratory: number }>;
}
export interface Summary {
  results: { seed: number; n_perm: number; n_boot: number; assays: Record<string, AssayResult>;
    structures: Record<Gene, { model: string; version: number; created: string; mean_plddt: number;
      fraction_plddt_ge70: number; fraction_plddt_ge90: number; reference_length: number;
      domains: { type: string; description: string; start: number; end: number; evidence: string }[] }>;
    environment: Record<string, string>; exploratory_family_size: number };
  posthoc: { note: string; analyses: ({ assay: string; role: string; adjustment: string; n_residues: number;
    full_graph_exchangeability: MoranTest; long_range_circular_shift: MoranTest })[] };
  verification: { all_pass: boolean; checks: Record<string, unknown>[] };
  manifest: { generated_utc: string; files: { path: string; url: string; source: string; version: string;
    retrieved_utc: string; bytes: number; sha256: string; license: string; citation: string }[] };
}
export interface AssayData {
  assay: string; gene: Gene; role: string;
  variants: { ref: string; pos: number[]; alt: string; dms: number[]; am: number[]; amClass: string[];
    rE: number[]; rA: number[]; D: number[]; S: number[] };
  residues: { pos: number[]; nVar: number[]; D: number[]; S: number[]; Emed: number[]; rEmed: number[]; Amed: number[];
    plddt: (number | null)[]; domain: string[]; included: boolean[] };
  nulls: Record<string, number[]>;
}
export interface StructureData { gene: Gene; uniprot: string; pos: number[]; aa: string; plddt: number[]; domain: string[] }

export const ASSAYS: { id: string; gene: Gene; role: "primary" | "secondary"; short: string; readout: string }[] = [
  { id: "BRCA1_HUMAN_Findlay_2018", gene: "BRCA1", role: "primary", short: "Findlay 2018", readout: "Saturation genome editing · HAP1 cell fitness" },
  { id: "PTEN_HUMAN_Mighell_2018", gene: "PTEN", role: "primary", short: "Mighell 2018", readout: "Yeast lipid-phosphatase activity" },
  { id: "MSH2_HUMAN_Jia_2020", gene: "MSH2", role: "primary", short: "Jia 2021", readout: "6-thioguanine resistance (MMR function)" },
  { id: "PTEN_HUMAN_Matreyek_2021", gene: "PTEN", role: "secondary", short: "Matreyek 2021", readout: "VAMP-seq protein abundance" },
];
export const UNIPROT: Record<Gene, string> = { BRCA1: "P38398", PTEN: "P60484", MSH2: "P43246" };

const cache = new Map<string, Promise<unknown>>();
export function fetchJSON<T>(name: string): Promise<T> {
  if (!cache.has(name)) {
    const p = fetch(`${import.meta.env.BASE_URL}data/${name}`).then((r) => {
      if (!r.ok) throw new Error(`Failed to load data/${name} (HTTP ${r.status})`);
      return r.json();
    });
    p.catch(() => cache.delete(name));
    cache.set(name, p);
  }
  return cache.get(name) as Promise<T>;
}
export function fetchText(name: string): Promise<string> {
  if (!cache.has(name)) {
    const p = fetch(`${import.meta.env.BASE_URL}data/${name}`).then((r) => {
      if (!r.ok) throw new Error(`Failed to load data/${name} (HTTP ${r.status})`);
      return r.text();
    });
    p.catch(() => cache.delete(name));
    cache.set(name, p);
  }
  return cache.get(name) as Promise<string>;
}

export type Loadable<T> = { status: "loading" } | { status: "error"; error: string } | { status: "ready"; data: T };
export function useLoad<T>(loader: () => Promise<T>, deps: unknown[]): Loadable<T> {
  const [state, setState] = useState<Loadable<T>>({ status: "loading" });
  useEffect(() => {
    let alive = true;
    setState({ status: "loading" });
    loader().then((data) => alive && setState({ status: "ready", data }))
      .catch((e: unknown) => alive && setState({ status: "error", error: e instanceof Error ? e.message : String(e) }));
    return () => { alive = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  return state;
}

export const fmt = (x: number | null | undefined, d = 3) => (x === null || x === undefined || Number.isNaN(x) ? "—" : x.toFixed(d));
export const fmtP = (p: number | null | undefined) => {
  if (p === null || p === undefined || Number.isNaN(p)) return "—";
  if (p < 0.001) return p.toExponential(2);
  return p.toFixed(4);
};
export const fmtInt = (n: number | undefined) => (n === undefined ? "—" : n.toLocaleString("en-US"));
export const supported = (p?: number) => p !== undefined && p < 0.05;

export function downloadText(filename: string, text: string, mime = "text/csv") {
  const blob = new Blob([text], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = filename; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
