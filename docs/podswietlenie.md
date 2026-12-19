# Podświetlenie ekranu: stan prac

Ostatnia aktualizacja: 27.11.2026. Gałąź `podswietlenie-i-narozniki`.

## Jak to działa

Przed ekranem leży przezroczysta płytka z pleksi (LGP, 121 × 170 × 2 mm) z wygrawerowanymi kropkami.
Wzdłuż lewej krawędzi, pod ramką, stoi wąski pasek z diodami, które świecą w bok płytki. Światło
rozchodzi się w płytce, odbija od kropek i pada na ekran.

## Co już jest zrobione

- **Model obudowy** (`hardware/case/czytnik_eink.scad`, commit `4a872a2`):
  - płytka LGP zamiast szybki, obudowa grubsza o 1 mm (17,3 mm);
  - kanał na pasek z diodami przy lewej ściance, klocki-ograniczniki na końcach kanału;
  - listwa w lewym pasie jako osobna część (`part = "listwa"`), kładziona na płytkę i pasek;
  - 4 narożniki w kształcie L wokół joysticka i SET/RST (`part = "gorki"`), żeby odłożony
    czytnik nie wciskał grzybka. Wklejane w płytkie gniazda w klapce.
- **Wzór kropek dla grawerowni**: `hardware/frontlight/generuj_lgp.py` (warianty A, B, C).
- **Rysunki**: `hardware/frontlight/wizualizacja_podswietlenia.png`, `montaz_podswietlenia.png`.
- **Podgląd 3D narożników**: https://claude.ai/artifact/Lu6GsVvRT8Jv2fFcRt8q6t

## Ważna zmiana: zwykłe diody na stojącym pasku

Diod bocznych (3806, 335) nie da się szybko kupić w Polsce, z AliExpress idą ok. 2 miesiące.
Dlatego bierzemy **zwykłe diody 0805 świecące do góry**, a pasek z laminatu **stoi pionowo**
w kanale, więc diody patrzą prosto w krawędź płytki. Diody lutujesz przy samej dolnej krawędzi
paska, żeby wypadły na wysokości płytki. Rezystory idą nad diodami.

**Zmiana 25.11:** przyszłe diody mają ok. 3,0 × 2,2 mm (to nie 0805), więc **leżą wzdłuż paska**:
2,2 mm wysokości ≈ grubość płytki, pady po bokach. Pasek ma 160 × 3,5 mm. Pas „−” biegnie
przy dolnej krawędzi i wchodzi w **rowek 0,6 mm w dnie kanału**, dzięki czemu dół diody jest
równo z dołem płytki. Na górze jest pas „+”, a przy każdej diodzie trzy segmenty: „−” (katoda),
wyspa (anoda + rezystor 100 Ω), „+” (drugi pad rezystora).
Rysunek: `hardware/frontlight/pasek_gotowy.png`, szablon 1:1 do druku: `pasek_szablon_1do1.pdf`
(skrypt `pasek_gotowy.py`). Starszy rysunek `pasek_z_bliska.png` (0805 pionowo) jest nieaktualny.

**Zmiana 26.11: duże diody 3,6 × 2,7 × 0,8 mm** (okienko świecące 1,8 × 1,5), **18 szt. co 8,85 mm**,
rezystory **100 Ω** 0805. Dioda schodzi 0,2 mm poniżej dna kanału, więc okienko trafia w krawędź płytki na
wysokości 0,4–1,9 mm. Rowek w dnie kanału ma 0,8 mm i sięga od żeberka do płytki (mieści pas „−” i dół diod),
pasek ma 160,2 × 4,1 mm, wycięcie w listwie 1,3 mm. **Instrukcja krok po kroku: `docs/pasek_led_poradnik.md`.**
Pasek ma **proste nacięcia** (2 długie + 2 krótkie przy każdej diodzie), katody łączą się z pasem „−” kroplą cyny, a rezystory stoją pionowo. Wymiary na ekran: `hardware/frontlight/pasek_wymiary.pdf`.

Model obudowy ma **żeberko ok. 1,9 mm drukowane razem z ramką**: pasek opiera się o nie plecami,
więc diody stoją tuż przy krawędzi płytki. Rowek pod pas „−” i wycięcie 0,9 mm w listwie na górę
paska są w modelu. Grubość laminatu i diody z lutem (`led_pcb_t`, `led_t`) zmierz i wpisz,
bo od nich zależy szerokość żeberka.

**Zmiana 27.11: pasek złożony** (18 diod świeci). Zmierzony: 160 × 4,5 mm, 2,2 mm grubości w najgrubszym miejscu. W modelu `led_t = 1.1` (dioda z lutem), więc żeberko ma 1,13 mm. Wyżej niż **4,2 mm** pasek nie wejdzie pod listwę, dlatego górną krawędź (pas „+”) trzeba zeszlifować do 4,2 mm (`strip_h = 4.2`, wycięcie w listwie 1,4 mm). Pliki `czytnik_przod` i `czytnik_listwa` (STL/3MF) wygenerowane na nowo.

## Zamówienia

| Co | Ile | Gdzie | Stan |
|---|---|---|---|
| Płytki LGP 121 × 170 × 2 mm, wariant A, B i C | po 1 szt. | firma od graweru, 150 zł za 3 szt. | w trakcie |
| Dioda LED SMD 0805 biała, 700 mcd, 3,05 V (LED-00457) | 2 paczki = 20 szt. | Botland | do zamówienia |
| Rezystor SMD 0805 **100 Ω** (z zestawu, 25 szt.; 68 Ω byłoby jaśniej, ale zestaw go nie ma) | 18 + 1 do bramki | zestaw 0805 | jest |
| Tranzystor BC337-40 (NPN, TO-92), zamiast AO3400 | 1 | | jest |
| ~~Przejściówka SOT-23 → goldpin~~ | | | niepotrzebna (BC337 jest przewlekany) |
| Laminat jednostronny 0,5–0,8 mm, **min. 165 mm długości** | 1 arkusz | Botland / Allegro | do zamówienia |
| Przewód kynar 30 AWG, czerwony i czarny | kilka metrów | Botland / Allegro | do zamówienia |
| Topnik, klej CA, cienka taśma dwustronna | po 1 | | do zamówienia |
| Filament czarny (ramka, listwa, narożniki) | | | jeśli brak |

**Już masz:** rezystor 100 kΩ, użyty z bramki tranzystora do GND. Kondensator 470 µF nie jest potrzebny.

**Do płytek z firmą ustalić:** pleksi wylewana (GS), przezroczysta, 2 mm; grawer tylko płytkie
kropki, dokładnie jak w pliku (rysunki są lustrzane, od strony graweru); zdjąć folię przed graweremem;
lewa długa krawędź (od diod) gładka i błyszcząca.

## Połączenia

- 18 diod co ok. 9 mm (`led_n = 18`). Każda dioda ma swój rezystor **100 Ω** (ok. 11 mA przy pełnym akumulatorze, ok. 210 mA na cały pasek przy 100%). Wszystkie pary rezystor + dioda są połączone **równolegle**
  między dwiema ścieżkami paska, jak szczeble drabiny (nie jedna za drugą).
- Czerwony przewód z paska („+”) → **VBAT na płytce z dzielnikami** (góra R1, to ten sam punkt co TP4056 OUT+). Prowadzenie: `hardware/frontlight/przewody_podswietlenia.png`.
- Czarny przewód z paska („−”) → **kolektor (C)** tranzystora BC337-40 (zamiast AO3400, który był w planie).
- Emiter (E) → **GND**.
- ESP32 **GPIO13** → rezystor **470 Ω** → **baza (B)**.
- Baza (B) → rezystor **100 kΩ** → GND. Układ płytki: `hardware/plytka/plytka_dzielnika.png`.
- Tranzystor i jego rezystory lutujesz na płytce z dzielnikami, obok ESP32.

## Sterowanie (zrobione w programie 28.11)

Przytrzymanie RST ok. 0,8 s (na każdym ekranie) przełącza podświetlenie: wył. → 25% → 50% → 100% → wył.
Światło zmienia się od razu, bez odświeżania ekranu. Krótkie wciśnięcie RST (po puszczeniu) dalej zmienia
czcionkę. Jasność jest zapamiętywana. W czasie snu światło jest zgaszone, a po obudzeniu wraca ostatnia jasność.
PWM 20 kHz na GPIO13, jasność z korektą dla oka (wypełnienie = jasność^2,2).

## Następne kroki

**Stan na 28.11:** pasek złożony, 18 diod świeci. Model obudowy dopasowany do paska (4,2 × 2,2 mm),
program z regulacją jasności gotowy (nie testowany na sprzęcie). Zamiast AO3400 używamy BC337-40, który już jest.

1. Zeszlifować górną krawędź paska z 4,5 do 4,2 mm.
2. Przewody do paska: czarny na kawałku przy katodzie diody 9 (ok. 71,5 mm od dolnego końca), czerwony na pasie „+”
   (ok. 74 mm); rysunek `hardware/frontlight/przewody_podswietlenia.png`, opis w `docs/pasek_led_poradnik.md` (krok 9).
3. Nowa płytka z dzielnikami + BC337, 11 × 8 oczek z płytki 17 × 10: `hardware/plytka/plytka_dzielnika.png`,
   tabela oczek w `docs/dzielnik_baterii.md` („Wersja 2”). Potrzebny rezystor 0805 470 Ω (330 Ω–1 kΩ) do bazy.
4. Test: GPIO13 dotknięty do 3,3 V zapala pasek; potem wgrać program, przytrzymać RST.
5. Gdy przyjdą płytki LGP: zmierzyć szerokość, długość i grubość, wpisać `lgp_w`, `lgp_h`, `glass_t`
   (na szerokość jest tylko 0,1 mm luzu), wygenerować STL/3MF. Nie docinać płytek, najwyżej prawą krawędź.
6. ~~Przerobić model pod stojący pasek~~ (23.11), ~~złożyć pasek~~ (27.11), ~~program PWM na GPIO13~~ (28.11).

## Odrzucone (żeby do tego nie wracać)

- Diody 3528, 5050, 5630, 5730, 5060: za duże na płytkę 2 mm.
- Diody 0805 15–45 mcd: za słabe (kontrolki).
- Zwykła taśma LED bokiem: za szeroka, diody większe niż płytka, zwykle 12/24 V.
- Diody boczne z DigiKey: tylko rolki po 5000 szt.
- Osłona grzybka: podkowa, zamknięta ramka, schowany grzybek (+1 mm obudowy), gumowe odbojniki,
  łuki blisko grzybka. Zostały narożniki L.
