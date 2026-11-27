# Wersja ~1500 znaków (ze spacjami, treść sekcji)

**Tytuł:** Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2

**Autorzy:** Tomasz Żurawski

**Afiliacje:** Politechnika Śląska, Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji [DO WERYFIKACJI: oficjalna polska nazwa wydziału]

**Kontakt mailowy:** tomasz.zurawski161@gmail.com

**Wstęp:** AlphaMissense przewiduje patogenność wariantów missense, a głębokie skanowanie mutacyjne (DMS) mierzy ich wpływ na funkcję białka. Zgodność obu źródeł jest umiarkowana. Nie wiadomo, czy rozbieżności są rozmieszczone w strukturze białka losowo, czy tworzą skupiska przestrzenne.

**Cel badań:** Sprawdzenie, czy rozbieżności między AlphaMissense a DMS w BRCA1, PTEN i MSH2 wykazują autokorelację przestrzenną niezależną od bliskości w sekwencji.

**Materiały i metody:** Użyto danych ProteinGym v1.3 (Findlay 2018, Mighell 2018, Jia 2021), predykcji AlphaMissense i modeli AlphaFold DB. Rozbieżność zdefiniowano jako |różnicę rang centylowych|, sumaryzowaną medianą dla reszt (≥5 wariantów, pLDDT ≥70). Zastosowano I Morana (Cα ≤10 Å), 9999 permutacji oraz test przesunięć cyklicznych po wykluczeniu sąsiadów sekwencyjnych. Plan analizy ustalono z góry.

**Wyniki:** Przeanalizowano 25 846 wariantów z 1663 reszt. Korelacja Spearmana: BRCA1 ρ=0,58 (95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Dalekozasięgowa autokorelacja rozbieżności była istotna w PTEN (I=0,196; p Holma=0,006) i MSH2 (I=0,111; p=0,004), lecz nie w BRCA1 (I=−0,035; p=0,77).

**Podsumowanie:** Rozbieżności nie są losowe w strukturze PTEN i MSH2; w BRCA1 takiego wzorca nie wykryto. Wyniki dotyczą trzech białek i struktur przewidywanych, nie mają zastosowania klinicznego.

*Deklaracja SI: narzędzia generatywnej sztucznej inteligencji (Claude, Anthropic) wykorzystano do wsparcia przeglądu literatury, pisania kodu analitycznego, przygotowania rycin i redakcji tekstu; wszystkie wyniki pochodzą z rzeczywistych danych, a treść wymaga weryfikacji i zatwierdzenia przez autora.*

---

| Sekcja | znaki ze spacjami | znaki bez spacji | limit regulaminu (bez spacji) | status |
|---|---:|---:|---:|---|
| Wstęp | 277 | 243 | 500 | OK |
| Cel badań | 150 | 131 | 200 | OK |
| Materiały i metody | 382 | 332 | 500 | OK |
| Wyniki | 298 | 259 | 500 | OK |
| Podsumowanie | 179 | 154 | 400 | OK |
| **Razem (treść sekcji)** | **1286** | **1119** | 2100 | OK |

Całość z nagłówkiem (tytuł, autor, afiliacja, e-mail, nazwy sekcji), bez deklaracji SI: 1682 znaków ze spacjami, 1467 bez spacji.
