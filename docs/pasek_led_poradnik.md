# Pasek z diodami do podświetlenia: jak go zrobić

Pasek stoi pionowo w kanale przy lewej ściance obudowy, a diody świecą w krawędź płytki LGP.

- **Rysunki z wymiarami do oglądania na ekranie:** `hardware/frontlight/pasek_wymiary.pdf` (3 strony: cały pasek,
  jeden szczebel z bliska, tabela z położeniem wszystkiego)
- podgląd: `hardware/frontlight/pasek_gotowy.png`
- szablon 1:1, gdyby dało się wydrukować: `hardware/frontlight/pasek_szablon_1do1.pdf`

Wymiary pochodzą z `hardware/case/czytnik_eink.scad`. Po zmianie uruchom `python pasek_gotowy.py` w `hardware/frontlight/`.

![pasek](../hardware/frontlight/pasek_gotowy.png)

## Jak to działa

Miedź na pasku dzielisz nacięciami na trzy poziome pasy:

- **pas „−”** na dole (0–0,5 mm)
- **środkowy pas** (0,5–3,5 mm), pocięty krótkimi nacięciami pionowymi na kawałki: przy każdej diodzie
  **segment katody** i **wyspa**
- **pas „+”** na górze (3,5–4,1 mm)

Prąd płynie tak: pas „+” → rezystor (stoi pionowo, w poprzek górnego nacięcia) → wyspa → dioda (anoda → katoda)
→ segment katody → **kropla cyny** przez dolne nacięcie → pas „−”.

Wszystkie nacięcia są proste: dwa długie na całej długości i po dwa krótkie, pionowe, przy każdej diodzie.

## Wymiary w skrócie

| co | ile |
|---|---|
| pasek (laminat jednostronny 1,1 mm) | **160,2 × 4,1 mm** |
| diody | 18 szt., 3,6 × 2,7 × 0,8 mm, okienko świecące 1,8 × 1,5 |
| rezystory | 18 szt., 0805, **100 Ω** (nadruk „101”) |
| rozstaw diod | **8,85 mm**, środek pierwszej diody 4,0 mm od lewego końca |
| nacięcie długie A | **0,5 mm** od dolnej krawędzi, na całej długości |
| nacięcie długie B | **3,5 mm** od dolnej krawędzi, na całej długości |
| nacięcia krótkie (od A do B) | **pod środkiem diody** i **4,1 mm dalej** |
| dioda | od 0,6 do 3,3 mm wysokości, od −1,8 do +1,8 mm od środka |
| rezystor (stoi pionowo) | od 2,1 do 4,1 mm wysokości, od +2,3 do +3,55 mm od środka diody |
| kropla cyny | 2,25 mm na lewo od środka diody, na nacięciu A |

Dolne 0,8 mm paska wchodzi w rowek w dnie kanału. Dzięki temu dioda zaczyna się 0,2 mm poniżej
płytki, a jej okienko świecące wypada na wysokości 0,4–1,9 mm, czyli całe na krawędzi płytki 2 mm.

## Co przygotować

- laminat jednostronny 1,1 mm (taki masz; model jest pod niego), co najmniej 165 mm długości
- 18 diod + kilka zapasowych, 18 rezystorów 100 Ω 0805
- nożyk (najlepiej skalpel), metalowa linijka, suwmiarka, mała ekierka
- lutownica z cienkim grotem, cyna 0,5 mm, topnik, pęseta
- miernik z testem diod (symbol diody) i ciągłości
- przewód kynar 30 AWG: czerwony i czarny
- papier ścierny ok. 400, alkohol izopropylowy do czyszczenia

## Krok 1: wytnij pasek

1. Zaznacz na laminacie prostokąt **160,2 × 4,1 mm**, z zapasem na długość. Dokładną długość dotniesz na końcu.
2. Wzdłuż metalowej linijki natnij laminat nożykiem 8–10 razy z jednej strony i kilka razy z drugiej, w tym samym miejscu.
3. Połóż laminat nacięciem na krawędzi stołu i przełam. Zrób to samo z drugą długą krawędzią.
4. Wyrównaj krawędzie papierem ściernym położonym na płasko na stole. Sprawdź suwmiarką: **4,1 mm ± 0,1**.
5. Przytnij pasek na długość 160,2 mm i przymierz go w kanale wydrukowanej ramki, między klockami na końcach.
6. Wyczyść miedź papierem ściernym i alkoholem.

Dolna krawędź paska jest od teraz bazą dla wszystkich wysokości, a lewy koniec bazą dla odległości.
Zaznacz markerem na gołym laminacie (od spodu), który koniec jest lewy, a która krawędź dolna.

## Krok 2: dwa długie nacięcia

1. Rozsuń suwmiarkę na **0,5 mm** i zablokuj. Oprzyj jedną szczękę o dolną krawędź paska, a czubkiem drugiej
   przeciągnij po miedzi na całej długości. Powstanie rysa równoległa do krawędzi.
2. To samo na **3,5 mm**.
3. Pogłęb obie rysy nożykiem przy linijce, 3–4 razy, aż przetniesz miedź do gołego laminatu.
4. Najpewniej będzie zrobić przy każdej rysie drugą, równoległą, i wydłubać miedź pomiędzy nimi. Drugą rysę rób
   **od strony środkowego pasa** (dla A: na 0,7–0,8 mm, dla B: na 3,2–3,3 mm), żeby nie zwęzić pasów „−” i „+”.

## Krok 3: krótkie nacięcia pionowe

Przy każdej diodzie są dwa: **pod środkiem diody** i **4,1 mm dalej**. Tnij je tylko między nacięciami A i B,
nie przecinaj pasów „−” i „+”. Odległości od lewego końca paska:

| dioda | nacięcie 1 (środek diody) | nacięcie 2 |
|---|---|---|
| 1 | 4,0 | 8,1 |
| 2 | 12,9 | 17,0 |
| 3 | 21,7 | 25,8 |
| 4 | 30,6 | 34,7 |
| 5 | 39,4 | 43,5 |
| 6 | 48,3 | 52,4 |
| 7 | 57,1 | 61,2 |
| 8 | 66,0 | 70,1 |
| 9 | 74,8 | 78,9 |
| 10 | 83,7 | 87,8 |
| 11 | 92,5 | 96,6 |
| 12 | 101,4 | 105,5 |
| 13 | 110,2 | 114,3 |
| 14 | 119,1 | 123,2 |
| 15 | 127,9 | 132,0 |
| 16 | 136,8 | 140,9 |
| 17 | 145,6 | 149,7 |
| 18 | 154,5 | 158,6 |

1. Zaznacz wszystkie punkty rysikiem na dolnej krawędzi, mierząc zawsze **od lewego końca** suwmiarką z głębokościomierzem
   lub szczękami, a nie od poprzedniej kreski, żeby błędy się nie sumowały.
2. Przyłóż ekierkę do dolnej krawędzi i natnij krótką kreskę pionową od rysy A do rysy B.
3. Przejdź każdą kreskę 2–3 razy, do gołego laminatu.

## Krok 4: sprawdź miernikiem, zanim cokolwiek przylutujesz

Ustaw miernik na ciągłość (piszczy przy zwarciu):

| między | ma być |
|---|---|
| pas „+” a pas „−” | **cisza** |
| pas „+” a środkowy pas (kilka kawałków) | cisza |
| pas „−” a środkowy pas (kilka kawałków) | cisza |
| wyspa a sąsiedni segment katody (po obu stronach) | cisza |

Gdzie jest zwarcie, popraw nacięcie. Później, z przylutowanymi częściami, trudno to znaleźć.

## Krok 5: rezystory (stoją pionowo)

1. Rezystor stoi **w poprzek nacięcia B**: dolny pad na wyspie, górny na pasie „+”. Leży 2,3–3,55 mm za środkiem
   diody, czyli między nacięciem 1 a nacięciem 2 (patrz tabela na str. 3 w `pasek_wymiary.pdf`).
2. Górna krawędź rezystora równo z górną krawędzią paska (4,1 mm), więc dolna wypada na 2,1 mm.
3. Posmaruj topnikiem, pocynuj miedź pod górnym padem, połóż rezystor pęsetą, przygrzej. Potem przylutuj dolny pad.
4. Nadruk **101** = 100 Ω. Rezystory nie mają kierunku. Miernikiem między wyspą a pasem „+” powinno wyjść ok. 100 Ω.

## Krok 6: diody

1. **Najpierw znajdź katodę.** Ustaw miernik na test diod. Czerwony przewód na jeden pad, czarny na drugi.
   Gdy dioda słabo zaświeci, czarny przewód dotyka **katody (K)**. Zapamiętaj znacznik na obudowie (ścięty róg,
   kreska, zielony punkt) i sprawdź, czy wszystkie diody mają go w tym samym miejscu.
2. Dioda leży **wzdłuż paska, środkiem dokładnie nad nacięciem 1**. Lewy pad (katoda) na segmencie katody,
   prawy (anoda) na wyspie.
3. Okienkiem świecącym **na zewnątrz**, od paska. Po zamontowaniu ta strona patrzy w krawędź płytki.
4. **Wysokość ma znaczenie:** dolna krawędź diody 0,6 mm od dolnej krawędzi paska, czyli tuż nad nacięciem A,
   ale go nie zasłaniając. Wtedy okienko trafi w środek grubości płytki.
5. Lutuj szybko: grot ok. 300 °C, najwyżej 2–3 s na pad. Dioda przegrzana świeci słabiej albo wcale.

## Krok 7: krople cyny (katody do pasa „−”)

1. Przy każdej diodzie, ok. **2,25 mm na lewo od jej środka** (tuż obok lewego pada diody), połóż kroplę cyny
   **na nacięciu A**, tak żeby połączyła segment katody nad nacięciem z pasem „−” pod nim.
2. Najłatwiej: topnik na nacięcie, odrobina cyny na grot i jedno krótkie dotknięcie w poprzek nacięcia.
3. Kropla nie może być wyższa niż dioda (0,8 mm) i nie może sięgać do nacięcia 2 ani pod wyspę.
4. Sprawdź miernikiem: segment katody i pas „−” teraz piszczą, a **wyspa i pas „−” dalej nie**.

## Krok 8: test

1. Podłącz pasek do akumulatora albo zasilacza **3,5–4,2 V**: plus do pasa „+”, minus do pasa „−”.
2. Wszystkie 18 diod powinno świecić równo.
3. Jeśli któraś nie świeci, sprawdź po kolei: odwrotnie przylutowana dioda, brak kropli cyny, zimny lut, zwarcie
   przez cynę między wyspą a pasem, nacięcie, które nie przecięło miedzi.

## Krok 9: przewody

Rysunek: `hardware/frontlight/przewody_podswietlenia.png` (skrypt `przewody_podswietlenia.py`).

Przelot na przewody jest w listwie **na środku paska**, na wysokości płytki z dzielnikami, a nie na końcu.
Przewody wychodzą z paska prosto do tyłu, przez przelot, i od razu trafiają na płytkę z dzielnikami.

1. Miejsce: **między diodą 8 a 9** (licząc od lewego końca paska, który w obudowie jest na dole czytnika),
   ok. **71–75 mm** od lewego końca. Przyłóż listwę do paska i sprawdź, czy wypada pod przelotem.
2. **Czarny („−”)**: lut na kawałku środkowego pasa przy katodzie diody 9 (ok. 71,5 mm). Ten kawałek jest już
   połączony z pasem „−” kroplą cyny. Izolacja musi zaczynać się tuż nad lutem, **przed pasem „+”**, bo goły drut
   na pasie „+” to zwarcie.
3. **Czerwony („+”)**: lut na górnym pasie „+” ok. 74 mm.
4. Luty płaskie, nie grubsze niż dioda, i nie na okienku diody 9. Przewody wyprowadź prosto do góry, od strony diod
   jest tylko ok. 1,3 mm miejsca (najlepszy kynar 30 AWG; kabelek dupont zmieści się na styk).
5. Długość ok. 3–4 cm. Czerwony → **VBAT na płytce z dzielnikami** (góra R1, tam gdzie dochodzi OUT+ z TP4056).
   Czarny → GND na płytce z dzielnikami, a po dołożeniu tranzystora → AO3400 nóżka 3 (D).

## Krok 10: montaż w obudowie

1. Wstaw pasek do kanału **stroną z diodami do płytki**, gołym laminatem do żeberka przy ściance.
2. Dolna krawędź paska (pas „−”) wchodzi w rowek w dnie kanału. Dociśnij, aż pasek oprze się o dno rowka.
3. Przewody między diodą 8 a 9 muszą wypaść pod przelotem w listwie.
4. Połóż płytkę LGP i dosuń ją do klocków na końcach kanału. Diody mają stać 0,1 mm od krawędzi płytki,
   nie dotykać jej.
5. Załóż listwę. Wycięcie od spodu listwy przykrywa górę paska.
6. Włącz podświetlenie po ciemku i sprawdź, czy przy lewej krawędzi ekranu nie widać jasnych plam
   naprzeciw diod.
