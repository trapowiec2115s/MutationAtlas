# Streszczenia (PL) — BIO-GEN MED 2026

## ✅ Wersja zalecana do zgłoszenia
**`streszczenie_zgodny_z_regulaminem.md`** — spełnia limity regulaminu (znaki **bez spacji**, osobno dla każdej sekcji):

| Sekcja | limit | wykorzystano |
|---|---:|---:|
| Wstęp | 500 | 470 |
| Cel badań | 200 | 167 |
| Materiały i metody | 500 | 457 |
| Wyniki | 500 | 475 |
| Podsumowanie | 400 | 378 |

(`ok_2500` jest identyczna z wersją zalecaną; `ok_1500` i `ok_2000` również mieszczą się w limitach.)

## Wszystkie wersje
Szczegółowe liczniki: `LICZNIKI.md` oraz tabela na końcu każdego pliku. „~N znaków” liczono **ze spacjami** dla treści pięciu sekcji. Każdy plik podaje też liczbę znaków całości z nagłówkiem (tytuł, autor, afiliacja, e-mail).

| Plik | Treść ze spacjami | Zgodny z regulaminem |
|---|---:|---|
| streszczenie_ok_1500.md | 1286 (≈1600 z nagłówkiem) | tak |
| streszczenie_ok_2000.md | 1922 | tak |
| streszczenie_ok_2500.md | 2231 | tak (= zalecana) |
| streszczenie_ok_3000.md | 2692 (≈3000 z nagłówkiem) | **nie** (przekracza limity sekcji) |
| streszczenie_rozszerzony.md | 3697 | **nie** — do dokumentacji |

Pliki generuje `build_abstracts.py`. Skrypt automatycznie porównuje **każdą** liczbę cytowaną w streszczeniach z `results/results.json` i `results/posthoc.json`; przy niezgodności przerywa działanie.

## Do decyzji / weryfikacji autora przed wysłaniem (termin: 30.11.2026)
1. **Oficjalna polska nazwa wydziału.** W plikach użyto „Wydział Matematyki Stosowanej, Inżynierii Danych i Sztucznej Inteligencji” z oznaczeniem [DO WERYFIKACJI]. Przed wysłaniem sprawdź i usuń znacznik.
2. **Status uczestnika.** Regulamin (§5.5) dopuszcza jako autorów studentów i doktorantów. Regulamin dopuszcza jednego opiekuna naukowego; w pracy nie wskazano opiekuna, bo nie został podany — nie dopisuj nikogo bez jego zgody.
3. **Deklaracja SI** jest obowiązkowa (§5.12). Jest zawarta w każdym pliku; sprawdź, czy formularz ma na nią osobne pole.
4. Formularz zgłoszeniowy wypełnia i wysyła autor. **Nic nie zostało wysłane automatycznie.**
5. Kategoria pracy (oryginalna/eksperymentalna vs przeglądowa): praca jest oryginalną analizą obliczeniową danych publicznych. W razie wątpliwości zapytaj organizatorów (biogenmed2@gmail.com).
