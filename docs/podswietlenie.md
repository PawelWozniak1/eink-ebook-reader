# Podświetlenie ekranu: stan prac

Ostatnia aktualizacja: 23.11.2026. Gałąź `podswietlenie-i-narozniki`.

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

Diody 0805 lutujesz **pionowo** (2 mm = grubość płytki), a rezystory **obok** nich, nie nad nimi.
Rysunek z bliska: `hardware/frontlight/pasek_z_bliska.png`.

Model obudowy (23.11) jest już dostosowany do stojącego paska 160 × 3 mm z laminatu 0,6 mm. Wzdłuż
lewej ścianki jest **żeberko 1,9 mm drukowane razem z ramką**: pasek opiera się o nie plecami, więc
diody stoją tuż przy krawędzi płytki i nie trzeba podkładać taśmy. W listwie jest wycięcie 1 mm
na wystającą górę paska. Grubość laminatu i diody z lutem (`led_pcb_t`, `led_t`) zmierz i wpisz,
bo od nich zależy szerokość żeberka.

## Zamówienia

| Co | Ile | Gdzie | Stan |
|---|---|---|---|
| Płytki LGP 121 × 170 × 2 mm, wariant A, B i C | po 1 szt. | firma od graweru, 150 zł za 3 szt. | w trakcie |
| Dioda LED SMD 0805 biała, 700 mcd, 3,05 V (LED-00457) | 2 paczki = 20 szt. | Botland | do zamówienia |
| Rezystor SMD 0805 **68 Ω** (może być 82 Ω lub 100 Ω) | ok. 20 szt. | Botland nie ma: zestaw 0805 albo Allegro | do zamówienia |
| Tranzystor AO3400 (MOSFET N, SOT-23) | kilka | Botland / Allegro | do zamówienia |
| Przejściówka SOT-23 → goldpin | 2–5 | Botland / Allegro | do zamówienia |
| Laminat jednostronny 0,5–0,8 mm, **min. 165 mm długości** | 1 arkusz | Botland / Allegro | do zamówienia |
| Przewód kynar 30 AWG, czerwony i czarny | kilka metrów | Botland / Allegro | do zamówienia |
| Topnik, klej CA, cienka taśma dwustronna | po 1 | | do zamówienia |
| Filament czarny (ramka, listwa, narożniki) | | | jeśli brak |

**Już masz:** rezystor 100 kΩ, użyty z bramki tranzystora do GND. Kondensator 470 µF nie jest potrzebny.

**Do płytek z firmą ustalić:** pleksi wylewana (GS), przezroczysta, 2 mm; grawer tylko płytkie
kropki, dokładnie jak w pliku (rysunki są lustrzane, od strony graweru); zdjąć folię przed graweremem;
lewa długa krawędź (od diod) gładka i błyszcząca.

## Połączenia

- Każda dioda ma swój rezystor 68 Ω. Wszystkie pary rezystor + dioda są połączone **równolegle**
  między dwiema ścieżkami paska, jak szczeble drabiny (nie jedna za drugą).
- Czerwony przewód z paska („+”) → **TP4056 OUT+**.
- Czarny przewód z paska („−”) → **AO3400 nóżka 3 (D)**.
- AO3400 nóżka 2 (S) → **GND**.
- ESP32 **GPIO13** → rezystor 100 Ω (albo 68 Ω) → **AO3400 nóżka 1 (G)**.
- AO3400 nóżka 1 (G) → rezystor **100 kΩ** → GND.
- Tranzystor i jego rezystory lutujesz na płytce z dzielnikami, obok ESP32.

## Sterowanie (propozycja, do potwierdzenia)

Przytrzymanie RST ok. 1 s przełącza podświetlenie: wył. → 25% → 50% → 100% → wył. Krótkie
wciśnięcie RST dalej zmienia czcionkę. Jasność jest zapamiętywana, światło gaśnie przy uśpieniu.

## Następne kroki

1. Zamówić części z tabeli (Botland + rezystory 68 Ω z innego miejsca).
2. ~~Przerobić model pod stojący pasek~~ (zrobione 23.11: żeberko + wycięcie w listwie).
3. Gdy przyjdą płytki: zmierzyć szerokość, wysokość i grubość, wpisać `lgp_w`, `lgp_h`, `glass_t`,
   wygenerować STL/3MF (obecne pliki do druku są nieaktualne).
4. Złożyć pasek, najpierw jeden szczebel na próbę.
5. Program: regulacja jasności PWM na GPIO13.

## Odrzucone (żeby do tego nie wracać)

- Diody 3528, 5050, 5630, 5730, 5060: za duże na płytkę 2 mm.
- Diody 0805 15–45 mcd: za słabe (kontrolki).
- Zwykła taśma LED bokiem: za szeroka, diody większe niż płytka, zwykle 12/24 V.
- Diody boczne z DigiKey: tylko rolki po 5000 szt.
- Osłona grzybka: podkowa, zamknięta ramka, schowany grzybek (+1 mm obudowy), gumowe odbojniki,
  łuki blisko grzybka. Zostały narożniki L.
