// ============================================================
//  Obudowa czytnika DIY  —  e-Paper 7,5" Waveshare (800x480) w pionie
//  ESP32-S3, LiPo 405063, TP4056 USB-C, Pololu 3,3 V, joystick w klapce
//  Jednostki: mm
//
//  Uklad wspolrzednych: widok OD PRZODU (od strony ekranu), czytnik w pionie,
//  x w prawo, y w gore, z=0 to przednia powierzchnia, z rosnie do tylu.
//  Tasma FPC wychodzi z prawej krawedzi matrycy. Patrzysz jak przez ekran,
//  wiec uklad czesci jest taki sam jak na zdjeciu plytki od strony elementow.
//
//  Obrys = sam ekran + scianki. Cala elektronika miesci sie za matryca.
//
//  Czesci:
//    "front"    – przednia ramka ze sciankami (drukuj przodem do stolu)
//    "mid"      – plytka podporowa za panelem (0,8 mm)
//    "listwa"   – z podswietleniem: listwa w lewym pasie, kladziona na plytke LGP i diody
//    szybka     – pleksi przed matryca, docinasz sama (wymiar wypisuje echo);
//                 z podswietleniem to plytka LGP 121 x 170, a w lewym pasie stoja diody
//    "lid"      – tylna klapka z rantem, joystickiem i gniazdami na czesci
//    "gorki"    – 4 narozniki wokol grzybka i SET/RST na plecach (drukuj osobno, wklej w gniazda w klapce)
//    "all"      – podglad zlozenia z makietami czesci
//    "exploded" – podglad rozlozony,  "layout" – rozmieszczenie czesci na klapce
//    "closed"   – zamknieta obudowa
// ============================================================

part = "exploded"; // [front, mid, lid, all, exploded, layout]

/* [Panel e-ink w pionie — ZMIERZ swoj egzemplarz!] */
panel_w   = 111.2;   // krotszy bok (poziomo)
panel_h   = 170.2;   // dluzszy bok (pionowo)
panel_t   = 1.2;
aa_w      = 97.92;   // obszar aktywny
aa_h      = 163.2;
aa_left   = 2.7;     // od lewej krawedzi panelu do obszaru aktywnego
aa_bottom = 3.5;     // od dolnej krawedzi panelu do obszaru aktywnego
fpc_center_y = 85.1; // srodek tasmy FPC na prawej krawedzi, liczony od dolu panelu
fpc_w     = 32;      // szerokosc tasmy + zapas

/* [Obudowa] */
wall      = 2.0;   // grubosc scianek bocznych
clr       = 0.3;   // luz wokol panelu
fpc_gap   = 2.5;   // miejsce na zagiecie tasmy FPC (prawa strona)
center_aa = true;  // obraz na srodku obudowy: dodatkowy pas z lewej rownowazy szersza ramke matrycy od strony FPC
front_t   = 1.2;   // grubosc przodu (ramki)
glass_t   = 2.0;   // szybka przed matryca: plytka LGP 2 mm (bez podswietlenia: pleksi 1 mm, 0 = bez szybki)
glass_clr = 0.2;   // luz na grubosc szybki
pocket_t  = 1.4;   // gniazdo na panel (panel 1,2 + luz)
mid_t     = 0.8;   // plytka podporowa
cav       = 9.4;   // komora na elektronike: najglebiej siega joystick (slupki 7,3 + laminat 1,5 = 8,8 mm) + luz na luty
back_t    = 1.2;   // tylna scianka
corner_r  = 5;
front_round = 1.5; // zaokraglenie przedniej krawedzi obudowy (0 = ostra)
back_round  = 3.0; // zaokraglenie tylnej krawedzi: w reku czytnik wydaje sie cienszy
fit       = 0.15;  // luz pasowania rantu klapki
rim_t     = 1.2;   // grubosc rantu klapki
win_margin= 0.4;   // okno troche wieksze niz obszar aktywny
bevel     = 1.0;   // fazowanie okna od przodu

/* [Podswietlenie (front light) — plytka LGP + diody boczne w lewym pasie] */
frontlight = true;  // plytka LGP zamiast szybki, diody w lewym pasie obok niej
lgp_w     = 121;    // plytka LGP: zamowiony wymiar 121 x 170 x 2 (potwierdzone 29.11), jak w hardware/frontlight/generuj_lgp.py
lgp_h     = 170;
led_pcb_t = 1.1;    // laminat paska z diodami (zmierzony 1,1), pasek STOI pionowo w kanale
led_t     = 1.1;    // dioda z lutem nad laminatem: pasek w najgrubszym miejscu 2,2 (zmierzone 27.11) - 1,1 laminatu
led_size  = [3.6, 2.7];  // dioda lezy WZDLUZ paska: dlugosc (wzdluz) x wysokosc, pady po bokach
led_emit  = 1.5;    // wysokosc swiecacego okienka (1,8 x 1,5), na srodku diody: musi trafic w krawedz plytki
led_drop  = 0.2;    // dol diody ponizej dna kanalu: okienko wypada na wysokosci 0,4..1,9 mm plytki
groove_d  = 0.8;    // rowek w dnie kanalu: wchodzi w niego pas "-" paska i dol diody
strip_h   = 4.2;    // wysokosc paska: zmierzony 4,5, gora do zeszlifowania na 4,2 (wiecej nie wejdzie pod listwe)
strip_clr = 0.15;   // luz miedzy zeberkiem a paskiem
led_n     = 18;     // liczba diod na pasku (co ok. 9 mm)
stop_l    = 5;      // klocki na koncach kanalu: plytka opiera sie o nie, nie o diody
led_gap   = 0.1;    // odstep czola diody od krawedzi plytki
wire_slot = [1.8, 4];  // przelot na 2 przewody z kanalu diod do komory elektroniki

/* [Czesci — wymiary zmierzone suwmiarka, widok od przodu] */
esp_size = [27.95, 57.1];  esp_ant = 6.44;  // ESP32-S3 (laminat 1,6) + modul Wi-Fi wystajacy za koniec plytki
esp_h    = 4.67;       // razem z elementami; plaska strona lezy na klapce, bez otworow montazowych
esp_side = 6;          // wolne miejsce po bokach na przewody lutowane w piny
esp_stop = [2.5, 1.2]; // niskie scianki na krotkich koncach: dolna, gorna (pod modulem Wi-Fi, nie dotyka anteny)
bat_size = [49.5, 63.36]; bat_clr = 0.5; bat_h = 4.8;  // LiPo (bez ramki, na tasme dwustronna), przewody u gory z lewej
bat_wires = 5;         // miejsce nad bateria na zagiecie przewodow
hat_size = [30.35, 65.15];   // sterownik e-papieru
hat_lam  = 1.67;       // laminat HAT
hat_back = 3.72;       // strona od klapki: przewody, tyle wystaja pod laminat
hat_top  = 2.0;        // strona od ekranu po zdjeciu listwy 2x20 (Raspberry Pi): elementy SMD, zmierzone troche ponizej 2 mm
hat_holes = [[4.02, 3.41], [26.89, 3.41], [4.02, 61.36], [26.89, 61.36]];  // srodki otworow Ø2,99 (zewnetrzna krawedz z prawej)
hat_stand = 4.0;       // slupki HAT: przewody 3,72 + luz
pcb_screw   = [2.5, 5];  // HAT i joystick przykrecone do slupkow: wkret do plastiku M2,5 x 5 (leb ok. 5 mm)
pcb_pilot   = 2.0;       // otwor w slupku, w ktorym wkret sam nacina gwint
pcb_head_h  = 1.1;       // wysokosc lba wkretu (od strony ekranu); plaski leb albo stozkowy
pcb_head_d  = 5.0;       // srednica lba: okienka w plytce podporowej naprzeciw lbow wkretow joysticka
tp_size  = [27.85, 17.4];   // TP4056: sam laminat, gniazdo USB-C po prawej wystaje jeszcze 1 mm
tp_lam   = 0.9;  tp_usb_h = 3.22;  tp_usb_out = 1.0;   // gniazdo na wierzchu, na srodku krotszego boku
tp_raise = 0.8;        // podkladka pod TP4056: gniazdo na tej samej wysokosci co w poprzednim wydruku
pol_size = [16.5, 11.47]; pol_h = 2.3;   // Pololu S7V8F3, przewody lutowane zamiast pinow
div_size = [20, 30];   // plytka z dzielnikami (wersja 2, 8 x 11 oczek = 20,3 x 27,9) stoi pionowo, dluzszym bokiem w gore
div_gap  = 26.6;       // od dolnej krawedzi joysticka do gornej krawedzi plytki (zmierzone)
joy_size = [25.29, 41.48];  // modul joysticka bez pinow, przewody lutowane na dolnej krawedzi
joy_lam  = 1.5;

/* [Joystick w klapce — od lewego dolnego rogu plytki, widok od przodu (galka do tylu, przewody na dole)] */
// Zmierzone: hardware/case/guzik.png. Gora plytki to y = 41,48.
joy_holes = [[3.66, 14.3], [21.5, 14.3], [3.66, 37.55], [21.5, 37.55]];  // otwory montazowe Ø3,29
joy_stem  = [12.645, 21.98];  // os grzybka: na srodku, 19,5 mm od gory plytki
joy_hole  = 10.5;          // otwor na galke 8 mm + luz na przechylanie
joy_btns  = [[7.2, 32.98], [18.09, 32.98]];  // SET i RST: 7,2 mm od bokow, 8,5 mm od gory plytki
joy_knob_h = 11.7;         // wierzch galki nad powierzchnia plytki na slupkach (z wydruku: slupek 7,3 + klapka 1,32 + wystaje 3,08)
joy_out   = 3.2;           // ile galka wystaje ponad klapke: slupki 7,3 jak w wydruku (galka wystaje ok. 3 mm, wygodnie)

/* [Narozniki wokol sterowania: 4 zaokraglone narozniki wokol grzybka i SET/RST, zeby odlozony czytnik nie wciskal joysticka] */
arcs      = true;
arc_h     = 3.5;           // wysokosc nad plecami: wyzej niz grzybek (joy_out), zeby odlozony czytnik go nie wciskal
arc_w     = 2.8;           // szerokosc u podstawy
arc_top   = 1.0;           // plaski wierzch
arc_cr    = 1.5;           // promien zaokraglenia naroza od srodka (maly = prawie kat prosty)
arc_leg   = 1.6;           // proste ramie za zaokragleniem; ramie od rogu = arc_cr + arc_leg + arc_w/2
arc_m     = 0.7;           // odstep od otworu galki i latki nad SET/RST
arc_sink  = 0.3;           // plytkie gniazdo w klapce w ksztalcie naroznika: trafia na miejsce i sie nie obraca

joy_btn_h = 2.5;           // wierzch guzikow SET/RST nad laminatem (4,0 razem z laminatem)

/* [Klawisze SET/RST w klapce: sprezynujace jezyczki z popychaczem] */
key_w     = 6;             // szerokosc klawisza
key_len   = 6.5;           // dlugosc od zawiasu (w strone grzybka) do konca
key_slot  = 0.8;           // szczelina wokol klawisza
leather_t = 0.5;           // zaglebienie na latke ze skory nad klawiszami (0 = bez)

/* [Mocowanie klapki: haczyki u gory, sprezynujace zatrzaski po bokach, wkrety na dole] */
// Klapke zakladasz pod katem: najpierw gora (haczyki wchodza w kieszenie w gornej sciance),
// potem dociskasz dol (boczne zatrzaski klikaja) i wkrecasz 2 wkrety w dolnej sciance.
hook_n    = 3;      // haczyki na gornym rancie
hook_w    = 10;     // szerokosc haczyka
hook_p    = 0.9;    // ile haczyk wystaje poza rant (w sciane wchodzi o fit mniej)
hook_h    = 1.2;    // wysokosc haczyka; gorna (od plecow) sciana plaska = trzyma
hook_z0   = 1.0;    // od wolnego konca rantu do haczyka
snap_w    = 10;     // szerokosc sprezynujacego jezyczka w bocznym rancie
snap_p    = 0.9;    // ile zaczep wystaje poza rant
snap_t    = 0.9;    // grubosc jezyczka (rant 1,2 sciety od srodka, zeby sie uginal)
snap_slot = 0.6;    // szczeliny po bokach jezyczka
snap_l    = 8.5;    // dlugosc jezyczka od wolnego konca rantu
snap_catch = 30;    // kat sciany trzymajacej od poziomu: maly = mocniej trzyma, ale da sie wyciagnac

/* [Wkrety w dolnej sciance (jak w telefonie)] */
screws    = true;
screw_d   = 2.0;           // wkret samogwintujacy do plastiku M2 (np. 2 x 6 mm)
screw_pilot = 1.6;         // otwor w klocku klapki, w ktory wkret sam nacina gwint
screw_head = 4.0;          // srednica lba
screw_head_t = 1.0;        // zaglebienie na leb w sciance
boss      = [7, 6, 7];     // klocek na klapce: szerokosc, glebokosc od rantu, wysokosc

/* [Gniazdo USB-C ladowarki (ESP nie ma otworu: firmware przez Wi-Fi, OTA)] */
usb_w = 12.5;            // otwor na wtyczke (oslonka wtyczki ~12 x 6)
usb_h = 6.5;

$fn = 32;

joy_stand = joy_knob_h - joy_out - back_t;   // odstep plytki joysticka od klapki (wysokosc slupkow)

// ---------- wartosci wyliczone ----------
pad = center_aa ? panel_w - 2*aa_left - aa_w + fpc_gap : 0;  // ~10,4 mm
iw = panel_w + 2*clr + fpc_gap + pad;
ih = panel_h + 2*clr;
W  = iw + 2*wall;
H  = ih + 2*wall;
px = wall + clr + pad;           // panel – lewy dolny rog
py = wall + clr;
z_glass = front_t;                                         // szybka lezy na ramce
z_pan = front_t + (glass_t > 0 ? glass_t + glass_clr : 0);  // panel za szybka
z_mid = z_pan + pocket_t;
// szybka wypelnia cale wnetrze obok pasa z lewej, wiec nie przesuwa sie na boki;
// plytka LGP wchodzi w pas az do kanalu z diodami (pas = strefa mieszania swiatla)
glass_size = frontlight ? [lgp_w, lgp_h] : [W - 2*wall - (pad > 0 ? pad - clr : 0) - 0.2, ih - 0.2];
led_ch = iw - glass_size[0] - 0.1;   // kanal na pasek z diodami miedzy lewa scianka a plytka
rib_w = led_ch - led_gap - led_t - led_pcb_t - strip_clr;  // zeberko za paskiem: dopycha diody do plytki
notch_h = front_t - groove_d + strip_h + 0.2 - z_pan;                 // wyciecie w listwie na gore paska
z_cav = z_mid + mid_t;
z_lid = z_cav + cav;
T     = z_lid + back_t;
rim_in = wall + fit + rim_t;     // wewnetrzna krawedz rantu

// polozenie czesci (lewy dolny rog); prawa kolumna dosunieta do rantu
R = W - rim_in - 0.5;            // prawa granica miejsca na czesci
U = H - rim_in - 0.5;            // gorna granica
hat_pos = [R - hat_size[0], py + fpc_center_y - hat_size[1]/2];   // srodkiem na wysokosci FPC
// ESP jak najblizej srodka, ale tak, zeby prawe wtyki nie wchodzily na HAT
esp_pos = [min(W/2 - esp_size[0]/2, hat_pos[0] - 1.2 - 1 - esp_side - esp_size[0]), rim_in + 0.4];
tp_pos  = [W - rim_in - 0.3 - tp_usb_out - tp_size[0], U - tp_size[1]];  // czolo gniazda 0,3 mm od rantu
pol_pos = [R - pol_size[0], tp_pos[1] - 3 - pol_size[1]];
joy_pos = [rim_in + 1.3, U - joy_size[1]];   // 1,3: lewy naroznik przy SET nie wchodzi na zaokraglenie plecow
div_pos = [rim_in + 0.5, joy_pos[1] - div_gap - div_size[1]];  // przy lewej scianie, pod joystickiem
screw_x = [rim_in + 10, W - rim_in - 10];   // po obu stronach ESP, z dala od wtykow
screw_z = z_lid - boss[2]/2;
bat_pos = [joy_pos[0] + joy_size[0] + 0.5 + bat_clr, U - bat_wires - bat_size[1]];  // u gory, nad nia miejsce na przewody

// gniazda: [sciana, srodek wzdluz scianki, dlugosc, wysokosc srodka z]
usb_tp_z  = z_lid - tp_raise - tp_lam - tp_usb_h/2;    // TP4056 lezy laminatem na podkladce, gniazdo na wierzchu
ports = [
  ["r", tp_pos[1] + tp_size[1]/2, usb_w, usb_tp_z]               // TP4056: ladowanie
];

snaps = [ // boczne zatrzaski: [sciana, srodek wzdluz scianki]
  ["l", 32], ["l", H/2], ["l", H - 32],
  ["r", 32], ["r", hat_pos[1] + hat_size[1] + 9]
];
hook_x = [for (i = [1 : hook_n]) W * i / (hook_n + 1)];   // haczyki u gory
snap_z0 = z_cav + 0.5;                                     // poczatek skosu zaczepu
snap_top = snap_z0 + snap_p + 0.6 + (snap_p - fit) * tan(snap_catch);  // strop kieszeni: dociska klapke

// ---------- kontrola ukladu ----------
function box(p, s, m = 0) = [p[0] - m, p[1] - m, p[0] + s[0] + m, p[1] + s[1] + m];
function hit(a, b) = a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
loc = 1.2;  // ramka gniazda wystaje tyle poza czesc
footprints = [ // [nazwa, obrys czesci, obrys z ramka]
  ["ESP",      box([esp_pos[0] - esp_side, esp_pos[1]], [esp_size[0] + 2*esp_side, esp_size[1] + esp_ant]),
               box([esp_pos[0] - esp_side, esp_pos[1] - loc], [esp_size[0] + 2*esp_side, esp_size[1] + esp_ant + 2*loc])],
  ["dzielnik", box(div_pos, div_size), box(div_pos, div_size, loc)],
  ["HAT",      box(hat_pos, hat_size), box(hat_pos, hat_size, loc)],
  ["TP4056",   box(tp_pos, tp_size),   box(tp_pos, tp_size, loc)],
  ["Pololu",   box(pol_pos, pol_size), box(pol_pos, pol_size, loc)],
  ["bateria",  box(bat_pos, bat_size, bat_clr), box(bat_pos, bat_size, bat_clr)],
  ["joystick", box(joy_pos, joy_size), box(joy_pos, joy_size)],
  ["wkret lewy", box([screw_x[0] - boss[0]/2, rim_in], [boss[0], boss[1]]), box([screw_x[0] - boss[0]/2, rim_in], [boss[0], boss[1]], loc)],
  ["wkret prawy", box([screw_x[1] - boss[0]/2, rim_in], [boss[0], boss[1]]), box([screw_x[1] - boss[0]/2, rim_in], [boss[0], boss[1]], loc)]
];
for (i = [0 : len(footprints) - 1]) {
  f = footprints[i][1];
  assert(f[0] >= rim_in && f[1] >= rim_in && f[2] <= W - rim_in && f[3] <= H - rim_in,
         str(footprints[i][0], " wychodzi poza obudowe"));
  for (j = [i + 1 : len(footprints) - 1])
    if (j > i && j < len(footprints))
      assert(!hit(footprints[i][2], footprints[j][2]), str(footprints[i][0], " nachodzi na ", footprints[j][0]));
}
assert(joy_stand + joy_lam + 0.5 < cav, "Joystick za gleboko: zmniejsz joy_stand albo zwieksz cav");
assert(hat_stand >= hat_back + 0.2, "Slupki HAT za niskie: przewody pod plytka dotkna klapki");
assert(pcb_screw[1] - hat_lam + 0.5 <= hat_stand + back_t - 0.6, "Wkret HAT za dlugi: przebije klapke");
assert(hat_stand + hat_lam + max(hat_top, pcb_head_h) + 0.3 <= cav, "Leb wkretu HAT nie miesci sie w komorze");
assert(pcb_screw[1] - joy_lam + 0.5 <= joy_stand, "Wkret joysticka za dlugi");
assert(joy_stand + joy_lam + pcb_head_h + 0.2 <= cav + mid_t, "Leb wkretu joysticka nie miesci sie nawet w okienku plytki podporowej");
assert(hat_stand + hat_lam + hat_top + 0.3 <= cav, str("HAT nie miesci sie w komorze (", hat_stand + hat_lam + hat_top, " mm): zwieksz cav"));
assert(max(esp_h, bat_h, tp_raise + tp_lam + tp_usb_h, pol_h) + 0.3 <= cav, "Ktoras czesc za wysoka na komore");
echo(str("Komora ", cav, " mm: HAT ", hat_stand + hat_lam + hat_top, ", joystick ", joy_stand + joy_lam, ", bateria ", bat_h, ", ESP ", esp_h, " mm"));

key_pin = joy_stand - joy_btn_h - 0.2;   // dlugosc popychacza od spodu klapki do guzika
assert(key_pin >= 0.3, "Guziki SET/RST za wysokie: zmniejsz joy_btn_h albo zwieksz joy_stand");
echo(str("Popychacze SET/RST: ", key_pin, " mm"));
snap_strain = 1.5 * snap_t * snap_p / (snap_l * snap_l) * 100;
assert(snap_strain < 2, str("Jezyczek zatrzasku za sztywny (", snap_strain, "% odksztalcenia): dluzszy, ciensze albo mniejszy zaczep"));
assert(hook_p + 0.25 - fit < wall - 0.8, "Kieszen haczyka za gleboka: scianka bylaby za cienka");
echo(str("Klapka: ", hook_n, " haczyki u gory (", hook_p - fit, " mm w scianie), ", len(snaps), " zatrzaskow po bokach (",
         snap_p - fit, " mm, odksztalcenie ", snap_strain, "%), 2 wkrety na dole"));
echo(str("Wymiary zewnetrzne: ", W, " x ", H, " x ", T, " mm"));
if (glass_t > 0) echo(str(frontlight ? "Plytka LGP: " : "Szybka do wyciecia: ", glass_size[0], " x ", glass_size[1], " x ", glass_t, " mm"));
if (frontlight) {
  assert(glass_t > 0 && pad > 0, "Podswietlenie wymaga plytki (glass_t) i lewego pasa (center_aa)");
  assert(led_ch >= 3, str("Kanal na diody za waski (", led_ch, " mm): zmniejsz lgp_w"));
  assert(wall + led_ch < px + aa_left - win_margin, "Plytka nie siega pod okno");
  assert(rib_w >= 0.8, str("Zeberko za paskiem za cienkie do druku (", rib_w, " mm): cienszy laminat albo wezsza plytka"));
  assert(notch_h <= z_cav - z_pan - 0.8, "Pasek za wysoki: listwa nad nim bylaby za cienka");
  emit0 = -led_drop + (led_size[1] - led_emit)/2;   // dol okienka diody nad dnem kanalu
  assert(emit0 >= 0 && emit0 + led_emit <= glass_t, str("Okienko diody nie trafia w krawedz plytki (", emit0, "..", emit0 + led_emit, " mm): zmien led_drop"));
  assert(front_t - groove_d >= 0.399, "Pod rowkiem za cienka ramka");
  assert(groove_d - led_drop >= 0.499, "Pas \"-\" pod dioda za waski: poglebiaj rowek albo zmniejsz led_drop");
  assert((ih - 2*stop_l) / led_n <= 15, "Za duzy rozstaw diod: zwieksz led_n albo zmniejsz stop_l");
  echo(str("Pasek z diodami (stojacy, dolem w rowku ", groove_d, " mm): ", ih - 2*stop_l - 0.6, " x ", strip_h, " mm, laminat ", led_pcb_t, " mm, ", led_n,
           " diod co ", (ih - 2*stop_l) / led_n, " mm; zeberko ", rib_w, " mm, wyciecie w listwie ", notch_h, " mm"));
  echo(str("Kanal na pasek z diodami: ", led_ch, " mm szerokosci, ", glass_t + glass_clr, " mm glebokosci; od diod do okna ",
           px + aa_left - win_margin - wall - led_ch, " mm plytki pod ramka"));
}

// ---------- pomocnicze ----------
// zewnetrzna bryla z zaokraglonymi krawedziami z przodu i z tylu
function inset_at(z) =
  z < front_round ? front_round - sqrt(pow(front_round, 2) - pow(front_round - z, 2)) :
  z > T - back_round ? back_round - sqrt(pow(back_round, 2) - pow(z - (T - back_round), 2)) : 0;
module outer() {
  n = 8;
  zs = concat([for (i = [0 : n]) front_round * i / n],
              [for (i = [0 : n]) T - back_round + back_round * i / n]);
  hull() for (z = zs) {
    i = inset_at(min(max(z, 0), T));
    translate([i, i, min(max(z, 0), T - 0.01)]) linear_extrude(0.01)
      offset(r = corner_r - i) offset(delta = -(corner_r - i)) square([W - 2*i, H - 2*i]);
  }
}
module body(z0, z1) intersection() { outer(); translate([-1, -1, z0]) cube([W + 2, H + 2, z1 - z0]); }

module rbox(x, y, w, h, r, z0, z1)
  translate([x, y, z0]) linear_extrude(z1 - z0)
    offset(r) offset(-r) square([w, h]);

module port_cuts() {
  for (p = ports) {
    c = p[1]; l = p[2]; zc = p[3];
    if (p[0] == "r")
      hull() for (s = [-1, 1])
        translate([W - rim_in - 1, c + s*(l - usb_h)/2, zc]) rotate([0, 90, 0]) cylinder(d = usb_h, h = rim_in + 2);
    else
      hull() for (s = [-1, 1])
        translate([c + s*(l - usb_h)/2, -1, zc]) rotate([-90, 0, 0]) cylinder(d = usb_h, h = rim_in + 2);
  }
}

// walec wzdluz scianki: grooves w ramce i garby na rancie
// uklad przy rancie: u wzdluz scianki (od c), v na zewnatrz od zewnetrznej powierzchni rantu, z jak w modelu
module at_rim(side, c) {
  m = side == "l" ? [[0, -1, 0, wall + fit], [1, 0, 0, c], [0, 0, 1, 0]]
    : side == "r" ? [[0, 1, 0, W - wall - fit], [1, 0, 0, c], [0, 0, 1, 0]]
    : side == "t" ? [[1, 0, 0, c], [0, 1, 0, H - wall - fit], [0, 0, 1, 0]]
    :               [[1, 0, 0, c], [0, -1, 0, wall + fit], [0, 0, 1, 0]];
  multmatrix(m) children();
}
module prof(w, pts) translate([-w/2, 0, 0]) rotate([90, 0, 90]) linear_extrude(w) polygon(pts);  // profil (v, z) wzdluz u
module ubox(u0, u1, v0, v1, z0, z1) translate([u0, v0, z0]) cube([u1 - u0, v1 - v0, z1 - z0]);

module hook() {  // na gornym rancie: skos od wolnego konca, plaska sciana od plecow trzyma klapke
  za = z_cav + hook_z0;
  prof(hook_w, [[-0.6, za], [0, za], [hook_p, za + 0.6], [hook_p, za + hook_h], [-0.6, za + hook_h]]);
}
module hook_pocket() {  // w gornej sciance; nizej luz na wchodzenie haczyka po luku
  za = z_cav + hook_z0;
  ubox(-hook_w/2 - 0.5, hook_w/2 + 0.5, -0.2, hook_p + 0.25, za - 0.5, za + hook_h + 0.1);
}
module snap_hook() {  // zaczep na koncu jezyczka: skos przy zakladaniu, stroma sciana przy zdejmowaniu
  prof(snap_w - 1, [[-0.01, snap_z0], [snap_p, snap_z0 + snap_p], [snap_p, snap_z0 + snap_p + 0.6],
                    [-0.01, snap_z0 + snap_p + 0.6 + snap_p * tan(snap_catch)]]);
}
module snap_cut() {  // szczeliny po bokach jezyczka i sciecie od srodka
  for (s = [-1, 1]) translate([s * (snap_w/2 + snap_slot/2), 0, 0])
    ubox(-snap_slot/2, snap_slot/2, -rim_t - 0.1, 0.1, z_cav - 1, z_cav + snap_l);
  ubox(-snap_w/2, snap_w/2, -rim_t - 1, -snap_t, z_cav - 1, z_cav + snap_l);
}
module snap_pocket() ubox(-snap_w/2, snap_w/2, -0.2, snap_p + 0.2, snap_z0 - 0.2, snap_top);

module locator(pos, size, h = 1.0, t = 0.8, c = 0.4, gap = 8) {
  difference() {
    translate([pos[0]-c-t, pos[1]-c-t, z_lid-h])
      cube([size[0]+2*(c+t), size[1]+2*(c+t), h]);
    translate([pos[0]-c, pos[1]-c, z_lid-h-1])
      cube([size[0]+2*c, size[1]+2*c, h+2]);
    // przerwy na kable w polowie bokow
    translate([pos[0]+size[0]/2-gap/2, pos[1]-c-t-1, z_lid-h-1]) cube([gap, size[1]+2*(c+t)+2, h+2]);
    translate([pos[0]-c-t-1, pos[1]+size[1]/2-gap/2, z_lid-h-1]) cube([size[0]+2*(c+t)+2, gap, h+2]);
  }
}

// ---------- PRZOD ----------
wire_y = 80.29;   // przelot przewodow diod: staly, przewody sa juz przylutowane w polowie paska (dawny srodek plytki dzielnika)
assert(wire_y > div_pos[1] && wire_y < div_pos[1] + div_size[1], "Przelot przewodow diod nie trafia na plytke dzielnika");

module front() {
  difference() {
    union() {
      front_shell();
      // pas z lewej obok matrycy: oparcie dla panelu i plytki podporowej.
      // Z podswietleniem pas jest osobna listwa (lezy na plytce), bo nad plytka bylby nawis nie do druku.
      if (pad > 0 && !frontlight) translate([wall - 0.01, wall - 0.01, front_t - 0.01]) cube([pad - clr + 0.01, ih + 0.02, z_cav - front_t + 0.01]);
      // ograniczniki plytki na obu koncach kanalu: rosna z ramki, czolem rowno z krawedzia plytki
      if (frontlight) for (y = [wall - 0.01, wall + ih - stop_l])
        translate([wall - 0.01, y, front_t - 0.01]) cube([led_ch + 0.01, stop_l + 0.01, z_pan - front_t + 0.01]);
      // zeberko wzdluz scianki: pasek opiera sie o nie plecami, wiec diody stoja tuz przy krawedzi plytki
      if (frontlight) translate([wall - 0.01, wall - 0.01, front_t - 0.01]) cube([rib_w + 0.01, ih + 0.02, z_pan - front_t + 0.01]);
    }
    // rowek pod dolny pas "-" paska: dzieki niemu dioda stoi na dnie kanalu, rowno z plytka
    if (frontlight) translate([wall + rib_w - 0.05, wall + stop_l, front_t - groove_d])
      cube([led_ch - rib_w + 0.05, ih - 2*stop_l, groove_d + 0.01]);  // od zeberka do krawedzi plytki: pas "-" i dol diod
    if (!frontlight) joy_head_pockets();  // bez podswietlenia lewy pas jest czescia ramki
  }
}

// listwa w lewym pasie (tylko z podswietleniem): kladziesz ja na plytke i pasek z diodami,
// trzyma matryce na srodku, a od tylu dociska ja rant klapki
module listwa() {
  difference() {
    translate([wall + 0.1, wall + 0.1, z_pan]) cube([pad - clr - 0.1, ih - 0.2, z_cav - z_pan]);
    // wyciecie na 2 przewody z paska do komory, tuz za rantem klapki; otwarte od strony scianki,
    // zeby przylutowane juz przewody wsunac z boku (po wlozeniu listwy scianka zamyka wyciecie)
    translate([wall - 0.5, wire_y - wire_slot[1]/2, z_pan - 1]) cube([rim_in + 0.1 + wire_slot[0] - wall + 0.5, wire_slot[1], z_cav - z_pan + 2]);
    // wyciecie od spodu na gore stojacego paska (wystaje ponad plytke)
    translate([wall + rib_w - 0.05, wall + stop_l, z_pan - 1]) cube([led_ch - rib_w + 0.1, ih - 2*stop_l, notch_h + 1]);
    joy_head_pockets();
  }
}

// zaglebienia na lby wkretow joysticka w plytce podporowej i lewym pasie (od strony komory)
module joy_head_pockets()
  for (h = joy_holes) translate([joy_pos[0] + h[0], joy_pos[1] + h[1], z_cav - mid_t - 0.01]) cylinder(d = pcb_head_d + 1, h = mid_t + 1);

module led_strip() {  // makieta: pasek stoi przy zeberku dolem w rowku, diody leza wzdluz przy krawedzi plytki
  l = ih - 2*stop_l;
  x_lam = wall + rib_w + strip_clr;
  translate([x_lam, wall + stop_l + 0.3, front_t - groove_d]) cube([led_pcb_t, l - 0.6, strip_h]);
  for (i = [0 : led_n - 1]) {
    y = wall + stop_l + (i + 0.5)*l/led_n;
    translate([x_lam + led_pcb_t, y - led_size[0]/2, front_t - led_drop]) cube([led_t, led_size[0], led_size[1]]);  // dioda
    translate([x_lam + led_pcb_t, y + led_size[0]/2 + 0.5, front_t - led_drop + (led_size[1] - 1.25)/2]) cube([0.5, 2.0, 1.25]);  // rezystor 0805
  }
}

module front_shell() {
  wx = px + aa_left - win_margin;
  wy = py + aa_bottom - win_margin;
  ww = aa_w + 2*win_margin;
  wh = aa_h + 2*win_margin;
  difference() {
    body(0, z_lid);
    translate([wall, wall, front_t]) cube([iw, ih, z_lid]);
    // wciecie do podwazania klapki (w gornej krawedzi scianki)
    translate([-1, H/2 - 6, z_lid - 0.8]) cube([wall/2 + 1, 12, 1]);
    // okno z fazowaniem
    hull() {
      translate([wx, wy, front_t - 0.01]) cube([ww, wh, 0.1]);
      translate([wx - bevel, wy - bevel, -0.01]) cube([ww + 2*bevel, wh + 2*bevel, 0.01]);
    }
    // rowki zatrzaskow
    // kieszenie na zatrzaski klapki
    for (s = snaps) at_rim(s[0], s[1]) snap_pocket();
    for (x = hook_x) at_rim("t", x) hook_pocket();
    port_cuts();
    // wkrety: otwor przelotowy i zaglebienie na leb
    if (screws) for (x = screw_x) translate([x, -1, screw_z]) rotate([-90, 0, 0]) {
      cylinder(d = screw_d + 0.3, h = wall + 2, $fn = 24);
      cylinder(d = screw_head + 0.4, h = 1 + screw_head_t, $fn = 32);
    }
  }
}

// ---------- PLYTKA PODPOROWA ----------
module glass() {
  translate([W - wall - 0.1 - glass_size[0], wall + (ih - glass_size[1])/2, z_glass]) cube([glass_size[0], glass_size[1], glass_t]);
}

module mid() {
  difference() {
    translate([px + 0.1, py + 0.1, z_mid]) cube([panel_w - 0.2, panel_h - 0.2, mid_t]);
    joy_head_pockets();  // okienka na lby wkretow joysticka
  }
}

// ---------- NAROZNIKI WOKOL STEROWANIA ----------
// Wnetrze: prostokat obejmujacy otwor galki i latke nad SET/RST. Kazdy naroznik to litera L:
// krotkie proste ramie, male zaokraglenie, drugie ramie. Przekroj (symetryczny trapez) jest ten sam
// wszedzie, a konce to ten sam przekroj obrocony o 180 stopni, wiec zaokraglenie przechodzi plynnie.
arc_in = let(bx = [for (b = joy_btns) b[0]], by = [for (b = joy_btns) b[1]], lm = key_slot + 1.5,
             x0 = min(joy_stem[0] - joy_hole/2, min(bx) - key_w/2 - lm), x1 = max(joy_stem[0] + joy_hole/2, max(bx) + key_w/2 + lm),
             y0 = joy_stem[1] - joy_hole/2, y1 = max(by) + key_slot + 2.5 + 1.5)
         [joy_pos[0] + x0 - arc_m, joy_pos[1] + y0 - arc_m, joy_pos[0] + x1 + arc_m, joy_pos[1] + y1 + arc_m];
arc_rm  = arc_cr + arc_w/2;                       // promien osi naroznika
arc_ht  = arc_h + arc_sink;                       // pelna wysokosc czesci (dol siedzi w gniezdzie)
// [srodek luku, poczatek, koniec]
arc_list = [
  [[arc_in[0] + arc_cr, arc_in[1] + arc_cr], 180, 270], [[arc_in[2] - arc_cr, arc_in[1] + arc_cr], 270, 360],
  [[arc_in[2] - arc_cr, arc_in[3] - arc_cr],   0,  90], [[arc_in[0] + arc_cr, arc_in[3] - arc_cr],  90, 180]];
module arc_half() polygon([[0, 0], [arc_w/2, 0], [arc_top/2, arc_ht], [0, arc_ht]]);
function dir(a) = [cos(a), sin(a)];
// konce ramion: [punkt styku luku z ramieniem, kierunek ramienia]
function arc_legs(a) = [[arc_rm * dir(a[1]), a[1] - 90], [arc_rm * dir(a[2]), a[2] + 90]];
module arc_seg(l) rotate([90, 0, 90]) linear_extrude(l) polygon([[-arc_w/2, 0], [arc_w/2, 0], [arc_top/2, arc_ht], [-arc_top/2, arc_ht]]);
module arc_body(a) translate(a[0]) {
  rotate([0, 0, a[1]]) rotate_extrude(angle = a[2] - a[1], $fn = 60)
    translate([arc_rm, 0]) { arc_half(); mirror([1, 0]) arc_half(); }
  for (g = arc_legs(a)) {
    translate(g[0]) rotate([0, 0, g[1]]) arc_seg(arc_leg + 0.01);
    translate(g[0] + arc_leg * dir(g[1])) rotate([0, 0, g[1] - 90]) rotate_extrude(angle = 180, $fn = 48) arc_half();
  }
}
// obrys naroznika z luzem: do gniazda w klapce
module arc_outline(a, o) translate(a[0]) {
  offset(r = arc_w/2 + o) polygon(concat([for (t = [a[1] : 2 : a[2]]) (arc_rm + 0.01) * dir(t)],
                                         [for (t = [a[2] : -2 : a[1]]) (arc_rm - 0.01) * dir(t)]));
  for (g = arc_legs(a)) hull() for (q = [g[0], g[0] + arc_leg * dir(g[1])]) translate(q) circle(r = arc_w/2 + o, $fn = 32);
}
// narozniki na swoim miejscu (dolem w gniazdach); drukuj plaska strona do stolu
module arcs_part() translate([0, 0, T - arc_sink]) for (a = arc_list) arc_body(a);
if (arcs) {
  assert(arc_in[0] - arc_w >= back_round && arc_in[3] + arc_w <= H - back_round, "Narozniki wychodza na zaokraglenie plecow");
  assert(arc_h >= joy_out + 0.3, "Narozniki za niskie: musza byc wyzsze od grzybka");
  // wewnetrzny luk naroznika nie moze wejsc na zaokraglony rog wyciecia pod latke nad SET/RST (r = 1,5)
  // najdalej wysuniety w strone rogu punkt wyciecia musi lezec w srodku wewnetrznego luku naroznika
  assert(abs(arc_cr - (arc_m + 1.5 - 1.5/sqrt(2))) * sqrt(2) <= arc_cr, "Zaokraglenie naroznikow wchodzi na wyciecie nad SET/RST: zmniejsz arc_cr");
  echo(str("Narozniki: pole ", arc_in[2] - arc_in[0], " x ", arc_in[3] - arc_in[1], " mm, obrys ", arc_in[2] - arc_in[0] + 2*arc_w, " x ",
           arc_in[3] - arc_in[1] + 2*arc_w, " mm, ", arc_h, " mm nad plecami (grzybek ", joy_out, ", luz ", arc_h - joy_out,
           " mm), ramie ", arc_cr + arc_leg + arc_w/2, " mm od rogu, przerwy na bokach ",
           arc_in[2] - arc_in[0] - 2*(arc_cr + arc_leg) - arc_w, " / ", arc_in[3] - arc_in[1] - 2*(arc_cr + arc_leg) - arc_w, " mm"));
}

// ---------- TYLNA KLAPKA ----------
module lid() {
  difference() {
    union() {
      // dno
      body(z_lid, T);
      // rant
      difference() {
        translate([wall + fit, wall + fit, z_cav]) cube([iw - 2*fit, ih - 2*fit, cav + 0.01]);
        translate([rim_in, rim_in, z_cav - 1]) cube([W - 2*rim_in, H - 2*rim_in, cav + 2]);
        // wyciecie na tasme FPC (prawa strona)
        translate([W - rim_in - 1, py + fpc_center_y - (fpc_w + 6)/2, z_cav - 1])
          cube([rim_t + fit + 2, fpc_w + 6, cav + 1]);
      }
      // klocki na wkrety przy dolnym rancie
      if (screws) for (x = screw_x)
        translate([x - boss[0]/2, wall + fit, z_lid - boss[2]]) cube([boss[0], rim_in - wall - fit + boss[1], boss[2] + 0.01]);
      // zatrzaski
      for (s = snaps) at_rim(s[0], s[1]) snap_hook();
      for (x = hook_x) at_rim("t", x) hook();
      // gniazda na czesci
      // ESP: boki wolne na przewody, tylko niskie scianki na krotkich koncach (plus tasma pod spodem);
      // gorna stoi pod wystajacym modulem Wi-Fi, przy koncu laminatu, wiec nie dotyka anteny
      for (e = [[esp_pos[1] - 0.2 - 0.8, esp_stop[0]], [esp_pos[1] + esp_size[1] + 0.2, esp_stop[1]]])
        translate([esp_pos[0] + 2, e[0], z_lid - e[1]]) cube([esp_size[0] - 4, 0.8, e[1] + 0.01]);
      locator(div_pos, div_size);
      // TP4056 na podkladce; szersza przerwa w ramce na gniazdo wystajace za laminat
      translate([tp_pos[0] + 1, tp_pos[1] + 1, z_lid - tp_raise]) cube([tp_size[0] - 2, tp_size[1] - 2, tp_raise + 0.01]);
      locator(tp_pos,  tp_size, h = 1.0 + tp_raise, gap = 10);
      locator(pol_pos, pol_size, gap = 6);
      // slupki HAT i joysticka: plytki przykrecone wkretami, wiec nie lataja (wcisniecie galki pcha plytke OD slupkow);
      // lby wkretow joysticka chowaja sie w okienkach plytki podporowej
      for (h = hat_holes) translate([hat_pos[0] + h[0], hat_pos[1] + h[1], z_lid - hat_stand]) cylinder(d = 5, h = hat_stand + 0.01);
      for (h = joy_holes) translate([joy_pos[0] + h[0], joy_pos[1] + h[1], z_lid - joy_stand]) cylinder(d = 4.5, h = joy_stand + 0.01);
    }
    // otwory na wkrety w slupkach (slepe, od strony plytki)
    for (h = hat_holes) translate([hat_pos[0] + h[0], hat_pos[1] + h[1], z_lid - hat_stand - 0.01])
      cylinder(d = pcb_pilot, h = pcb_screw[1] - hat_lam + 0.5, $fn = 24);
    for (h = joy_holes) translate([joy_pos[0] + h[0], joy_pos[1] + h[1], z_lid - joy_stand - 0.01])
      cylinder(d = pcb_pilot, h = pcb_screw[1] - joy_lam + 0.5, $fn = 24);
    // otworki na kolki oslony grzybka (slepe, od zewnatrz)
    // otworki na kolki ramki sterowania (slepe, od zewnatrz)
    if (arcs) for (a = arc_list) translate([0, 0, T - arc_sink]) linear_extrude(arc_sink + 1) arc_outline(a, 0.15);
    // otwory joysticka
    translate([joy_pos[0] + joy_stem[0], joy_pos[1] + joy_stem[1], z_lid - 1]) cylinder(d = joy_hole, h = back_t + 2, $fn = 48);
    // klawisze SET/RST: szczelina w ksztalcie U, zawias od strony grzybka
    for (b = joy_btns) translate([joy_pos[0] + b[0], joy_pos[1] + b[1], 0]) difference() {
      translate([-key_w/2 - key_slot, 2.5 - key_len, z_lid - 1]) cube([key_w + 2*key_slot, key_len + key_slot, back_t + 2]);
      translate([-key_w/2, 2.5 - key_len - 1, z_lid - 2]) cube([key_w, key_len + 1, back_t + 4]);
    }
    // plytkie okienko na latke ze skory nad klawiszami
    if (leather_t > 0) {
      bx = [for (b = joy_btns) b[0]];  by = [for (b = joy_btns) b[1]];
      m = key_slot + 1.5;
      rbox(joy_pos[0] + min(bx) - key_w/2 - m, joy_pos[1] + min(by) + 2.5 - key_len - 0.8,
           max(bx) - min(bx) + key_w + 2*m, max(by) - min(by) + key_len + key_slot + 2.3,
           1.5, T - leather_t, T + 1);
    }
    // sprezynujace jezyczki w bocznym rancie
    for (s = snaps) at_rim(s[0], s[1]) snap_cut();
    // otwory USB
    port_cuts();
    // otwory na wkrety w klockach
    if (screws) for (x = screw_x)
      translate([x, wall - 0.5, screw_z]) rotate([-90, 0, 0]) cylinder(d = screw_pilot, h = rim_in - wall + boss[1] - 1, $fn = 24);
    // wciecie do podwazania klapki
    translate([-1, H/2 - 6, T - 0.8]) cube([3, 12, 1]);
  }
  // popychacze na klawiszach SET/RST
  for (b = joy_btns) translate([joy_pos[0] + b[0], joy_pos[1] + b[1], z_lid - key_pin]) cylinder(d = 2.5, h = key_pin + 0.01);
}

// ---------- makiety czesci (tylko podglad) ----------
module dummies() {
  module d(p, s, h, c) color(c, 0.85) translate([p[0], p[1], z_lid - h]) cube([s[0], s[1], h]);
  d(esp_pos, [esp_size[0], esp_size[1] + esp_ant], esp_h, "#222");
  for (x = [esp_pos[0] - esp_side, esp_pos[0] + esp_size[0]])  // miejsce na przewody przy listwach
    d([x, esp_pos[1]], [esp_side, esp_size[1]], 1.5, "orange");
  d(div_pos, div_size, 3, "darkgreen");
  color("royalblue", 0.85) translate([hat_pos[0], hat_pos[1], z_lid - hat_stand - hat_lam]) cube([hat_size[0], hat_size[1], hat_lam]);
  color("#ddd", 0.85) translate([hat_pos[0] + 8, hat_pos[1] + 15, z_lid - hat_stand - hat_lam - hat_top]) cube([hat_size[0] - 16, hat_size[1] - 30, hat_top]);
  d(tp_pos,  tp_size, tp_raise + tp_lam, "steelblue");
  color("silver", 0.85) translate([tp_pos[0] + tp_size[0] + tp_usb_out - 7.5, tp_pos[1] + tp_size[1]/2 - 4.5, usb_tp_z - tp_usb_h/2]) cube([7.5, 9, tp_usb_h]);
  d(pol_pos, pol_size, pol_h, "seagreen");
  d(bat_pos, bat_size, bat_h, "silver");
  color("green", 0.85) translate([joy_pos[0], joy_pos[1], z_lid - joy_stand - joy_lam]) cube([joy_size[0], joy_size[1], joy_lam]);
}

// ---------- wybor ----------
// Os z rosnie do tylu, wiec w prawoskretnym ukladzie OpenSCAD widok od przodu bylby
// lustrzany. Odbicie w x sprawia, ze to, co jest "po prawej" w zmiennych, jest po prawej
// naprawde, gdy patrzysz na ekran.
module real() translate([W, 0, 0]) mirror([1, 0, 0]) children();

if (part == "front") real() front();
else if (part == "mid") real() translate([0, 0, -z_mid]) mid();  // real(): okienka na lby wkretow po wlasciwej stronie
else if (part == "listwa") real() translate([0, 0, -z_pan]) listwa();  // real(): lustro jak w zlozeniu, inaczej przelot przewodow trafia na zla strone
else if (part == "lid") translate([0, H, T]) rotate([180, 0, 0]) real() lid(); // dnem do stolu
else if (part == "gorki") translate([-arc_in[0], -arc_in[1], -(T - arc_sink)]) arcs_part();  // 4 narozniki, plaska strona do stolu
else if (part == "all") real() { color("#555", 0.35) front(); if (glass_t > 0) color("lightblue", 0.5) glass(); if (frontlight) { color("gold") led_strip(); color("#666") listwa(); } color("tan") mid(); dummies(); color("#888") lid(); }
// schemat ukladu we wspolrzednych z widoku od przodu (ogladany z gory, klapka przezroczysta)
else if (part == "closed") real() {
  color("#4a4f55") front(); color("#5a6067") lid();
  color("#e4e5df") translate([px, py, z_pan]) cube([panel_w, panel_h, panel_t]);  // matryca
}
else if (part == "layout") { dummies(); color("#888", 0.25) lid(); }
else real() {
  color("#555") front();
  if (glass_t > 0) color("lightblue", 0.6) translate([0, 0, 8]) glass();
  if (frontlight) { color("gold") translate([0, 0, 8]) led_strip(); color("#666") translate([0, 0, 11]) listwa(); }
  color("tan") translate([0, 0, 15]) mid();
  translate([0, 0, 30]) { color("#888") lid(); dummies(); if (arcs) color("#333") arcs_part(); }
}
