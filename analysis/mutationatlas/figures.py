"""Publication figures generated exclusively from pipeline outputs (results/*.json, data/processed/*.csv).
Exports PNG (300 dpi), SVG and PDF to figures/.  Captions: figures/captions.md."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import FancyBboxPatch

from .pipeline import ASSAYS, PROC, RES, ROOT

FIG = ROOT / "figures"
GENE_COLOR = {"BRCA1": "#257de0", "PTEN": "#f47230", "MSH2": "#00b894"}
MISSING = "#d9d9d9"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
SEQ = plt.get_cmap("viridis")  # perceptually uniform, CVD-safe; same scale as the web app
DIV = LinearSegmentedColormap.from_list("signed", ["#1757ac", "#84b9f3", "#efefef", "#f59a9a", "#b3201f"])
SOURCE = ("Data: ProteinGym v1.3 (Notin et al. 2023) DMS; AlphaMissense (Cheng et al. 2023) via AlphaFold DB; "
          "AlphaFold DB v6 predicted models; UniProtKB.")
LABEL = {"BRCA1_HUMAN_Findlay_2018": "BRCA1 · Findlay 2018 (SGE, cell fitness)",
         "PTEN_HUMAN_Mighell_2018": "PTEN · Mighell 2018 (lipid phosphatase activity)",
         "MSH2_HUMAN_Jia_2020": "MSH2 · Jia 2021 (6-TG resistance / MMR function)",
         "PTEN_HUMAN_Matreyek_2021": "PTEN · Matreyek 2021 (VAMP-seq abundance) [secondary]"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9.5, "axes.labelsize": 8.5,
    "axes.edgecolor": "#9a9a9a", "axes.linewidth": 0.6, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.labelcolor": TEXT, "text.color": TEXT, "axes.titleweight": "bold", "axes.grid": False,
    "grid.color": GRID, "grid.linewidth": 0.5, "legend.frameon": False, "svg.fonttype": "none",
    "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    fig.text(0.005, -0.035, SOURCE, fontsize=6.5, color=TEXT2, ha="left", va="top")
    for ext in ("png", "svg", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  wrote", name)


def load():
    r = json.loads((RES / "results.json").read_text(encoding="utf-8"))
    ph = json.loads((RES / "posthoc.json").read_text(encoding="utf-8"))
    nulls = dict(np.load(RES / "null_distributions.npz"))
    V = {a: pd.read_csv(PROC / f"{a}_variants.csv") for a, _, _ in ASSAYS}
    R = {a: pd.read_csv(PROC / f"{a}_residues.csv") for a, _, _ in ASSAYS}
    S = {g: pd.read_csv(PROC / f"{g}_structure.csv") for g in GENE_COLOR}
    return r, ph, nulls, V, R, S


def segments(pos, gap=30):
    pos = np.sort(np.unique(pos))
    cuts = np.where(np.diff(pos) > gap)[0]
    starts = np.r_[pos[0], pos[cuts + 1]]
    ends = np.r_[pos[cuts], pos[-1]]
    return list(zip(starts, ends))


# ------------------------------------------------------------------ Fig 1
def fig1(r, V):
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.9), constrained_layout=True)
    for ax, (a, g, role) in zip(axes, ASSAYS):
        v, G = V[a], r["assays"][a]["global"]
        hb = ax.hexbin(v.dms_score, v.A, gridsize=45, cmap=LinearSegmentedColormap.from_list(
            "h", ["#ffffff", GENE_COLOR[g]]), mincnt=1, bins="log", linewidths=0.1)
        ax.set_xlabel("DMS_score (higher = more functional)")
        ax.set_ylabel("AlphaMissense pathogenicity (0–1)")
        ax.set_title(LABEL[a], fontsize=8.3, loc="left")
        ax.text(0.98, 0.97, f"Spearman ρ(E, A) = {G['spearman_rho']:.3f}\n95% CI [{G['ci_low']:.3f}, {G['ci_high']:.3f}]\n"
                f"n = {G['n_variants']:,} variants / {G['n_residues']} residues",
                transform=ax.transAxes, ha="right", va="top", fontsize=7.3,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRID))
        ax.set_ylim(0, 1)
        cb = fig.colorbar(hb, ax=ax, shrink=0.8, pad=0.01)
        cb.set_label("variants per hexagon (log)", fontsize=7)
    fig.suptitle("Figure 1. Experimental functional scores vs AlphaMissense predictions "
                 "(E = −DMS_score; ρ is reported after aligning both scores to 'higher = more damaging'; "
                 "CI: residue-cluster bootstrap, B = 2,000)", fontsize=9, x=0.0, ha="left")
    save(fig, "fig1_scatter_experimental_vs_alphamissense")


# ------------------------------------------------------------------ Fig 2
AA_ORDER = list("AVILMFWYCGPSTNQHKRDE")


def fig2(V):
    fig = plt.figure(figsize=(16, 11))
    outer = fig.add_gridspec(len(ASSAYS), 1, hspace=0.75)
    for i, (a, g, role) in enumerate(ASSAYS):
        v = V[a]
        segs = segments(v.pos)
        widths = [e - s + 1 for s, e in segs]
        inner = outer[i].subgridspec(1, len(segs), width_ratios=widths, wspace=0.04)
        for j, (s, e) in enumerate(segs):
            ax = fig.add_subplot(inner[j])
            sub = v[(v.pos >= s) & (v.pos <= e)]
            M = np.full((20, e - s + 1), np.nan)
            for _, row in sub.iterrows():
                M[AA_ORDER.index(row.alt), row.pos - s] = row.D
            ax.set_facecolor(MISSING)
            im = ax.imshow(M, aspect="auto", cmap=SEQ, vmin=0, vmax=1, interpolation="nearest",
                           extent=(s - 0.5, e + 0.5, 19.5, -0.5))
            ax.set_yticks(range(20)); ax.set_yticklabels(AA_ORDER if j == 0 else [], fontsize=5.5)
            ax.tick_params(axis="x", labelsize=6.5)
            if j == 0:
                ax.set_ylabel("substituted aa", fontsize=7)
                ax.set_title(f"{LABEL[a]} — n = {len(v):,} variants; grey = not measured / not SNV-accessible",
                             loc="left", fontsize=8.3)
        ax.set_xlabel("UniProt residue position" + ("  (axis broken between covered segments)" if len(segs) > 1 else ""),
                      fontsize=7)
    cax = fig.add_axes([0.92, 0.35, 0.008, 0.3])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("|r_A − r_E|  (absolute within-assay percentile-rank disagreement)", fontsize=7.5)
    fig.suptitle("Figure 2. Variant-level rank disagreement between AlphaMissense and experiment", x=0.12, ha="left",
                 y=0.93, fontsize=10)
    save(fig, "fig2_variant_disagreement_heatmaps")


# ------------------------------------------------------------------ Fig 3 & 7
def domain_bars(ax, struct, s, e):
    doms = struct[(struct.pos >= s) & (struct.pos <= e)]
    for name, grp in doms.groupby("domain"):
        if name == "unannotated":
            continue
        ax.axvspan(grp.pos.min() - 0.5, grp.pos.max() + 0.5, color="#f2a600", alpha=0.10, lw=0)
        ax.text((grp.pos.min() + grp.pos.max()) / 2, 1.0, name.split(" (")[0], ha="center", va="bottom",
                fontsize=6.3, color=TEXT2, transform=ax.get_xaxis_transform())


def fig3(r, R, S):
    fig = plt.figure(figsize=(16, 12))
    outer = fig.add_gridspec(len(ASSAYS), 1, hspace=0.65)
    for i, (a, g, role) in enumerate(ASSAYS):
        res, st_ = R[a], S[g]
        segs = segments(res.pos)
        inner = outer[i].subgridspec(2, len(segs), height_ratios=[3, 1], width_ratios=[e - s + 1 for s, e in segs],
                                     hspace=0.08, wspace=0.04)
        for j, (s, e) in enumerate(segs):
            ax = fig.add_subplot(inner[0, j]); ax2 = fig.add_subplot(inner[1, j], sharex=ax)
            sub = res[(res.pos >= s) & (res.pos <= e)]
            inc = sub[sub.included_primary]; exc = sub[~sub.included_primary]
            ax.vlines(inc.pos, 0, inc.D_res, color=GENE_COLOR[g], lw=0.9)
            ax.scatter(exc.pos, exc.D_res, s=5, facecolor="white", edgecolor="#8c8c8c", lw=0.5, zorder=3,
                       label="excluded (pLDDT < 70 or n_var < 5)")
            ax.axhline(1 / 3, color=TEXT2, lw=0.6, ls="--")
            ax.set_ylim(0, 0.85); ax.set_xlim(s - 0.5, e + 0.5)
            domain_bars(ax, st_, s, e)
            ss = st_[(st_.pos >= s) & (st_.pos <= e)]
            ax2.fill_between(ss.pos, ss.plddt, color="#9c9c9c", lw=0, alpha=0.5, step="mid")
            ax2.axhline(70, color=TEXT2, lw=0.5, ls=":")
            ax2.set_ylim(0, 100)
            ax.tick_params(labelbottom=False)
            if j == 0:
                ax.set_ylabel("median |rank diff.|\nper residue", fontsize=7)
                ax2.set_ylabel("pLDDT", fontsize=7)
                inc_n = int(res.included_primary.sum())
                ax.set_title(f"{LABEL[a]} — {len(res)} residues measured; {inc_n} in primary spatial set "
                             f"(solid stems); dashed line = 1/3 (expected under independence)", loc="left", fontsize=8.1)
                if i == 0:
                    ax.legend(loc="upper right", fontsize=6.5)
            else:
                ax.tick_params(labelleft=False); ax2.tick_params(labelleft=False)
        ax2.set_xlabel("UniProt residue position", fontsize=7)
    fig.suptitle("Figure 3. Residue-level disagreement profiles with AlphaFold DB confidence (pLDDT) and UniProt domains "
                 "(shaded)", x=0.12, ha="left", y=0.93, fontsize=10)
    save(fig, "fig3_residue_disagreement_profiles")


# ------------------------------------------------------------------ Fig 4 (3D CA trace)
def fig4(R, S):
    fig = plt.figure(figsize=(16, 4.8))
    for k, (a, g, role) in enumerate(ASSAYS):
        ax = fig.add_subplot(1, 4, k + 1, projection="3d")
        st_ = S[g].copy()
        res = R[a].set_index("pos")
        if g == "BRCA1":  # show only the structured, assay-covered regions to keep the trace legible
            st_ = st_[st_.pos.isin(res.index) | (st_.plddt >= 70)]
        xyz = st_[["x", "y", "z"]].to_numpy()
        xyz = xyz - xyz.mean(0)
        # backbone trace in grey (only between consecutive residues)
        cons = np.diff(st_.pos.to_numpy()) == 1
        for i in np.where(cons)[0]:
            ax.plot(*xyz[i:i + 2].T, color="#cfcfcf", lw=0.6, zorder=1)
        inc = st_.pos.map(lambda p: bool(res.included_primary.get(p, False))).to_numpy()
        vals = st_.pos.map(res.D_res).to_numpy()
        ax.scatter(*xyz[~inc].T, s=4, c=MISSING, depthshade=False, label="not analysed")
        sc = ax.scatter(*xyz[inc].T, s=11, c=vals[inc], cmap=SEQ, vmin=0, vmax=0.4, depthshade=False,
                        edgecolor="none")
        ax.set_title(LABEL[a].replace(" (", "\n("), fontsize=7.8)
        ax.set_axis_off()
        ax.view_init(elev=20, azim=35)
    cax = fig.add_axes([0.93, 0.25, 0.008, 0.5])
    cb = fig.colorbar(sc, cax=cax); cb.set_label("median |rank diff.| per residue (viridis; values > 0.4 shown at 0.4)", fontsize=7)
    fig.suptitle("Figure 4. Disagreement mapped on AlphaFold DB v6 predicted structures (Cα trace; grey = not in "
                 "primary set: pLDDT < 70, < 5 variants, or unmeasured). Predicted, not experimental, structures.",
                 x=0.02, ha="left", fontsize=9)
    save(fig, "fig4_structure_disagreement_maps")


# ------------------------------------------------------------------ Fig 5
def fig5(r, ph, nulls):
    prim = [x for x in ASSAYS]
    fig, axes = plt.subplots(2, 4, figsize=(16, 7.4), constrained_layout=True)
    for k, (a, g, role) in enumerate(prim):
        sp = r["assays"][a]["spatial_primary"]
        for row, key, title in [(0, "full_graph_exchangeability", "H2: full 10 Å graph vs exchangeability null (9,999 perm.)"),
                                (1, "long_range_circular_shift", "H1: long-range graph (|i−j| ≥ 5) vs circular-shift null")]:
            ax = axes[row, k]
            nd = nulls[f"{a}|{key}"]; o = sp[key]
            ax.hist(nd, bins=50, color="#bdbdbd", edgecolor="white", lw=0.3)
            ax.axvline(o["I"], color=GENE_COLOR[g], lw=2)
            padj = o.get("p_holm_H1", o.get("p_holm_H2"))
            ptxt = (f"Holm-adj. p = {padj:.4g}" if padj is not None and role == "primary"
                    else f"BH q = {o.get('q_bh_exploratory', float('nan')):.4g} (exploratory)")
            ax.text(0.98, 0.96, f"observed I = {o['I']:.3f}\nz = {o['z']:.2f}\np = {o['p_one_sided']:.4g}\n{ptxt}\n"
                    f"n = {o['n_nodes']} residues, {o['n_edges']} edges", transform=ax.transAxes, ha="right", va="top",
                    fontsize=7, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GRID))
            ax.set_xlabel("Moran's I of residue median disagreement")
            ax.set_ylabel("null count")
            ax.set_title((LABEL[a] + "\n" + title), fontsize=7.4, loc="left")
    fig.suptitle("Figure 5. Spatial autocorrelation of residue-level disagreement: observed Moran's I (coloured line) "
                 "vs null distributions (grey). One-sided tests. p-value resolution of the circular-shift null is 1/n.",
                 x=0.0, ha="left", fontsize=9)
    save(fig, "fig5_moran_null_distributions")

    # 5b sensitivity forest
    fig, axes = plt.subplots(1, 4, figsize=(16, 5.2), sharey=True, constrained_layout=True)
    for ax, (a, g, role) in zip(axes, ASSAYS):
        A = r["assays"][a]
        rows = [("PRIMARY (10 Å, k=4, pLDDT≥70, n≥5)", A["spatial_primary"])] + [(s["label"], s) for s in A["spatial_sensitivity"]]
        for ad in ph["analyses"]:
            if ad["assay"] == a:
                rows.append(("POST HOC: " + ("adj. pLDDT+burial" if "OLS" in ad["adjustment"] else "domain-centred"), ad))
        for y, (lab, s) in enumerate(rows):
            for key, mk, off in [("full_graph_exchangeability", "o", -0.15), ("long_range_circular_shift", "s", 0.15)]:
                if key not in s:
                    ax.text(0, y, "not testable", fontsize=6.5, color=TEXT2, va="center")
                    continue
                o = s[key]
                sig = o["p_one_sided"] < 0.05
                ax.plot(o["I"], y + off, mk, ms=6, mfc=GENE_COLOR[g] if sig else "white", mec=GENE_COLOR[g], mew=1.2)
        ax.axvline(0, color=TEXT2, lw=0.6)
        ax.set_yticks(range(len(rows))); ax.set_yticklabels([x[0] for x in rows], fontsize=7)
        ax.invert_yaxis(); ax.set_xlabel("Moran's I"); ax.set_title(LABEL[a], fontsize=7.6, loc="left")
        ax.grid(axis="x")
    axes[0].plot([], [], "o", mfc="k", mec="k", label="full graph, exchangeability null")
    axes[0].plot([], [], "s", mfc="k", mec="k", label="long-range graph, circular-shift null")
    axes[0].plot([], [], "o", mfc="white", mec="k", label="open marker: unadjusted one-sided p ≥ 0.05")
    axes[0].legend(loc="lower left", fontsize=6.5, bbox_to_anchor=(0, -0.32))
    fig.suptitle("Figure 5b. Sensitivity of Moran's I to distance threshold, confidence filter, coverage, sequence "
                 "exclusion, PAE filter, signed disagreement, and post-hoc adjustments", x=0, ha="left", fontsize=9)
    save(fig, "fig5b_sensitivity_forest")


# ------------------------------------------------------------------ Fig 6
def fig6(r, R):
    fig, axes = plt.subplots(1, 4, figsize=(16, 4.4), constrained_layout=True)
    rng = np.random.default_rng(0)
    for ax, (a, g, role) in zip(axes, ASSAYS):
        res = R[a][R[a].included_primary]
        dm = r["assays"][a]["domains"]
        groups = [d["domain"] for d in sorted(dm["groups"], key=lambda d: -d["n_residues"])]
        for x, gname in enumerate(groups):
            v = res.loc[res.domain == gname, "D_res"].to_numpy()
            ax.scatter(x + rng.uniform(-0.18, 0.18, len(v)), v, s=6, color=GENE_COLOR[g], alpha=0.55, lw=0)
            gd = next(d for d in dm["groups"] if d["domain"] == gname)
            ax.hlines(gd["median_D"], x - 0.3, x + 0.3, color=TEXT, lw=1.6)
            if "ci_low" in gd:
                ax.vlines(x + 0.33, gd["ci_low"], gd["ci_high"], color=TEXT, lw=1)
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([f"{x.split(' (')[0]}\n({x.split(' (')[1][:-1] if ' (' in x else '—'})\nn={len(res[res.domain == x])}"
                            for x in groups], fontsize=6.5)
        ax.set_ylabel("median |rank diff.| per residue")
        t = (f"Kruskal–Wallis H = {dm['kruskal_H']:.2f}, p = {dm['p']:.3g}, ε² = {dm['epsilon_squared']:.3f}, "
             f"BH q = {dm['q_bh_exploratory']:.3g}" if "p" in dm else dm.get("note", ""))
        ax.set_title(LABEL[a] + "\n" + t, fontsize=7.2, loc="left")
    fig.suptitle("Figure 6. Domain-level disagreement (UniProtKB annotations; primary residue set; bar = median, "
                 "whisker = residue-bootstrap 95% CI; EXPLORATORY). MSH2 has no UniProt Domain features.",
                 x=0, ha="left", fontsize=9)
    save(fig, "fig6_domain_comparison")


def fig7(r, R, S):
    fig, axes = plt.subplots(2, 4, figsize=(16, 7), constrained_layout=True)
    for k, (a, g, role) in enumerate(ASSAYS):
        res = R[a]
        ax = axes[0, k]
        ok = res.plddt.notna()
        ax.scatter(res.plddt[ok], res.D_res[ok], s=np.clip(res.n_var[ok], 1, 19) * 1.2, c=GENE_COLOR[g], alpha=0.45, lw=0)
        ax.axvline(70, color=TEXT2, ls=":", lw=0.7); ax.axvline(90, color=TEXT2, ls=":", lw=0.7)
        c = r["assays"][a]["exploratory_correlations"]["D_res_vs_plddt"]
        ax.set_title(f"{LABEL[a]}\nSpearman ρ = {c['rho']:.3f}, BH q = {c['q_bh_exploratory']:.2g}, n = {c['n']} "
                     f"(residues with ≥5 variants)", fontsize=7.2, loc="left")
        ax.set_xlabel("AlphaFold pLDDT"); ax.set_ylabel("median |rank diff.| (marker size ∝ n variants)")
        ax = axes[1, k]
        ax.hist(res.n_var, bins=np.arange(0.5, 20.5, 1), color=GENE_COLOR[g], edgecolor="white")
        ax.axvline(4.5, color=TEXT2, ls="--", lw=0.7)
        L = S[g].pos.max()
        ax.set_title(f"Coverage: {len(res)} of {L} residues measured ({100*len(res)/L:.1f}%); "
                     f"{int((res.n_var >= 5).sum())} with ≥5 variants", fontsize=7.2, loc="left")
        ax.set_xlabel("variants measured per residue"); ax.set_ylabel("residues")
    fig.suptitle("Figure 7. Structural confidence and experimental coverage (dotted: pLDDT 70/90 thresholds; dashed: "
                 "primary coverage threshold n ≥ 5)", x=0, ha="left", fontsize=9)
    save(fig, "fig7_confidence_and_coverage")


def fig8(r):
    fig, ax = plt.subplots(figsize=(15, 5.2))
    ax.set_axis_off(); ax.set_xlim(0, 4); ax.set_ylim(0, 7)
    steps = [("ProteinGym rows (single substitutions)", "n_input_rows", None),
             ("Excluded: parse / stop / synonymous / ref. mismatch / missing", "n_excluded", None),
             ("Unique missense matched to AlphaMissense", "n_matched", "n_residues_matched"),
             ("Residues with ≥5 variants", None, "n_residues_nvar_ge5"),
             ("Primary spatial set:\n≥5 variants and pLDDT ≥ 70", "n_variants_primary_set", "n_residues_primary_set")]
    for k, (a, g, role) in enumerate(ASSAYS):
        q = r["assays"][a]["qc"]
        ax.text(k + 0.5, 6.75, LABEL[a].replace(" (", "\n("), ha="center", va="center", fontsize=7.6, weight="bold",
                color=GENE_COLOR[g] if g != "MSH2" else "#00866b")
        for i, (lab, kv, kr) in enumerate(steps):
            y = 5.6 - i * 1.15
            txt = lab + "\n" + (f"{q[kv]:,} variants" if kv else "") + (" · " if kv and kr else "") + (f"{q[kr]:,} residues" if kr else "")
            if i == 1:
                txt = lab.split(":")[0] + f": {q['n_excluded']:,}" + (" (" + ", ".join(f"{k2}: {v}" for k2, v in q["excluded_by_reason"].items()) + ")" if q["excluded_by_reason"] else "")
                txt += f"\nduplicates collapsed: {q['n_duplicate_rows_collapsed']}; unmatched to AM: {q['n_unmatched_to_alphamissense']}"
            box = FancyBboxPatch((k + 0.06, y - 0.42), 0.88, 0.84, boxstyle="round,pad=0.01,rounding_size=0.04",
                                 fc="#f7f7f7" if i != 1 else "#fff4f0", ec="#bdbdbd", lw=0.6)
            ax.add_patch(box)
            ax.text(k + 0.5, y, txt, ha="center", va="center", fontsize=6.6)
            if i < len(steps) - 1:
                ax.annotate("", (k + 0.5, y - 0.73), (k + 0.5, y - 0.43), arrowprops=dict(arrowstyle="->", color=TEXT2, lw=0.7))
    ax.set_title("Figure 8. Data filtering and inclusion flow per assay (all counts generated by the pipeline)",
                 loc="left", fontsize=9.5)
    save(fig, "fig8_inclusion_flow")


def main():
    r, ph, nulls, V, R, S = load()
    fig1(r, V); fig2(V); fig3(r, R, S); fig4(R, S); fig5(r, ph, nulls); fig6(r, R); fig7(r, R, S); fig8(r)


if __name__ == "__main__":
    main()
