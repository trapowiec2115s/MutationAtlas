# MutationAtlas — opis projektu (PL)

**Przestrzenna analiza rozbieżności między predykcjami modelu AlphaMissense a eksperymentalną oceną skutków wariantów białek BRCA1, PTEN i MSH2**

Autor: Tomasz Żurawski, Politechnika Śląska. Projekt przygotowany na II Śląską Konferencję Biochemiczno-Genetyczną BIO-GEN MED (Śląski Uniwersytet Medyczny).
Aplikacja: https://trapowiec2115s.github.io/MutationAtlas/

> ⚠️ **Wyłącznie do celów badawczych.** Projekt porównuje predyktor obliczeniowy z testami funkcjonalnymi. Nie służy do diagnozowania ani oceny ryzyka nowotworu u konkretnej osoby. Efekt funkcjonalny w teście nie jest równoznaczny z patogennością kliniczną. Struktury pochodzą z predykcji AlphaFold.

## O co chodzi?
AlphaMissense to model SI, który ocenia, czy zamiana jednego aminokwasu w białku może być szkodliwa. Eksperymenty głębokiego skanowania mutacyjnego (DMS) mierzą to bezpośrednio dla tysięcy wariantów. Oba źródła zgadzają się tylko częściowo. Projekt sprawdza, **gdzie** w trójwymiarowej strukturze białka leżą rozbieżności: czy są rozrzucone losowo, czy tworzą skupiska niewyjaśnione samą bliskością reszt w sekwencji.

## Jak?
1. Dane: ProteinGym v1.3 (BRCA1 – Findlay 2018; PTEN – Mighell 2018, wtórnie Matreyek 2021; MSH2 – Jia 2021), AlphaMissense, AlphaFold DB v6, UniProt. Pobieranie skryptem z sumami kontrolnymi SHA-256.
2. Walidacja: sekwencje zgodne z UniProt; 0 niezgodności, 0 duplikatów, 0 wykluczeń.
3. Rozbieżność = |różnica rang centylowych| między wynikiem eksperymentu a AlphaMissense; dla reszty liczona jest mediana.
4. Statystyka I Morana na grafie kontaktów Cα (≤ 10 Å) dla reszt o pLDDT ≥ 70. Test główny (H1) pomija sąsiadów sekwencyjnych i porównuje wynik z przesunięciami cyklicznymi profilu (null zachowujący strukturę sekwencji).
5. Plan analizy zarejestrowano w git **przed** analizą. Stosowano korektę Holma i BH, a obliczenia odtworzono niezależną implementacją.

## Wyniki
| Białko | Warianty | Reszty | ρ Spearmana [95% CI] | I dalekozasięgowe | p (Holm) | H1 |
|---|---:|---:|---|---:|---:|---|
| BRCA1 | 1 837 | 326 | 0,580 [0,522; 0,627] | −0,035 | 0,769 | niepotwierdzona |
| PTEN | 7 260 | 403 | 0,539 [0,488; 0,584] | 0,196 | 0,0065 | potwierdzona |
| MSH2 | 16 749 | 934 | 0,416 [0,382; 0,450] | 0,111 | 0,0036 | potwierdzona |

W PTEN i MSH2 rozbieżności są przestrzennie skupione ponad efekt sekwencji; w BRCA1 nie. Po eksploracyjnej korekcie na pLDDT i stopień ukrycia reszt efekt słabnie, ale pozostaje. Pełne wyniki: `docs/results.md`; ograniczenia: `docs/limitations.md`.

## Materiały konferencyjne
- Streszczenie zalecane do zgłoszenia: `conference/abstracts/streszczenie_zgodny_z_regulaminem.md` (zgodne z limitami regulaminu).
- Plakat A0: `conference/poster/poster_A0.pdf` (źródło edytowalne: `poster_A0.html`, generator: `build_poster.py`).
- Notatki do prezentacji i pytania jury: `conference/presentation_notes.md`.
- Wymagania konferencji (regulamin z 20.11.2026): `docs/conference_requirements.md`. **Termin zgłoszenia abstraktu i plakatu: 30.11.2026.**

## Uruchomienie
Zobacz `docs/reproducibility.md` lub uruchom `scripts/run_all.ps1` (Windows) / `scripts/run_all.sh`.

## Wykorzystanie SI
Przy kodzie, analizie, rycinach i redakcji tekstów korzystano z narzędzi generatywnej SI (Claude). Szczegóły: `docs/ai_disclosure.md`. Treść wymaga weryfikacji przez autora przed zgłoszeniem.
