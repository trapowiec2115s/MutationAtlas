# LinkedIn — szkice (NIE publikowane automatycznie)

> Opublikuj dopiero po zaakceptowaniu pracy / prezentacji i po własnej weryfikacji. Uzupełnij link do repozytorium i aplikacji.

## PL

**Gdzie AlphaMissense nie zgadza się z eksperymentem — i czy to przypadek?**

Na II Śląskiej Konferencji Biochemiczno-Genetycznej BIO-GEN MED przygotowałem plakat z analizy obliczeniowej publicznych danych.

Porównałem predykcje modelu AlphaMissense z eksperymentalnymi pomiarami skutków 25 846 wariantów missense w BRCA1, PTEN i MSH2 (ProteinGym). Pytanie brzmiało: czy miejsca, w których model i eksperyment się rozjeżdżają, są rozrzucone po strukturze białka losowo?

Co wyszło:
🔹 Zgodność globalna jest umiarkowana (ρ Spearmana 0,42–0,58).
🔹 W PTEN i MSH2 rozbieżności tworzą przestrzenne skupiska w strukturze 3D, także po kontroli bliskości w sekwencji (I Morana 0,196 i 0,111; p po korekcie Holma 0,006 i 0,004).
🔹 W BRCA1 takiego efektu nie było — wynik negatywny, który raportuję na równi z pozytywnymi.

Ważne zastrzeżenia: to trzy białka i konkretne testy, struktury pochodzą z predykcji AlphaFold, a efekt funkcjonalny w teście to nie to samo co patogenność kliniczna. Praca nie ma zastosowania diagnostycznego.

Plan analizy ustaliłem przed jej wykonaniem, a obliczenia sprawdziłem niezależną implementacją. Kod, dane pochodne i interaktywna przeglądarka 3D są otwarte: [link]

W pracy korzystałem z narzędzi SI (Claude) przy kodzie i redakcji. Szczegóły w repozytorium.

#bioinformatyka #biologiaobliczeniowa #AlphaMissense #genetyka #structuralbiology

## EN

**Where does AlphaMissense disagree with experiments — and is it random?**

For the II Silesian Biochemical and Genetic Conference BIO-GEN MED I prepared a poster based on a computational analysis of public data.

I compared AlphaMissense predictions with experimental measurements of 25,846 missense variants in BRCA1, PTEN and MSH2 (ProteinGym deep mutational scans). The question was whether the places where model and experiment diverge are scattered randomly across the protein structure.

Findings:
🔹 Global agreement is moderate (Spearman ρ 0.42–0.58).
🔹 In PTEN and MSH2, disagreement clusters in 3D space even after controlling for sequence proximity (Moran's I 0.196 and 0.111; Holm-adjusted p 0.006 and 0.004).
🔹 In BRCA1 there was no such effect. That negative result is reported alongside the positive ones.

Caveats: three proteins and specific assays, AlphaFold-predicted structures, and experimental functional effects are not clinical pathogenicity. This is not a diagnostic tool.

The analysis plan was fixed before the analysis, and key numbers were re-computed with an independent implementation. Code, derived data and an interactive 3D explorer are open: [link]

AI tools (Claude) assisted with code and drafting; details are in the repository.

#bioinformatics #computationalbiology #AlphaMissense #genetics #proteinstructure
