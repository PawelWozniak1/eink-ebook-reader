# Dzielnik napięcia do pomiaru baterii

Bez tej płytki czytnik działa normalnie, tylko nie pokazuje stanu baterii. Z nią w menu biblioteki widać procent naładowania albo błyskawicę podczas ładowania, a przy rozładowanej baterii (ok. 3,3 V) czytnik sam się usypia. Kod jest w [`firmware/czytnik/bateria.ino`](../firmware/czytnik/bateria.ino).

## Po co dzielnik

Bateria ma do 4,2 V, a USB 5 V. Wejście ADC w ESP32-S3 przyjmuje maksymalnie ok. 3,1 V, więc napięcie trzeba podzielić na pół. Robią to dwa jednakowe rezystory połączone szeregowo.

```
   wejście
      │
    [100k]   górny
      │
      ├──────► GPIO        połowa napięcia
      │
    [100k]   dolny
      │
     GND
```

Potrzebne są dwa takie dzielniki:

| Dzielnik | Wejście | Wyjście | Co mierzy |
|---|---|---|---|
| bateria | TP4056 **OUT+** | **GPIO1** | napięcie baterii (1,6–2,1 V na pinie) |
| ładowarka | TP4056 **IN+** (5 V z USB) | **GPIO2** | czy ładowarka jest wpięta (ok. 2,5 V albo 0 V) |

## Części

- 4 rezystory 100 kΩ, 1/4 W, THT. Pasuje też inna wartość w zakresie ok. 47k–470k, byle w parze były dwie jednakowe sztuki. Przy rezystorach 5% kup 8 sztuk i dobierz pary multimetrem.
- Kondensator ceramiczny 100 nF (nadruk `104`), uspokaja odczyt ADC.
- Kawałek płytki uniwersalnej, raster 2,54 mm, ok. 2×2 cm (najlepiej dwustronnej, z metalizowanymi otworami).

Nie używaj 1 kΩ ani innych małych wartości. Dzielnik baterii pobiera prąd cały czas, także w uśpieniu: 2×100 kΩ to ok. 20 µA, a 2×1 kΩ to ok. 2 mA, które rozładowałyby baterię w kilka tygodni.

## Ułożenie na płytce

```
   5V (z IN+)          VBAT (z OUT+)
       │                    │
     [R3]                 [R1]
       │                    │
       ●──┐              ┌──●──[C]──┐
       │  │              │  │       │
     [R4] │              │ [R2]     │
       │  │              │  │       │
   ····●··│··············│··●·······●···· GND (od spodu płytki) ──► GND ESP
          ▼              ▼
        GPIO2          GPIO1
```

1. Wlutuj R1 nad R2 i R3 nad R4, w dwóch kolumnach. Wspólna nóżka w każdej parze to środek dzielnika.
2. Kondensator wlutuj między środek dzielnika baterii (R1/R2) a masę. Nie ma polaryzacji.
3. Dolne końce R2, R4 i kondensatora połącz razem jako masę. Poprowadź ją od spodu płytki, wtedy nie krzyżuje się z odczepami do GPIO.
4. Płytkę przyklej tuż obok pinów 1 i 2 ESP. Przewody do GPIO mają być krótkie, bo rezystory 100 kΩ mają dużą impedancję i długi przewód zbiera zakłócenia. Długie mogą być przewody wejściowe z TP4056.

## Sprawdzenie przed podłączeniem do ESP

Najpierw przylutuj tylko wejścia i masę, a przewodów do GPIO jeszcze nie. Zmierz multimetrem względem GND:

- środek R1/R2: połowa napięcia baterii, czyli ok. 1,6–2,1 V,
- środek R3/R4: ok. 2,5 V przy wpiętej ładowarce, 0 V bez niej.

Jeśli zobaczysz ok. 4 V albo 5 V, coś jest źle połączone. Takie napięcie spali pin ESP, więc najpierw znajdź błąd. Gdy wartości się zgadzają, dolutuj przewody do GPIO1 i GPIO2.

## Pierwsze uruchomienie

Wgraj program i wejdź do menu. Obok napisu „Biblioteka” powinna być ikona baterii z procentem. Po wpięciu ładowarki ekran sam się odświeży i pojawi się błyskawica z napisem `ładuje`, a po naładowaniu `pełna`.

## Wersja 2: dzielniki + tranzystor podświetlenia (11 × 8 oczek)

Rysunek: `hardware/plytka/plytka_dzielnika.png` (skrypt `plytka_dzielnika.py`). Gniazdo na klapce ma w środku
30,8 × 20,8 mm, więc płytka może mieć najwyżej ok. 30,5 × 20,5 mm. 11 × 8 oczek to 27,9 × 20,3 mm.

Oczka liczymy od strony elementów, z płytką ułożoną jak w czytniku: kolumny 1–11 od lewej (lewa krawędź przy
lewej ściance, gdzie wychodzą przewody paska LED), rzędy A–H od góry (góra w stronę TP4056).

| Część | Oczka |
|---|---|
| szyna VBAT (mostek od spodu) | A1–A8, **A9 puste** |
| szyna GND (mostek od spodu) | H1–H11 |
| R1 100k | A8–D8 |
| R2 100k | E8–H8, mostki D8–E8 i D8–D7–C7 |
| C 100 nF | D7–F7, mostek F7–G7–H7 |
| R3 100k | A10–D10, mostek A10–A11 |
| R4 100k | E10–H10, mostki D10–E10–E11 |
| tranzystor BC337-40 | C = F2, B = F3, E = F4; mostki F1–F2 i F4–G4–H4 |
| R5 100k (baza do GND) | E5–H5, mostki F3–E3–E4–E5 (E4 nie łączy się z F4!) |
| 470 Ω 0805 (nadruk 471, może być 330 Ω–1 kΩ) | na oczkach D3 i E3, mostek C3–D3 |

| Przewód | Oczko |
|---|---|
| + z paska LED (czerwony) | A1 |
| − z paska LED (czarny) | F1 |
| TP4056 OUT+ (VBAT) | A6 |
| TP4056 IN+ (5 V) | A11 |
| GPIO1 | C7 |
| GPIO2 | E11 |
| GPIO13 | C3 |
| GND do ESP | H11 |

Kolejność: przytnij i dopasuj płytkę do gniazda, zrób szyny i mostki, wlutuj rezystory 100k (płasko, nóżki zagięte
tuż przy korpusie, bo rozstaw to 3 oczka), kondensator, tranzystor, na końcu 0805 i przewody.

BC337: trzymając go płaską stroną do siebie, nóżkami w dół, masz od lewej C, B, E. Tak stoi, patrząc od rzędu H:
płaska strona w stronę rzędu H, C w F2. Wciśnij nisko i połóż go płaską stroną na płytkę, w stronę rzędu H (nie wyżej niż ok. 6 mm).

**Sprawdzenie, bez podłączania do ESP:**

- szyna VBAT – GND: nie może być zwarcia; środek R1/R2 (D7) – GND: ok. 50–100 kΩ;
- B (F3) – GND: ok. 100 kΩ; C (F2) – E (F4): przerwa (OL) w obie strony;
- po podłączeniu TP4056 i paska: przewód GPIO13 dotknięty do 3,3 V → pasek świeci, odsunięty → gaśnie;
- napięcia na D7 i E11 jak w sekcji „Sprawdzenie przed podłączeniem do ESP”. Dopiero potem GPIO1, GPIO2 i GPIO13 do ESP.
