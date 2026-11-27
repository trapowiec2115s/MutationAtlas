"""Build the A0 portrait poster (Polish) as editable HTML from pipeline outputs.
Numbers are read from results/*.json at build time (no hand-typed values).
Render to PDF/PNG with:  node web/tools/render_poster.mjs
"""
from __future__ import annotations

import json
from pathlib import Path

import qrcode
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A = HERE / "assets"
REPO_URL = "https://github.com/trapowiec2115s/MutationAtlas"
APP_URL = "https://trapowiec2115s.github.io/MutationAtlas/"

r = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
ph = json.loads((ROOT / "results" / "posthoc.json").read_text(encoding="utf-8"))
ver = json.loads((ROOT / "results" / "verification.json").read_text(encoding="utf-8"))
S = r["assays"]
ID = {"BRCA1": "BRCA1_HUMAN_Findlay_2018", "PTEN": "PTEN_HUMAN_Mighell_2018", "MSH2": "MSH2_HUMAN_Jia_2020"}
SEC = "PTEN_HUMAN_Matreyek_2021"


def pl(x, d=3):
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def pp(x):
    return ("&lt;0,001" if x < 0.001 else pl(x, 4 if x < 0.01 else 3))


def qr(url, name):
    img = qrcode.make(url, box_size=20, border=2)
    img.save(A / name)


def crop(name):
    im = Image.open(A / f"structure_{name}.png").convert("RGB")
    bg = im.getpixel((10, 10))
    px = im.load()
    w, h = im.size
    xs, ys = [], []
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            p = px[x, y]
            if (max(p) - min(p)) > 45 and max(p) > 60 and 6 < x < w - 6 and 6 < y < h - 6:
                xs.append(x); ys.append(y)
    m = 60
    box = (max(0, min(xs) - m), max(0, min(ys) - m), min(w, max(xs) + m), min(h, max(ys) + m))
    im.crop(box).save(A / f"crop_{name}.png")


for g in ("BRCA1", "PTEN", "MSH2", "PTEN_plddt"):
    crop(g)
qr(REPO_URL, "qr_repo.png")
qr(APP_URL, "qr_app.png")


def lr(g):
    return S[ID[g]]["spatial_primary"]["long_range_circular_shift"]


def fg(g):
    return S[ID[g]]["spatial_primary"]["full_graph_exchangeability"]


rows = ""
for g in ("BRCA1", "PTEN", "MSH2"):
    a = S[ID[g]]
    G = a["global"]
    dec = "potwierdzona" if lr(g)["p_holm_H1"] < 0.05 else "niepotwierdzona"
    rows += (f"<tr><td class='g {g}'>{g}</td><td>{G['n_variants']:,}".replace(",", " ") +
             f"</td><td>{G['n_residues']}</td><td>{a['qc']['n_residues_primary_set']}</td>"
             f"<td>{pl(G['spearman_rho'])}<span class='ci'> [{pl(G['ci_low'])}; {pl(G['ci_high'])}]</span></td>"
             f"<td>{pl(fg(g)['I'])}<span class='ci'> p<sub>Holm</sub>={pp(fg(g)['p_holm_H2'])}</span></td>"
             f"<td><b>{pl(lr(g)['I'])}</b><span class='ci'> p<sub>Holm</sub>={pp(lr(g)['p_holm_H1'])}</span></td>"
             f"<td class='dec {dec[:3]}'>{dec}</td></tr>")
ph_ = {(x["assay"], x["adjustment"][:3]): x for x in ph["analyses"]}
adj = {g: ph_[(ID[g], "OLS")]["long_range_circular_shift"] for g in ("BRCA1", "PTEN", "MSH2")}
tot_var = sum(S[ID[g]]["global"]["n_variants"] for g in ID)
tot_res = sum(S[ID[g]]["global"]["n_residues"] for g in ID)
sec = S[SEC]
pten_dom = {d["domain"].split(" (")[0]: d for d in S[ID["PTEN"]]["domains"]["groups"]}
cor = {g: S[ID[g]]["exploratory_correlations"]["D_res_vs_plddt"]["rho"] for g in ID}

html = f"""<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><title>MutationAtlas — plakat BIO-GEN MED 2026</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
<style>
@page {{ size: 841mm 1189mm; margin: 0; }}
:root {{ --ink:#15171a; --ink2:#454b54; --muted:#6b7280; --line:#d9dce1; --teal:#0f8f80; --violet:#5b3fd1; --amber:#b7791f;
         --BRCA1:#257de0; --PTEN:#e0621f; --MSH2:#00957a; }}
* {{ box-sizing:border-box; }}
html,body {{ margin:0; }}
body {{ width:841mm; height:1189mm; font-family:Inter,system-ui,sans-serif; color:var(--ink); background:#fff; font-size:27pt; line-height:1.36; }}
.poster {{ width:100%; height:100%; display:flex; flex-direction:column; }}
header {{ background:#0c0d0f; color:#eceef1; padding:16mm 20mm 13mm; display:grid; grid-template-columns: 60mm 1fr 120mm; gap:14mm; align-items:center; }}
header img.logo {{ width:60mm; background:#fff; border-radius:4mm; padding:2mm; }}
h1 {{ font-size:54pt; line-height:1.12; margin:0 0 5mm; font-weight:800; letter-spacing:-0.5pt; }}
.authors {{ font-size:30pt; color:#d6d9de; }} .authors b {{ color:#fff; }}
.aff {{ font-size:21pt; color:#9aa1ab; margin-top:2mm; }}
.qrs {{ display:flex; gap:6mm; justify-content:flex-end; }}
.qr {{ text-align:center; font-size:15pt; color:#b4b9c1; }} .qr img {{ width:52mm; background:#fff; border-radius:2mm; display:block; margin-bottom:2mm; }}
.band {{ background:#eef7f5; border-bottom:1px solid var(--line); padding:8mm 20mm; font-size:27pt; display:flex; gap:12mm; align-items:center; }}
.band .q {{ font-weight:700; color:var(--teal); white-space:nowrap; }}
main {{ flex:1; display:grid; grid-template-columns: 1fr 1.18fr 1fr; gap:11mm; padding:11mm 20mm 6mm; min-height:0; }}
section {{ margin-bottom:8mm; }}
h2 {{ font-size:35pt; margin:0 0 3.5mm; padding-bottom:2mm; border-bottom:2.2pt solid var(--ink); font-weight:800; letter-spacing:-0.2pt; }}
h2 .n {{ color:var(--teal); margin-right:3mm; }}
p {{ margin:0 0 3.5mm; }} ul {{ margin:0 0 3mm; padding-left:7mm; }} li {{ margin-bottom:1.8mm; }}
.small {{ font-size:21pt; color:var(--ink2); line-height:1.35; }}
.cap {{ font-size:18pt; color:var(--ink2); line-height:1.32; margin-top:2mm; }}
img.fig {{ width:100%; display:block; border:1px solid var(--line); border-radius:2mm; }}
.formula {{ font-family:'JetBrains Mono',monospace; font-size:24pt; background:#f4f2fd; color:var(--violet); padding:3mm 5mm; border-radius:2mm; margin:2mm 0 3mm; }}
.struct {{ display:grid; grid-template-columns:repeat(3,1fr); gap:3mm; background:#0c0d0f; border-radius:3mm; padding:3mm; }}
.struct figure {{ margin:0; text-align:center; color:#d6d9de; font-size:18pt; }}
.struct img {{ width:100%; height:112mm; object-fit:contain; }}
.struct .g {{ font-weight:800; font-size:24pt; }}
.legend {{ display:flex; align-items:center; gap:4mm; font-size:18pt; color:#d6d9de; background:#0c0d0f; padding:0 4mm 3mm; border-radius:0 0 3mm 3mm; margin-top:-2mm; }}
.legend .bar {{ height:5mm; flex:1; background:linear-gradient(90deg,#440154,#482878,#3e4989,#31688e,#26828e,#1f9e89,#35b779,#6ece58,#fde725); border-radius:1mm; }}
.legend .na {{ width:7mm; height:5mm; background:#4a4f57; border-radius:1mm; display:inline-block; vertical-align:middle; }}
table {{ width:100%; border-collapse:collapse; font-size:20pt; }}
th {{ text-align:left; font-size:12.5pt; text-transform:uppercase; letter-spacing:.5pt; color:var(--muted); border-bottom:1.5pt solid var(--ink); padding:1.5mm 1.5mm; }}
td {{ border-bottom:1px solid var(--line); padding:2mm 1.5mm; font-variant-numeric: tabular-nums; }}
td.g {{ font-weight:800; }} td.BRCA1 {{ color:var(--BRCA1); }} td.PTEN {{ color:var(--PTEN); }} td.MSH2 {{ color:var(--MSH2); }}
.ci {{ display:block; font-size:15pt; color:var(--muted); }}
.dec {{ font-weight:700; }} .dec.pot {{ color:var(--teal); }} .dec.nie {{ color:#b42318; }}
.key {{ background:#0c0d0f; color:#eceef1; border-radius:3mm; padding:6mm 7mm; }}
.key h2 {{ color:#fff; border-color:#2dd4bf; }} .key h2 .n {{ color:#2dd4bf; }} .key li {{ margin-bottom:2.5mm; }} .key b {{ color:#5eead4; }}
/* */ .warn {{ border-left:3pt solid var(--amber); background:#fdf8ee; padding:3mm 5mm; font-size:16pt; }}
footer {{ padding:5mm 20mm 8mm; border-top:1px solid var(--line); font-size:15pt; color:var(--muted); display:grid; grid-template-columns:1.6fr 1fr; gap:10mm; line-height:1.3; }}
footer ol {{ margin:0; padding-left:6mm; }}
</style></head><body><div class="poster">
<header>
  <img class="logo" src="assets/bio_gen_med_logo.png" alt="Logotyp konferencji BIO-GEN MED">
  <div>
    <h1>Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2</h1>
    <div class="authors"><b>Tomasz Żurawski</b></div>
    <div class="aff">Politechnika Śląska, Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji · tomasz.zurawski161@gmail.com</div>
  </div>
  <div class="qrs">
    <div class="qr"><img src="assets/qr_app.png" alt="QR aplikacja">Aplikacja interaktywna</div>
    <div class="qr"><img src="assets/qr_repo.png" alt="QR repozytorium">Kod i dane (GitHub)</div>
  </div>
</header>
<div class="band"><span class="q">Pytanie badawcze</span><span>Czy miejsca, w których AlphaMissense „nie zgadza się” z eksperymentem, są rozmieszczone w strukturze białka losowo — czy tworzą przestrzenne skupiska niewyjaśnione samą bliskością w sekwencji?</span></div>
<main>
<div>
  <section><h2><span class="n">1</span>Wprowadzenie</h2>
    <p>AlphaMissense (Cheng i in., 2023) przewiduje patogenność wszystkich możliwych substytucji missense w proteomie człowieka. Eksperymenty głębokiego skanowania mutacyjnego (DMS) mierzą bezpośrednio wpływ tysięcy substytucji na wybraną funkcję białka.</p>
    <p>Zgodność predyktorów z DMS jest umiarkowana i zależy od kontekstu strukturalnego (Livesey i Marsh). Nie testowano jednak formalnie, czy <b>rozbieżności</b> są przestrzennie skupione w strukturze z kontrolą bliskości w sekwencji.</p>
  </section>
  <section><h2><span class="n">2</span>Cel</h2>
    <p>Sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS dla BRCA1, PTEN i MSH2 wykazują autokorelację przestrzenną <b>wykraczającą poza bliskość reszt w sekwencji</b>. Nie budujemy nowego predyktora.</p>
  </section>
  <section><h2><span class="n">3</span>Materiały i metody</h2>
    <ul>
      <li><b>Dane:</b> ProteinGym v1.3 — BRCA1 (Findlay 2018, edycja genomu, przeżywalność HAP1), PTEN (Mighell 2018, aktywność fosfatazy w drożdżach; wtórnie Matreyek 2021, obfitość), MSH2 (Jia 2021, oporność na 6-TG). AlphaMissense i modele AlphaFold DB v6; adnotacje UniProtKB.</li>
      <li><b>Walidacja:</b> sekwencje identyczne z UniProt, 0 niezgodności reszt referencyjnych, 0 duplikatów.</li>
      <li><b>Rozbieżność:</b> oba wyniki zorientowane „wyżej = bardziej szkodliwe”, zamienione na rangi centylowe r w obrębie testu:</li>
    </ul>
    <div class="formula">D = |r<sub>AM</sub> − r<sub>DMS</sub>| ; reszta: mediana D</div>
    <ul>
      <li><b>Struktura:</b> atomy Cα, reszty z pLDDT ≥ 70 i ≥ 5 wariantami; graf kontaktów Cα ≤ 10 Å.</li>
      <li><b>I Morana</b> — H2: pełny graf vs 9 999 permutacji; <b>H1 (główna):</b> graf dalekozasięgowy (|i−j| ≥ 5) vs wszystkie przesunięcia cykliczne profilu wzdłuż sekwencji (null zachowujący autokorelację sekwencyjną).</li>
      <li>Plan analizy zarejestrowany przed analizą; korekta Holma (H1, H2), BH dla analiz eksploracyjnych; ziarno 20261127; niezależna re-implementacja (esda/libpysal) — zgodność: {"tak" if ver["all_pass"] else "NIE"}.</li>
    </ul>
  </section>
  <section>
    <img class="fig" src="../../figures/fig8_inclusion_flow.png" alt="Ryc. 6">
    <div class="cap"><b>Ryc. 6.</b> Przepływ danych: od wierszy ProteinGym do zbioru analizowanego przestrzennie (wszystkie liczby z potoku analizy).</div>
  </section>
  <section><h2><span class="n">4</span>Zgodność globalna</h2>
    <img class="fig" src="../../figures/fig1_scatter_experimental_vs_alphamissense.png" alt="Ryc. 1">
    <div class="cap"><b>Ryc. 1.</b> Wynik DMS vs AlphaMissense (heksagony: liczba wariantów). ρ Spearmana z 95% CI z bootstrapu reszt (B = 2000). Łącznie {str(f'{tot_var:,}').replace(',', ' ')} wariantów z {str(f'{tot_res:,}').replace(',', ' ')} reszt (testy główne).</div>
  </section>
</div>
<div>
  <section><h2><span class="n">5</span>Rozbieżność w strukturze 3D</h2>
    <div class="struct">
      <figure><img src="assets/crop_BRCA1.png" alt="BRCA1"><div class="g" style="color:#5aa2f0">BRCA1</div>AF-P38398-F1</figure>
      <figure><img src="assets/crop_PTEN.png" alt="PTEN"><div class="g" style="color:#f0884f">PTEN</div>AF-P60484-F1</figure>
      <figure><img src="assets/crop_MSH2.png" alt="MSH2"><div class="g" style="color:#2dc5a5">MSH2</div>AF-P43246-F1</figure>
    </div>
    <div class="legend"><span>0</span><div class="bar"></div><span>≥ 0,4</span><span>mediana |r<sub>AM</sub> − r<sub>DMS</sub>|</span><span class="na"></span><span>nieanalizowane</span></div>
    <div class="cap"><b>Ryc. 2.</b> Mediana rozbieżności na resztę naniesiona na <b>przewidywane</b> struktury AlphaFold DB v6 (nie struktury eksperymentalne). Szare: brak pomiaru, &lt; 5 wariantów lub pLDDT &lt; 70. BRCA1: pokryte tylko domeny RING i BRCT (zakres SGE). Render: 3Dmol.js w aplikacji MutationAtlas.</div>
  </section>
  <section><h2><span class="n">6</span>Autokorelacja przestrzenna</h2>
    <img class="fig" src="../../figures/fig5_moran_null_distributions.png" alt="Ryc. 3">
    <div class="cap"><b>Ryc. 3.</b> Obserwowane I Morana (linia) na tle rozkładów zerowych (szare). Górny rząd: H2 (permutacje). Dolny rząd: H1 (przesunięcia cykliczne, graf dalekozasięgowy). Testy jednostronne; rozdzielczość p dla H1 = 1/n.</div>
  </section>
  <section><h2><span class="n">7</span>Profile rozbieżności wzdłuż sekwencji</h2>
    <img class="fig" src="../../figures/fig3_residue_disagreement_profiles.png" alt="Ryc. 5">
    <div class="cap"><b>Ryc. 5.</b> Mediana rozbieżności na resztę (słupki: zbiór główny; kółka: wykluczone), pLDDT (szare) i domeny UniProt (cieniowanie). Linia przerywana: 1/3 — wartość oczekiwana przy braku związku.</div>
  </section>
  <section><h2><span class="n">8</span>Wyniki — podsumowanie liczbowe</h2>
    <table><thead><tr><th>Białko</th><th>Warianty</th><th>Reszty</th><th>Analiza 3D</th><th>ρ Spearmana [95% CI]</th><th>I (H2)</th><th>I dalekozasięgowe (H1)</th><th>H1</th></tr></thead>
    <tbody>{rows}</tbody></table>
    <div class="cap">„Analiza 3D” = reszty w zbiorze głównym. p<sub>Holm</sub> po korekcie w obrębie rodziny H1 lub H2 (3 testy).</div>
  </section>
</div>
<div>
  <section class="key"><h2><span class="n">9</span>Kluczowe wyniki</h2>
    <ul>
      <li>Rozbieżność jest <b>przestrzennie skupiona ponad poziom wynikający z sekwencji</b> w PTEN (I = {pl(lr('PTEN')['I'])}; p<sub>Holm</sub> = {pp(lr('PTEN')['p_holm_H1'])}) i MSH2 (I = {pl(lr('MSH2')['I'])}; p<sub>Holm</sub> = {pp(lr('MSH2')['p_holm_H1'])}).</li>
      <li>W <b>BRCA1 brak</b> autokorelacji (I = {pl(lr('BRCA1')['I'])}; p<sub>Holm</sub> = {pp(lr('BRCA1')['p_holm_H1'])}) — wynik negatywny.</li>
      <li>Efekty PTEN/MSH2 stabilne dla progów 8–15 Å, pLDDT ≥ 90, różnych wykluczeń sekwencyjnych i filtra PAE (eksploracyjnie).</li>
      <li>Rozbieżność koreluje ujemnie z pLDDT (ρ = {pl(cor['BRCA1'],2)}; {pl(cor['PTEN'],2)}; {pl(cor['MSH2'],2)}). Po korekcie <i>post hoc</i> na pLDDT i stopień ukrycia reszt efekt maleje, ale pozostaje: PTEN I = {pl(adj['PTEN']['I'])} (p = {pp(adj['PTEN']['p_one_sided'])}), MSH2 I = {pl(adj['MSH2']['I'])} (p = {pp(adj['MSH2']['p_one_sided'])}).</li>
      <li>Wtórny test obfitości PTEN (Matreyek 2021): ρ = {pl(sec['global']['spearman_rho'])}, I dalekozasięgowe = {pl(sec['spatial_primary']['long_range_circular_shift']['I'])} (eksploracyjnie).</li>
    </ul>
  </section>
  <section><h2><span class="n">10</span>Analiza wrażliwości</h2>
    <img class="fig" src="../../figures/fig5b_sensitivity_forest.png" alt="Ryc. 4">
    <div class="cap"><b>Ryc. 4.</b> I Morana w konfiguracji głównej, analizach wrażliwości i korektach <i>post hoc</i> (pełne symbole: p &lt; 0,05 bez korekty). Wszystkie poza H1/H2 — eksploracyjne.</div>
  </section>
  <section>
    <img class="fig" src="../../figures/fig6_domain_comparison.png" alt="Ryc. 7">
    <div class="cap"><b>Ryc. 7.</b> Rozbieżność w domenach UniProt (eksploracyjnie; Kruskal–Wallis, ε²). MSH2 nie ma adnotacji domen w UniProtKB.</div>
  </section>
  <section><h2><span class="n">11</span>Dyskusja i ograniczenia</h2>
    <ul class="small">
      <li>Skupienie rozbieżności oznacza, że błędy rangowania nie są niezależne między sąsiadującymi w przestrzeni resztami; <b>nie wskazujemy mechanizmu</b>. W PTEN część efektu wiąże się z różnicą domen (C2: mediana {pl(pten_dom['C2 tensin-type']['median_D'])} vs fosfataza: {pl(pten_dom['Phosphatase tensin-type']['median_D'])}).</li>
      <li>Tylko 3 białka i 4 testy o różnych fenotypach i układach — brak uogólnienia na AlphaMissense.</li>
      <li>Struktury są przewidywane; regiony o niskim pLDDT wykluczono; położenie domen względem siebie jest niepewne.</li>
      <li>BRCA1: tylko warianty osiągalne pojedynczą zmianą nukleotydu (≤ ~7/resztę).</li>
      <li>Efekt funkcjonalny w teście ≠ patogenność kliniczna. Praca <b>nie ma zastosowania diagnostycznego</b>.</li>
    </ul>
  </section>
  <section><h2><span class="n">12</span>Wnioski</h2>
    <p>Rozbieżności między AlphaMissense a eksperymentem nie są rozmieszczone losowo w strukturze PTEN i MSH2, ale nie w BRCA1. Mapowanie przestrzenne rozbieżności może pomóc wskazać obszary, w których predykcje wymagają ostrożnej interpretacji i weryfikacji eksperymentalnej.</p>
  </section>
</div>
</main>
<footer>
  <ol>
    <li>Cheng J. i in. Science 2023;381:eadg7492. doi:10.1126/science.adg7492</li>
    <li>Findlay G.M. i in. Nature 2018;562:217–222. doi:10.1038/s41586-018-0461-z</li>
    <li>Mighell T.L. i in. Am J Hum Genet 2018;102:943–955. doi:10.1016/j.ajhg.2018.03.018</li>
    <li>Jia X. i in. Am J Hum Genet 2021;108:163–175. doi:10.1016/j.ajhg.2020.12.003</li>
    <li>Matreyek K.A. i in. Genome Med 2021;13:165. doi:10.1186/s13073-021-00984-x</li>
    <li>Notin P. i in. ProteinGym. NeurIPS 2023. doi:10.52202/075280-2810 · Varadi M. i in. NAR 2024;52:D368. doi:10.1093/nar/gkad1011 · Moran P.A.P. Biometrika 1950;37:17. doi:10.1093/biomet/37.1-2.17</li>
  </ol>
  <div><b>Deklaracja SI:</b> narzędzia generatywnej SI (Claude, Anthropic) wspierały przegląd literatury, pisanie kodu analitycznego, przygotowanie rycin i redakcję tekstu. Wszystkie wyniki pochodzą z rzeczywistych, publicznych danych; ryciny struktur to rendery modeli AlphaFold DB (nie obrazy generowane przez SI). Treść zweryfikował autor.<br>
  <b>Dane/licencje:</b> ProteinGym (MIT), AlphaMissense, AlphaFold DB i UniProt (CC BY 4.0). Kod: MIT.</div>
</footer>
</div></body></html>
"""
(HERE / "poster_A0.html").write_text(html, encoding="utf-8")
print("wrote", HERE / "poster_A0.html")
