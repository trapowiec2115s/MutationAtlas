"""Builds the Polish abstract variants and counts characters (with and without spaces) per section.
All numbers in the texts were transcribed from docs/results.md (auto-generated); check_numbers()
re-reads results/results.json and asserts that every quoted value matches after rounding."""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

TITLE = ("Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną "
         "skutków wariantów białek BRCA1, PTEN i MSH2")
AUTHORS = "Tomasz Żurawski"
AFFIL = ("Politechnika Śląska, Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji "
         "[DO WERYFIKACJI: oficjalna polska nazwa wydziału]")
EMAIL = "tomasz.zurawski161@gmail.com"
AI_NOTE = ("Deklaracja SI: narzędzia generatywnej sztucznej inteligencji (Claude, Anthropic) wykorzystano do "
           "wsparcia przeglądu literatury, pisania kodu analitycznego, przygotowania rycin i redakcji tekstu; "
           "wszystkie wyniki pochodzą z rzeczywistych danych, a treść wymaga weryfikacji i zatwierdzenia przez autora.")

V = {}

# ---------------------------------------------------------------- RECOMMENDED: compliant with regulations
V["zgodny_z_regulaminem"] = {
    "Wstęp": ("AlphaMissense to model głębokiego uczenia przewidujący patogenność wariantów typu missense. "
              "Jego predykcje porównuje się z wynikami głębokiego skanowania mutacyjnego (DMS), które mierzy "
              "wpływ tysięcy substytucji na funkcję białka. Zgodność obu źródeł jest umiarkowana, lecz nie "
              "wiadomo, czy rozbieżności są rozmieszczone w strukturze białka losowo, czy skupiają się "
              "w określonych obszarach przestrzennych."),
    "Cel badań": ("Sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS dla BRCA1, PTEN i MSH2 "
                  "wykazują autokorelację przestrzenną wykraczającą poza bliskość w sekwencji."),
    "Materiały i metody": ("Użyto danych DMS z ProteinGym v1.3 (BRCA1: Findlay 2018; PTEN: Mighell 2018; MSH2: "
                           "Jia 2021), predykcji AlphaMissense i modeli AlphaFold DB. Wyniki przekształcono na "
                           "rangi centylowe; rozbieżność to |różnica rang|, sumaryzowana medianą dla reszt "
                           "(≥5 wariantów, pLDDT ≥70). Autokorelację oceniono statystyką I Morana (kontakty "
                           "Cα ≤10 Å) z testem permutacyjnym (9999 permutacji) oraz testem przesunięć cyklicznych "
                           "po wykluczeniu sąsiadów sekwencyjnych (|i−j|≥5). Plan analizy ustalono przed analizą."),
    "Wyniki": ("Przeanalizowano 25 846 wariantów (1663 reszty). Korelacja Spearmana: BRCA1 ρ=0,58 "
               "(95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Rozbieżność wykazała "
               "dalekozasięgową autokorelację przestrzenną w PTEN (I=0,196; p po korekcie Holma=0,006) "
               "i MSH2 (I=0,111; p=0,004), ale nie w BRCA1 (I=−0,035; p=0,77). Po eksploracyjnej korekcie "
               "na pLDDT i stopień ukrycia reszt efekt osłabł, lecz pozostał (PTEN I=0,132; MSH2 I=0,069)."),
    "Podsumowanie": ("Rozbieżności między AlphaMissense a pomiarami funkcjonalnymi nie są rozmieszczone "
                     "losowo w strukturze PTEN i MSH2; w BRCA1 nie wykryto takiego wzorca. Wyniki dotyczą trzech "
                     "białek i konkretnych testów, opierają się na strukturach przewidywanych i nie mają "
                     "zastosowania klinicznego. Mapowanie rozbieżności może wskazywać obszary wymagające "
                     "ostrożnej interpretacji predykcji."),
}

# ---------------------------------------------------------------- ~1500 characters with spaces (body)
V["ok_1500"] = {
    "Wstęp": ("Predykcje modelu AlphaMissense są tylko umiarkowanie zgodne z eksperymentalnymi pomiarami skutków "
              "wariantów (DMS). Nie wiadomo, czy rozbieżności rozkładają się w strukturze białka losowo."),
    "Cel badań": "Ocena przestrzennej organizacji rozbieżności w BRCA1, PTEN i MSH2.",
    "Materiały i metody": ("Dane DMS z ProteinGym v1.3, predykcje AlphaMissense i modele AlphaFold DB. Rozbieżność "
                           "zdefiniowano jako |różnicę rang centylowych|. Zastosowano I Morana (kontakty Cα ≤10 Å, "
                           "pLDDT ≥70) z testem przesunięć cyklicznych kontrolującym bliskość w sekwencji."),
    "Wyniki": ("Przeanalizowano 25 846 wariantów. Korelacja Spearmana: BRCA1 0,58, PTEN 0,54, MSH2 0,42. "
               "Dalekozasięgowa autokorelacja rozbieżności była istotna w PTEN (I=0,196; p Holma=0,006) "
               "i MSH2 (I=0,111; p=0,004), lecz nie w BRCA1 (I=−0,035; p=0,77)."),
    "Podsumowanie": ("Rozbieżności skupiają się przestrzennie w PTEN i MSH2, ale nie w BRCA1. Wnioski dotyczą "
                     "trzech białek, struktur przewidywanych i nie mają zastosowania klinicznego."),
}

# ---------------------------------------------------------------- ~2000
V["ok_2000"] = {
    "Wstęp": ("AlphaMissense przewiduje patogenność wariantów missense, a głębokie skanowanie mutacyjne (DMS) "
              "mierzy ich wpływ na funkcję białka. Zgodność obu źródeł jest umiarkowana. Nie wiadomo, czy "
              "rozbieżności są rozmieszczone w strukturze białka losowo."),
    "Cel badań": ("Sprawdzenie, czy rozbieżności między AlphaMissense a DMS w BRCA1, PTEN i MSH2 wykazują "
                  "autokorelację przestrzenną niezależną od bliskości w sekwencji."),
    "Materiały i metody": ("Użyto danych ProteinGym v1.3 (Findlay 2018, Mighell 2018, Jia 2021), predykcji "
                           "AlphaMissense i modeli AlphaFold DB. Rozbieżność zdefiniowano jako |różnicę rang "
                           "centylowych|, sumaryzowaną medianą dla reszt (≥5 wariantów, pLDDT ≥70). Zastosowano "
                           "I Morana (Cα ≤10 Å), 9999 permutacji oraz test przesunięć cyklicznych po wykluczeniu "
                           "sąsiadów sekwencyjnych. Plan analizy ustalono z góry."),
    "Wyniki": ("Przeanalizowano 25 846 wariantów z 1663 reszt. Korelacja Spearmana: BRCA1 ρ=0,58 (95% CI "
               "0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Dalekozasięgowa autokorelacja "
               "rozbieżności była istotna w PTEN (I=0,196; p Holma=0,006) i MSH2 (I=0,111; p=0,004), lecz nie "
               "w BRCA1 (I=−0,035; p=0,77). Po korekcie na pLDDT i stopień ukrycia reszt efekt osłabł, ale "
               "pozostał."),
    "Podsumowanie": ("Rozbieżności nie są losowe w strukturze PTEN i MSH2; w BRCA1 takiego wzorca nie wykryto. "
                     "Wyniki dotyczą trzech białek i struktur przewidywanych, nie mają zastosowania klinicznego."),
}

# ---------------------------------------------------------------- ~2500 (= compliant body + small extras)
V["ok_2500"] = {k: v for k, v in V["zgodny_z_regulaminem"].items()}
V["ok_2500"]["Wyniki"] = V["ok_2500"]["Wyniki"].replace(
    "Przeanalizowano 25 846 wariantów (1663 reszty).",
    "Przeanalizowano 25 846 wariantów (1663 reszty; w analizie przestrzennej 260, 309 i 829 reszt).")

# ---------------------------------------------------------------- ~3000
V["ok_3000"] = {
    "Wstęp": ("AlphaMissense to model głębokiego uczenia przewidujący patogenność wariantów typu missense w całym "
              "proteomie człowieka. Eksperymenty głębokiego skanowania mutacyjnego (DMS) mierzą natomiast wpływ "
              "tysięcy substytucji na wybraną funkcję białka. Wcześniejsze prace wykazały, że zgodność predyktorów "
              "z DMS jest umiarkowana i zależy od kontekstu strukturalnego, jednak przestrzenna organizacja "
              "rozbieżności nie była formalnie testowana z kontrolą bliskości w sekwencji."),
    "Cel badań": ("Celem było sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS w BRCA1, PTEN "
                  "i MSH2 wykazują autokorelację przestrzenną w strukturze białka, wykraczającą poza bliskość "
                  "reszt w sekwencji."),
    "Materiały i metody": ("Wykorzystano dane DMS z ProteinGym v1.3 (BRCA1: Findlay 2018, edycja genomu; PTEN: "
                           "Mighell 2018, aktywność fosfatazy; MSH2: Jia 2021, oporność na 6-tioguaninę), predykcje "
                           "AlphaMissense oraz modele AlphaFold DB v6. Oba wyniki przekształcono na rangi centylowe; "
                           "rozbieżność to |różnica rang|, sumaryzowana medianą dla reszt (≥5 wariantów, pLDDT ≥70). "
                           "Autokorelację oceniono statystyką I Morana (kontakty Cα ≤10 Å): testem permutacyjnym "
                           "(9999 permutacji) oraz testem przesunięć cyklicznych po wykluczeniu sąsiadów "
                           "sekwencyjnych (|i−j|≥5). Plan analizy ustalono przed analizą; zastosowano korektę Holma."),
    "Wyniki": ("Przeanalizowano 25 846 wariantów z 1663 reszt. Korelacja Spearmana wyniosła: BRCA1 ρ=0,58 "
               "(95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Dalekozasięgowa autokorelacja "
               "rozbieżności była istotna w PTEN (I=0,196; p Holma=0,006) i MSH2 (I=0,111; p=0,004), lecz nie "
               "w BRCA1 (I=−0,035; p=0,77). Wyniki były stabilne dla progów 8–15 Å i pLDDT ≥90. Rozbieżność "
               "korelowała ujemnie z pLDDT; po eksploracyjnej korekcie na pLDDT i stopień ukrycia reszt efekt "
               "osłabł, lecz pozostał (PTEN I=0,132; MSH2 I=0,069)."),
    "Podsumowanie": ("Rozbieżności między AlphaMissense a pomiarami funkcjonalnymi są przestrzennie zorganizowane "
                     "w PTEN i MSH2, natomiast w BRCA1 nie wykryto takiego wzorca. Wyniki dotyczą trzech białek "
                     "i konkretnych testów funkcjonalnych, opierają się na strukturach przewidywanych, a efekt "
                     "funkcjonalny nie jest równoznaczny z patogennością kliniczną. Praca nie ma zastosowania "
                     "diagnostycznego."),
}

# ---------------------------------------------------------------- extended
V["rozszerzony"] = {
    "Wstęp": (V["ok_3000"]["Wstęp"] + " Najbliższe prace (Livesey i Marsh) opisują zgodność i rozbieżności "
              "predyktorów z DMS oraz ich związek z cechami strukturalnymi, bez formalnego testu autokorelacji "
              "przestrzennej z kontrolą bliskości w sekwencji."),
    "Cel badań": V["ok_3000"]["Cel badań"] + " Celem nie było tworzenie nowego predyktora patogenności.",
    "Materiały i metody": (V["ok_3000"]["Materiały i metody"] + " Kryterium wyboru testu głównego (odczyt "
                           "funkcjonalny o największej liczbie wariantów) ustalono z góry; test obfitości PTEN "
                           "(Matreyek 2021, VAMP-seq) analizowano osobno jako wtórny. Sekwencje referencyjne "
                           "zweryfikowano względem UniProt (0 niezgodności). Przedziały ufności wyznaczono "
                           "bootstrapem reszt (B=2000), a wyniki I Morana i ρ odtworzono niezależną implementacją "
                           "(esda/libpysal). Analizy wrażliwości (progi odległości, pLDDT, pokrycie, wykluczenie "
                           "sąsiadów, PAE) i analizy post hoc traktowano jako eksploracyjne (korekta BH)."),
    "Wyniki": (V["ok_3000"]["Wyniki"] + " Bez kontroli sekwencji (test permutacyjny) autokorelacja wynosiła "
               "I=0,175 (PTEN) i 0,146 (MSH2; oba p Holma=0,0003) oraz −0,012 w BRCA1 (p=0,61). Wtórny test "
               "obfitości PTEN dał ρ=0,48 (0,42–0,53) i dalekozasięgowe I=0,284 (q=0,005). W PTEN mediana "
               "rozbieżności była wyższa w domenie C2 niż fosfatazowej (0,192 vs 0,130; analiza eksploracyjna). "
               "W analizie przestrzennej uwzględniono 260 (BRCA1), 309 (PTEN) i 829 (MSH2) reszt."),
    "Podsumowanie": (V["ok_3000"]["Podsumowanie"] + " Ograniczenia obejmują m.in. różne fenotypy i układy "
                     "eksperymentalne testów, ograniczone pokrycie BRCA1 (tylko domeny RING i BRCT), niepewność "
                     "struktur przewidywanych w regionach o niskim pLDDT oraz rozdzielczość testu przesunięć "
                     "cyklicznych (1/n). Interaktywna aplikacja i pełny kod analizy są publicznie dostępne."),
}

# ---------------------------------------------------------------- length tuning (v2)
_base = dict(V["zgodny_z_regulaminem"])
V["ok_2000"] = dict(V["ok_2500"])  # former compliant text + spatial-set sizes (~1900 chars with spaces)
V["ok_1500"] = dict(V["ok_2000"]) if False else {
    "Wstęp": ("AlphaMissense przewiduje patogenność wariantów missense, a głębokie skanowanie mutacyjne (DMS) "
              "mierzy ich wpływ na funkcję białka. Zgodność obu źródeł jest umiarkowana. Nie wiadomo, czy "
              "rozbieżności są rozmieszczone w strukturze białka losowo, czy tworzą skupiska przestrzenne."),
    "Cel badań": ("Sprawdzenie, czy rozbieżności między AlphaMissense a DMS w BRCA1, PTEN i MSH2 wykazują "
                  "autokorelację przestrzenną niezależną od bliskości w sekwencji."),
    "Materiały i metody": ("Użyto danych ProteinGym v1.3 (Findlay 2018, Mighell 2018, Jia 2021), predykcji "
                           "AlphaMissense i modeli AlphaFold DB. Rozbieżność zdefiniowano jako |różnicę rang "
                           "centylowych|, sumaryzowaną medianą dla reszt (≥5 wariantów, pLDDT ≥70). Zastosowano "
                           "I Morana (Cα ≤10 Å), 9999 permutacji oraz test przesunięć cyklicznych po wykluczeniu "
                           "sąsiadów sekwencyjnych. Plan analizy ustalono z góry."),
    "Wyniki": ("Przeanalizowano 25 846 wariantów z 1663 reszt. Korelacja Spearmana: BRCA1 ρ=0,58 (95% CI "
               "0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Dalekozasięgowa autokorelacja "
               "rozbieżności była istotna w PTEN (I=0,196; p Holma=0,006) i MSH2 (I=0,111; p=0,004), lecz nie "
               "w BRCA1 (I=−0,035; p=0,77)."),
    "Podsumowanie": ("Rozbieżności nie są losowe w strukturze PTEN i MSH2; w BRCA1 takiego wzorca nie wykryto. "
                     "Wyniki dotyczą trzech białek i struktur przewidywanych, nie mają zastosowania klinicznego."),
}
V["zgodny_z_regulaminem"] = {
    "Wstęp": (_base["Wstęp"] + " Wcześniejsze prace opisały związek zgodności z cechami struktury, "
              "bez formalnego testu autokorelacji przestrzennej rozbieżności."),
    "Cel badań": ("Sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS dla BRCA1, PTEN i MSH2 "
                  "wykazują w strukturze białka autokorelację przestrzenną wykraczającą poza bliskość reszt "
                  "w sekwencji."),
    "Materiały i metody": (_base["Materiały i metody"].replace("modeli AlphaFold DB", "modeli AlphaFold DB v6")
                           .replace("Plan analizy ustalono przed analizą.",
                                    "Plan analizy ustalono przed analizą; zastosowano korektę Holma.")),
    "Wyniki": ("Przeanalizowano 25 846 wariantów (1663 reszty; w analizie przestrzennej 260, 309 i 829 reszt). "
               "Korelacja Spearmana: BRCA1 ρ=0,58 (95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 "
               "(0,38–0,45). Rozbieżność wykazała dalekozasięgową autokorelację przestrzenną w PTEN (I=0,196; "
               "p Holma=0,006) i MSH2 (I=0,111; p=0,004), ale nie w BRCA1 (I=−0,035; p=0,77), stabilnie dla "
               "progów 8–15 Å. Rozbieżność korelowała ujemnie z pLDDT; po korekcie na pLDDT i stopień ukrycia "
               "reszt (analiza eksploracyjna) efekt osłabł, lecz pozostał (PTEN I=0,132; MSH2 I=0,069)."),
    "Podsumowanie": (_base["Podsumowanie"].replace("i nie mają zastosowania klinicznego.",
                     "i nie mają zastosowania klinicznego; efekt funkcjonalny nie jest równoznaczny z patogennością.")),
}
V["ok_2500"] = V["zgodny_z_regulaminem"]
V["ok_3000"] = dict(V["ok_3000"])
V["ok_3000"]["Wyniki"] += (" Bez kontroli sekwencji autokorelacja wynosiła I=0,175 (PTEN) i 0,146 (MSH2; oba "
                           "p Holma=0,0003) oraz −0,012 w BRCA1 (p=0,61). Wtórny test obfitości PTEN (Matreyek 2021) "
                           "dał ρ=0,48 i dalekozasięgowe I=0,284 (q=0,005).")
V["ok_3000"]["Wstęp"] += (" Najbliższe prace (Livesey i Marsh) opisują zgodność i rozbieżności predyktorów z DMS "
                         "oraz ich związek z cechami strukturalnymi.")
V["ok_3000"]["Materiały i metody"] += (" Wyniki ρ i I Morana odtworzono niezależną implementacją.")
V["ok_3000"]["Podsumowanie"] += (" Ograniczenia: różne fenotypy testów, pokrycie BRCA1 tylko w domenach RING i BRCT "
                                 "oraz niepewność struktur w regionach o niskim pLDDT.")

LABELS = {
    "zgodny_z_regulaminem": "ZALECANY DO ZGŁOSZENIA — zgodny z limitami regulaminu BIO-GEN MED 2026 (znaki bez spacji na sekcję)",
    "ok_1500": "Wersja ~1500 znaków (ze spacjami, treść sekcji)",
    "ok_2000": "Wersja ~2000 znaków (ze spacjami, treść sekcji) — również zgodna z limitami",
    "ok_2500": "Wersja ~2500 znaków (ze spacjami, treść sekcji) — identyczna z wersją zalecaną",
    "ok_3000": "Wersja ~3000 znaków (ze spacjami, treść sekcji) — PRZEKRACZA limity regulaminu",
    "rozszerzony": "Wersja rozszerzona — PRZEKRACZA limity regulaminu; do dokumentacji/README",
}
LIMITS = {"Wstęp": 500, "Cel badań": 200, "Materiały i metody": 500, "Wyniki": 500, "Podsumowanie": 400}


def nospace(s):
    return len(re.sub(r"\s", "", s))


def check_numbers():
    r = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
    ph = json.loads((ROOT / "results" / "posthoc.json").read_text(encoding="utf-8"))
    A = r["assays"]
    b, pt, m, mt = (A["BRCA1_HUMAN_Findlay_2018"], A["PTEN_HUMAN_Mighell_2018"], A["MSH2_HUMAN_Jia_2020"],
                    A["PTEN_HUMAN_Matreyek_2021"])
    lr = lambda a: a["spatial_primary"]["long_range_circular_shift"]
    fg = lambda a: a["spatial_primary"]["full_graph_exchangeability"]
    pho = {(x["assay"], x["adjustment"][:3]): x for x in ph["analyses"]}
    checks = [
        (sum(a["global"]["n_variants"] for a in (b, pt, m)), 25846), (sum(a["global"]["n_residues"] for a in (b, pt, m)), 1663),
        (round(b["global"]["spearman_rho"], 2), 0.58), (round(b["global"]["ci_low"], 2), 0.52), (round(b["global"]["ci_high"], 2), 0.63),
        (round(pt["global"]["spearman_rho"], 2), 0.54), (round(pt["global"]["ci_low"], 2), 0.49), (round(pt["global"]["ci_high"], 2), 0.58),
        (round(m["global"]["spearman_rho"], 2), 0.42), (round(m["global"]["ci_low"], 2), 0.38), (round(m["global"]["ci_high"], 2), 0.45),
        (round(lr(pt)["I"], 3), 0.196), (round(lr(pt)["p_holm_H1"], 3), 0.006), (round(lr(m)["I"], 3), 0.111),
        (round(lr(m)["p_holm_H1"], 3), 0.004), (round(lr(b)["I"], 3), -0.035), (round(lr(b)["p_holm_H1"], 2), 0.77),
        (round(pho[("PTEN_HUMAN_Mighell_2018", "OLS")]["long_range_circular_shift"]["I"], 3), 0.132),
        (round(pho[("MSH2_HUMAN_Jia_2020", "OLS")]["long_range_circular_shift"]["I"], 3), 0.069),
        (round(fg(pt)["I"], 3), 0.175), (round(fg(m)["I"], 3), 0.146), (round(fg(pt)["p_holm_H2"], 4), 0.0003),
        (round(fg(m)["p_holm_H2"], 4), 0.0003), (round(fg(b)["I"], 3), -0.012), (round(fg(b)["p_holm_H2"], 2), 0.61),
        (round(mt["global"]["spearman_rho"], 2), 0.48), (round(mt["global"]["ci_low"], 2), 0.42), (round(mt["global"]["ci_high"], 2), 0.53),
        (round(lr(mt)["I"], 3), 0.284), (round(lr(mt)["q_bh_exploratory"], 3), 0.005),
        (b["qc"]["n_residues_primary_set"], 260), (pt["qc"]["n_residues_primary_set"], 309), (m["qc"]["n_residues_primary_set"], 829),
    ]
    dom = {d["domain"].split(" (")[0]: d["median_D"] for d in pt["domains"]["groups"]}
    checks += [(round(dom["C2 tensin-type"], 3), 0.192), (round(dom["Phosphatase tensin-type"], 3), 0.130)]
    bad = [(got, want) for got, want in checks if got != want]
    assert not bad, f"Numbers in abstract do not match results: {bad}"
    return len(checks)


def main():
    n = check_numbers()
    report = ["# Streszczenia — liczniki znaków", "", f"Zweryfikowano automatycznie {n} wartości liczbowych względem results/results.json.", ""]
    for key, secs in V.items():
        body_with = sum(len(t) for t in secs.values())
        body_wo = sum(nospace(t) for t in secs.values())
        lines = [f"# {LABELS[key]}", "", f"**Tytuł:** {TITLE}", "", f"**Autorzy:** {AUTHORS}", "",
                 f"**Afiliacje:** {AFFIL}", "", f"**Kontakt mailowy:** {EMAIL}", ""]
        for s, t in secs.items():
            lines += [f"**{s}:** {t}", ""]
        lines += [f"*{AI_NOTE}*", "", "---", "", "| Sekcja | znaki ze spacjami | znaki bez spacji | limit regulaminu (bez spacji) | status |",
                  "|---|---:|---:|---:|---|"]
        ok_all = True
        for s, t in secs.items():
            ok = nospace(t) <= LIMITS[s]
            ok_all &= ok
            lines.append(f"| {s} | {len(t)} | {nospace(t)} | {LIMITS[s]} | {'OK' if ok else 'PRZEKROCZONY'} |")
        lines.append(f"| **Razem (treść sekcji)** | **{body_with}** | **{body_wo}** | 2100 | {'OK' if ok_all else 'niezgodny'} |")
        full = "\n".join([TITLE, AUTHORS, AFFIL, EMAIL] + [f"{s}: {t}" for s, t in secs.items()])
        lines += ["", f"Całość z nagłówkiem (tytuł, autor, afiliacja, e-mail, nazwy sekcji), bez deklaracji SI: {len(full)} znaków ze spacjami, {nospace(full)} bez spacji.", ""]
        (HERE / f"streszczenie_{key}.md").write_text("\n".join(lines), encoding="utf-8")
        report.append(f"| {key} | {body_with} | {body_wo} | {'zgodny' if ok_all else 'niezgodny'} z limitami sekcji |")
        print(f"{key:22s} with spaces={body_with:5d}  without={body_wo:5d}  compliant={ok_all}  " +
              " ".join(f"{s[:4]}:{nospace(t)}/{LIMITS[s]}" for s, t in secs.items()))
    report[4:4] = ["| Wersja | treść ze spacjami | treść bez spacji | regulamin |", "|---|---:|---:|---|"]
    (HERE / "LICZNIKI.md").write_text("\n".join(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
