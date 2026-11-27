# ZALECANY DO ZGŁOSZENIA — zgodny z limitami regulaminu BIO-GEN MED 2026 (znaki bez spacji na sekcję)

**Tytuł:** Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2

**Autorzy:** Tomasz Żurawski

**Afiliacje:** Politechnika Śląska, Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji [DO WERYFIKACJI: oficjalna polska nazwa wydziału]

**Kontakt mailowy:** tomasz.zurawski161@gmail.com

**Wstęp:** AlphaMissense to model głębokiego uczenia przewidujący patogenność wariantów typu missense. Jego predykcje porównuje się z wynikami głębokiego skanowania mutacyjnego (DMS), które mierzy wpływ tysięcy substytucji na funkcję białka. Zgodność obu źródeł jest umiarkowana, lecz nie wiadomo, czy rozbieżności są rozmieszczone w strukturze białka losowo, czy skupiają się w określonych obszarach przestrzennych. Wcześniejsze prace opisały związek zgodności z cechami struktury, bez formalnego testu autokorelacji przestrzennej rozbieżności.

**Cel badań:** Sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS dla BRCA1, PTEN i MSH2 wykazują w strukturze białka autokorelację przestrzenną wykraczającą poza bliskość reszt w sekwencji.

**Materiały i metody:** Użyto danych DMS z ProteinGym v1.3 (BRCA1: Findlay 2018; PTEN: Mighell 2018; MSH2: Jia 2021), predykcji AlphaMissense i modeli AlphaFold DB v6. Wyniki przekształcono na rangi centylowe; rozbieżność to |różnica rang|, sumaryzowana medianą dla reszt (≥5 wariantów, pLDDT ≥70). Autokorelację oceniono statystyką I Morana (kontakty Cα ≤10 Å) z testem permutacyjnym (9999 permutacji) oraz testem przesunięć cyklicznych po wykluczeniu sąsiadów sekwencyjnych (|i−j|≥5). Plan analizy ustalono przed analizą; zastosowano korektę Holma.

**Wyniki:** Przeanalizowano 25 846 wariantów (1663 reszty; w analizie przestrzennej 260, 309 i 829 reszt). Korelacja Spearmana: BRCA1 ρ=0,58 (95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Rozbieżność wykazała dalekozasięgową autokorelację przestrzenną w PTEN (I=0,196; p Holma=0,006) i MSH2 (I=0,111; p=0,004), ale nie w BRCA1 (I=−0,035; p=0,77), stabilnie dla progów 8–15 Å. Rozbieżność korelowała ujemnie z pLDDT; po korekcie na pLDDT i stopień ukrycia reszt (analiza eksploracyjna) efekt osłabł, lecz pozostał (PTEN I=0,132; MSH2 I=0,069).

**Podsumowanie:** Rozbieżności między AlphaMissense a pomiarami funkcjonalnymi nie są rozmieszczone losowo w strukturze PTEN i MSH2; w BRCA1 nie wykryto takiego wzorca. Wyniki dotyczą trzech białek i konkretnych testów, opierają się na strukturach przewidywanych i nie mają zastosowania klinicznego; efekt funkcjonalny nie jest równoznaczny z patogennością. Mapowanie rozbieżności może wskazywać obszary wymagające ostrożnej interpretacji predykcji.

*Deklaracja SI: narzędzia generatywnej sztucznej inteligencji (Claude, Anthropic) wykorzystano do wsparcia przeglądu literatury, pisania kodu analitycznego, przygotowania rycin i redakcji tekstu; wszystkie wyniki pochodzą z rzeczywistych danych, a treść wymaga weryfikacji i zatwierdzenia przez autora.*

---

| Sekcja | znaki ze spacjami | znaki bez spacji | limit regulaminu (bez spacji) | status |
|---|---:|---:|---:|---|
| Wstęp | 534 | 470 | 500 | OK |
| Cel badań | 191 | 167 | 200 | OK |
| Materiały i metody | 526 | 457 | 500 | OK |
| Wyniki | 549 | 475 | 500 | OK |
| Podsumowanie | 431 | 378 | 400 | OK |
| **Razem (treść sekcji)** | **2231** | **1947** | 2100 | OK |

Całość z nagłówkiem (tytuł, autor, afiliacja, e-mail, nazwy sekcji), bez deklaracji SI: 2627 znaków ze spacjami, 2295 bez spacji.
