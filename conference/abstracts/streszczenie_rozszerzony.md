# Wersja rozszerzona — PRZEKRACZA limity regulaminu; do dokumentacji/README

**Tytuł:** Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2

**Autorzy:** Tomasz Żurawski

**Afiliacje:** Politechnika Śląska, Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji [DO WERYFIKACJI: oficjalna polska nazwa wydziału]

**Kontakt mailowy:** tomasz.zurawski161@gmail.com

**Wstęp:** AlphaMissense to model głębokiego uczenia przewidujący patogenność wariantów typu missense w całym proteomie człowieka. Eksperymenty głębokiego skanowania mutacyjnego (DMS) mierzą natomiast wpływ tysięcy substytucji na wybraną funkcję białka. Wcześniejsze prace wykazały, że zgodność predyktorów z DMS jest umiarkowana i zależy od kontekstu strukturalnego, jednak przestrzenna organizacja rozbieżności nie była formalnie testowana z kontrolą bliskości w sekwencji. Najbliższe prace (Livesey i Marsh) opisują zgodność i rozbieżności predyktorów z DMS oraz ich związek z cechami strukturalnymi, bez formalnego testu autokorelacji przestrzennej z kontrolą bliskości w sekwencji.

**Cel badań:** Celem było sprawdzenie, czy rozbieżności między AlphaMissense a pomiarami DMS w BRCA1, PTEN i MSH2 wykazują autokorelację przestrzenną w strukturze białka, wykraczającą poza bliskość reszt w sekwencji. Celem nie było tworzenie nowego predyktora patogenności.

**Materiały i metody:** Wykorzystano dane DMS z ProteinGym v1.3 (BRCA1: Findlay 2018, edycja genomu; PTEN: Mighell 2018, aktywność fosfatazy; MSH2: Jia 2021, oporność na 6-tioguaninę), predykcje AlphaMissense oraz modele AlphaFold DB v6. Oba wyniki przekształcono na rangi centylowe; rozbieżność to |różnica rang|, sumaryzowana medianą dla reszt (≥5 wariantów, pLDDT ≥70). Autokorelację oceniono statystyką I Morana (kontakty Cα ≤10 Å): testem permutacyjnym (9999 permutacji) oraz testem przesunięć cyklicznych po wykluczeniu sąsiadów sekwencyjnych (|i−j|≥5). Plan analizy ustalono przed analizą; zastosowano korektę Holma. Kryterium wyboru testu głównego (odczyt funkcjonalny o największej liczbie wariantów) ustalono z góry; test obfitości PTEN (Matreyek 2021, VAMP-seq) analizowano osobno jako wtórny. Sekwencje referencyjne zweryfikowano względem UniProt (0 niezgodności). Przedziały ufności wyznaczono bootstrapem reszt (B=2000), a wyniki I Morana i ρ odtworzono niezależną implementacją (esda/libpysal). Analizy wrażliwości (progi odległości, pLDDT, pokrycie, wykluczenie sąsiadów, PAE) i analizy post hoc traktowano jako eksploracyjne (korekta BH).

**Wyniki:** Przeanalizowano 25 846 wariantów z 1663 reszt. Korelacja Spearmana wyniosła: BRCA1 ρ=0,58 (95% CI 0,52–0,63), PTEN 0,54 (0,49–0,58), MSH2 0,42 (0,38–0,45). Dalekozasięgowa autokorelacja rozbieżności była istotna w PTEN (I=0,196; p Holma=0,006) i MSH2 (I=0,111; p=0,004), lecz nie w BRCA1 (I=−0,035; p=0,77). Wyniki były stabilne dla progów 8–15 Å i pLDDT ≥90. Rozbieżność korelowała ujemnie z pLDDT; po eksploracyjnej korekcie na pLDDT i stopień ukrycia reszt efekt osłabł, lecz pozostał (PTEN I=0,132; MSH2 I=0,069). Bez kontroli sekwencji (test permutacyjny) autokorelacja wynosiła I=0,175 (PTEN) i 0,146 (MSH2; oba p Holma=0,0003) oraz −0,012 w BRCA1 (p=0,61). Wtórny test obfitości PTEN dał ρ=0,48 (0,42–0,53) i dalekozasięgowe I=0,284 (q=0,005). W PTEN mediana rozbieżności była wyższa w domenie C2 niż fosfatazowej (0,192 vs 0,130; analiza eksploracyjna). W analizie przestrzennej uwzględniono 260 (BRCA1), 309 (PTEN) i 829 (MSH2) reszt.

**Podsumowanie:** Rozbieżności między AlphaMissense a pomiarami funkcjonalnymi są przestrzennie zorganizowane w PTEN i MSH2, natomiast w BRCA1 nie wykryto takiego wzorca. Wyniki dotyczą trzech białek i konkretnych testów funkcjonalnych, opierają się na strukturach przewidywanych, a efekt funkcjonalny nie jest równoznaczny z patogennością kliniczną. Praca nie ma zastosowania diagnostycznego. Ograniczenia obejmują m.in. różne fenotypy i układy eksperymentalne testów, ograniczone pokrycie BRCA1 (tylko domeny RING i BRCT), niepewność struktur przewidywanych w regionach o niskim pLDDT oraz rozdzielczość testu przesunięć cyklicznych (1/n). Interaktywna aplikacja i pełny kod analizy są publicznie dostępne.

*Deklaracja SI: narzędzia generatywnej sztucznej inteligencji (Claude, Anthropic) wykorzystano do wsparcia przeglądu literatury, pisania kodu analitycznego, przygotowania rycin i redakcji tekstu; wszystkie wyniki pochodzą z rzeczywistych danych, a treść wymaga weryfikacji i zatwierdzenia przez autora.*

---

| Sekcja | znaki ze spacjami | znaki bez spacji | limit regulaminu (bez spacji) | status |
|---|---:|---:|---:|---|
| Wstęp | 675 | 592 | 500 | PRZEKROCZONY |
| Cel badań | 258 | 225 | 200 | PRZEKROCZONY |
| Materiały i metody | 1131 | 991 | 500 | PRZEKROCZONY |
| Wyniki | 943 | 812 | 500 | PRZEKROCZONY |
| Podsumowanie | 690 | 604 | 400 | PRZEKROCZONY |
| **Razem (treść sekcji)** | **3697** | **3224** | 2100 | niezgodny |

Całość z nagłówkiem (tytuł, autor, afiliacja, e-mail, nazwy sekcji), bez deklaracji SI: 4093 znaków ze spacjami, 3572 bez spacji.
