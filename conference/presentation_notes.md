# Notatki do prezentacji plakatu — BIO-GEN MED 2026

> **Regulamin (§6):** prezentacja na żywo, **do 3 minut**, po polsku, bez notatek i rekwizytów. Wersję 3-minutową należy opanować na pamięć. Wersja 2-minutowa (zgodnie z pierwotnym zamówieniem) służy jako bezpieczny skrót.
> Wszystkie liczby pochodzą z `docs/results.md`.

## Wersja 3-minutowa (~420 słów)

**[Pytanie, 20 s]** AlphaMissense to model głębokiego uczenia, który przewiduje, czy zmiana jednego aminokwasu może być szkodliwa. Eksperymenty głębokiego skanowania mutacyjnego mierzą to bezpośrednio, dla tysięcy wariantów naraz. Wiadomo, że te dwa źródła zgadzają się tylko umiarkowanie. Zapytałem: **gdzie** się nie zgadzają? Czy rozbieżności są rozrzucone po białku losowo, czy tworzą przestrzenne skupiska?

**[Dane, 30 s]** Wziąłem trzy białka związane z nowotworami: BRCA1, PTEN i MSH2. Użyłem danych z ProteinGym: łącznie 25 846 wariantów z 1663 pozycji. Do tego predykcje AlphaMissense i struktury z AlphaFold DB. Podkreślam, że to struktury przewidywane, nie eksperymentalne, dlatego analizowałem tylko reszty o wysokiej pewności (pLDDT ≥ 70).

**[Metoda, 45 s]** Skale obu metod są nieporównywalne, więc zamieniłem je na rangi w obrębie testu. Rozbieżność to różnica rang. Dla każdej reszty wziąłem medianę i sprawdziłem statystyką I Morana, czy reszty blisko siebie w przestrzeni mają podobną rozbieżność. Kluczowy problem: reszty sąsiednie w sekwencji są też blisko w przestrzeni. Dlatego test główny pomija sąsiadów sekwencyjnych, a rozkład zerowy tworzę, przesuwając cały profil wzdłuż sekwencji. Zachowuje to strukturę sekwencyjną, a niszczy tylko dopasowanie do struktury 3D. Plan analizy ustaliłem przed jej wykonaniem.

**[Wyniki, 45 s]** Zgodność globalna była umiarkowana: ρ Spearmana od 0,42 dla MSH2 do 0,58 dla BRCA1. Rozbieżności w PTEN i MSH2 tworzą przestrzenne skupiska ponad to, co wynika z sekwencji: I = 0,196 i 0,111, p po korekcie Holma 0,006 i 0,004. W BRCA1 takiego efektu nie ma; to wynik negatywny i też go raportuję. Efekty są stabilne przy zmianie progów odległości i pewności struktury. Po dodatkowej, eksploracyjnej korekcie na pewność struktury i ukrycie reszt efekt słabnie, ale nie znika.

**[Wnioski, 30 s]** Rozbieżności nie są przypadkowym szumem rozłożonym równomiernie: w dwóch z trzech białek mają strukturę przestrzenną. Nie twierdzę, że znam jej mechanizm. Ograniczenia: trzy białka, różne testy, struktury przewidywane. Efekt w teście funkcjonalnym to nie to samo co patogenność kliniczna, a praca nie ma zastosowania diagnostycznego. Całość, z kodem i interaktywną aplikacją, jest pod kodem QR.

## Wersja 2-minutowa (~280 słów)

AlphaMissense przewiduje szkodliwość wariantów missense, a eksperymenty DMS mierzą ją bezpośrednio. Zgadzają się umiarkowanie, więc zapytałem, **gdzie** w strukturze białka leżą rozbieżności.

Przeanalizowałem 25 846 wariantów BRCA1, PTEN i MSH2 z ProteinGym, predykcje AlphaMissense i przewidywane struktury AlphaFold. Wyniki zamieniłem na rangi, rozbieżność to różnica rang, a dla każdej reszty liczyłem medianę. Statystyką I Morana sprawdziłem, czy sąsiednie w przestrzeni reszty mają podobną rozbieżność. Test główny kontroluje bliskość w sekwencji: pomija sąsiadów sekwencyjnych i porównuje wynik z przesunięciami profilu wzdłuż łańcucha. Plan ustaliłem z góry.

Zgodność globalna: ρ od 0,42 do 0,58. W PTEN i MSH2 rozbieżności są przestrzennie skupione ponad efekt sekwencji (p po korekcie 0,006 i 0,004), w BRCA1 nie. Po korekcie na pewność struktury efekt słabnie, ale pozostaje.

Wniosek: w dwóch z trzech białek błędy rangowania nie są niezależne przestrzennie. Ograniczenia: trzy białka, różne testy, struktury przewidywane. Brak zastosowania klinicznego.

---

## Możliwe pytania jury i odpowiedzi oparte na wynikach

**1. Dlaczego te trzy białka?**
Są klinicznie ważne (rak piersi/jajnika, zespół Cowden, zespół Lyncha) i mają duże, publiczne zbiory DMS w ProteinGym. Wybór nastąpił przed analizą i nie zależał od wyników. Nie uogólniam na inne białka.

**2. Czy AlphaFold to „prawdziwa” struktura?**
Nie, to predykcja. Dlatego analizowałem tylko reszty z pLDDT ≥ 70, sprawdziłem próg 90 i filtr PAE dla odległości między domenami. Wyniki PTEN/MSH2 utrzymały się (eksploracyjnie). BRCA1 ma średnie pLDDT tylko 41,6 — większość białka jest nieuporządkowana.

**3. Skąd wiadomo, że to nie efekt sekwencji?**
Reszty blisko w sekwencji są blisko w przestrzeni. Dlatego test główny (a) usuwa pary z |i−j| ≤ 4 i (b) porównuje wynik z przesunięciami cyklicznymi całego profilu, które zachowują jego autokorelację sekwencyjną. W PTEN i MSH2 obserwowane I było większe niż przy każdym z przesunięć.

**4. p = 0,0032 i 0,0012 wyglądają jak minimum — czemu?**
Bo to minimum możliwe: przy n resztach jest n−1 przesunięć, więc najmniejsze p = 1/n (1/309 i 1/829). Oznacza to, że żadne przesunięcie nie dało wyniku równie dużego.

**5. Może rozbieżność zależy po prostu od pewności struktury?**
Częściowo tak: rozbieżność koreluje ujemnie z pLDDT (ρ od −0,12 do −0,33). Po regresji na pLDDT i stopień ukrycia reszt (post hoc, eksploracyjnie) I spada z 0,196 do 0,132 (PTEN) i z 0,111 do 0,069 (MSH2), ale pozostaje istotne.

**6. Dlaczego BRCA1 wychodzi inaczej?**
Nie wiem i nie spekuluję o mechanizmie. Możliwe czynniki metodologiczne: test SGE obejmuje tylko domeny RING i BRCT oraz warianty osiągalne jedną zmianą nukleotydu (≤ ~7 na resztę), a mediany z małej liczby wariantów są szumne. To wynik negatywny dla tych danych.

**7. Czy to znaczy, że AlphaMissense się myli?**
Nie da się tego stwierdzić. Żadne ze źródeł nie jest prawdą absolutną. Test DMS mierzy jeden fenotyp w jednym układzie, np. aktywność PTEN w drożdżach. Dlatego mówię o „rozbieżności”, a nie o fałszywie pozytywnych wynikach.

**8. Czy wyniki mogą pomóc w diagnostyce?**
Nie. Praca porównuje dwa narzędzia badawcze. Efekt funkcjonalny nie jest równoznaczny z patogennością kliniczną, a wyniki nie były walidowane klinicznie.

**9. Czy ktoś już to robił?**
Livesey i Marsh opisali, gdzie predyktory i eksperymenty się zgadzają i nie zgadzają, także dla tych genów i w kontekście struktury. Nie znalazłem formalnego testu autokorelacji przestrzennej z kontrolą sekwencji, ale przegląd nie był wyczerpujący, więc nie twierdzę, że jestem pierwszy.

**10. Czemu rangi, a nie surowe wyniki?**
Skale są nieporównywalne: prawdopodobieństwo 0–1 i log-wynik testu. Rangi są niezależne od skali, ale tracą informację o wielkości efektu i są wrażliwe na remisy.

**11. Ile testów wykonałeś — czy to nie p-hacking?**
Hipotezy H1/H2 i wszystkie progi ustaliłem w planie przed analizą (commit w git). Korekta Holma dotyczy testów głównych, a FDR (BH) analiz wrażliwości. Analizy post hoc są wyraźnie oznaczone i nie zmieniają wniosków głównych.

**12. Jak sprawdziłeś poprawność obliczeń?**
I Morana i ρ odtworzyłem niezależną biblioteką (esda/libpysal) i drugą implementacją; wyniki są identyczne do precyzji numerycznej. Kod ma 28 testów jednostkowych i 5 testów przeglądarkowych aplikacji.

**13. Rola SI?**
Narzędzia SI (Claude) pomogły w kodzie, przeglądzie literatury, rycinach i redakcji. Nie generowały danych ani obrazów wyników. Deklaracja jest na plakacie; wszystko zweryfikowałem.

**14. Co dalej?**
Więcej białek i testów, modelowanie współzmiennych (konserwacja, interfejsy), struktury eksperymentalne tam, gdzie są dostępne, oraz analiza kierunku rozbieżności (wynik ze znakiem).
