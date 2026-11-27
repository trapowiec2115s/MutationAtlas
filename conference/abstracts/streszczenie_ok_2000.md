# Wersja ~2000 znaków (ze spacjami, treść sekcji) — również zgodna z limitami

**Tytuł:** Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2

**Autorzy:** Tomasz Żurawski

**Afiliacje:** Politechnika Śląska, Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji [DO WERYFIKACJI: oficjalna polska nazwa wydziału]

**Kontakt mailowy:** tomasz.zurawski161@gmail.com

**Wstęp:** AlphaMissense to model głębokiego uczenia przewidujący patogenność wariantów typu missense. Jego predykcje porównuje się z wynikami głębokiego skanowania mutacyjnego (DMS), które mierzy wpływ tysięcy substytucji na funkcję białka. Zgodność obu źródeł jest umiarkowana, lecz nie wiadomo, czy rozbieżności są rozmieszczone w strukturze białka losowo, czy skupiają się w określonych obszarach przestrzennych.

**Cel badań:** Sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS dla BRCA1, PTEN i MSH2 wykazują autokorelację przestrzenną wykraczającą poza bliskość w sekwencji.

**Materiały i metody:** Użyto danych DMS z ProteinGym v1.3 (BRCA1: Findlay 2018; PTEN: Mighell 2018; MSH2: Jia 2021), predykcji AlphaMissense i modeli AlphaFold DB. Wyniki przekształcono na rangi centylowe; rozbieżność to |różnica rang|, sumaryzowana medianą dla reszt (≥5 wariantów, pLDDT ≥70). Autokorelację oceniono statystyką I Morana (kontakty Cα ≤10 Å) z testem permutacyjnym (9999 permutacji) oraz testem przesunięć cyklicznych po wykluczeniu sąsiadów sekwencyjnych (|i−j|≥5). Plan analizy ustalono przed analizą.

**Wyniki:** Przeanalizowano 25 846 wariantów (1663 reszty; w analizie przestrzennej 260, 309 i 829 reszt). Korelacja Spearmana: BRCA1 ρ=0,58 (95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Rozbieżność wykazała dalekozasięgową autokorelację przestrzenną w PTEN (I=0,196; p po korekcie Holma=0,006) i MSH2 (I=0,111; p=0,004), ale nie w BRCA1 (I=−0,035; p=0,77). Po eksploracyjnej korekcie na pLDDT i stopień ukrycia reszt efekt osłabł, lecz pozostał (PTEN I=0,132; MSH2 I=0,069).

**Podsumowanie:** Rozbieżności między AlphaMissense a pomiarami funkcjonalnymi nie są rozmieszczone losowo w strukturze PTEN i MSH2; w BRCA1 nie wykryto takiego wzorca. Wyniki dotyczą trzech białek i konkretnych testów, opierają się na strukturach przewidywanych i nie mają zastosowania klinicznego. Mapowanie rozbieżności może wskazywać obszary wymagające ostrożnej interpretacji predykcji.

*Deklaracja SI: narzędzia generatywnej sztucznej inteligencji (Claude, Anthropic) wykorzystano do wsparcia przeglądu literatury, pisania kodu analitycznego, przygotowania rycin i redakcji tekstu; wszystkie wyniki pochodzą z rzeczywistych danych, a treść wymaga weryfikacji i zatwierdzenia przez autora.*

---

| Sekcja | znaki ze spacjami | znaki bez spacji | limit regulaminu (bez spacji) | status |
|---|---:|---:|---:|---|
| Wstęp | 405 | 355 | 500 | OK |
| Cel badań | 165 | 145 | 200 | OK |
| Materiały i metody | 496 | 431 | 500 | OK |
| Wyniki | 483 | 418 | 500 | OK |
| Podsumowanie | 373 | 327 | 400 | OK |
| **Razem (treść sekcji)** | **1922** | **1676** | 2100 | OK |

Całość z nagłówkiem (tytuł, autor, afiliacja, e-mail, nazwy sekcji), bez deklaracji SI: 2318 znaków ze spacjami, 2024 bez spacji.
