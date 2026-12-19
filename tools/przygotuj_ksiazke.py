# Zamienia pliki TXT z Wolnych Lektur na pliki gotowe do wgrania do czytnika
# (folder books/prepared). Uruchomienie: python tools/przygotuj_ksiazke.py
#
# Pliki wgrywa się przez stronę czytnika (w menu czytnika: "Wgraj książki (WiFi)").
# Zwykłe pliki TXT z Wolnych Lektur, EPUB i MOBI też można tam wgrywać bezpośrednio - strona
# sama je przygotuje, ale ten skrypt lepiej rozpoznaje rozdziały Pana Tadeusza i Trenów.
#
# Pierwsza linia pliku: #CZYTNIK|tytuł|autor
# Znaczniki na początku linii (czytnik rysuje je inaczej):
#   \001 tytuł rozdziału (zawsze od nowej strony)
#   \002 podtytuł rozdziału
#   \003 streszczenie rozdziału (mniejsza czcionka, zawijane)
#   \004 duży tytuł (strona tytułowa)
#   \005 tekst wyśrodkowany
#   \006 akapit prozy (wcięty i wyjustowany; zwykłe linie bez znacznika to wersy)
#   linia pusta = odstęp między zwrotkami

import re
import subprocess
import unicodedata
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from posixpath import dirname, join, normpath

KSIAZKI = Path(__file__).parent.parent / "books"
ZRODLA = KSIAZKI / "source"
CEL = KSIAZKI / "prepared"

# czcionki u8g2 "_te" nie mają tych znaków
ZAMIANY = {"—": "-", "–": "-", "…": "...", "„": "\"", "”": "\"", "’": "'", "∗": "*",
           "“": "\"", "‘": "'", "†": "+", "→": "->", "⟨": "<", "⟩": ">", "\u2009": " ",
           "\u00ad": "", "•": "-", "ﬁ": "fi", "ﬂ": "fl", "π": "pi", "α": "alfa", "Искусство искусственное": "Iskusstwo iskusstwiennoje"}


def bez_stopki(linie):
    """Wycina stopkę licencyjną Wolnych Lektur."""
    return linie[:linie.index("-----")] if "-----" in linie else linie


def strona_tytulowa(autor, tytul, *podtytuly):
    linie = ["\005", "\005" + autor, "", "\004" + tytul, ""]
    linie += ["\005" + p for p in podtytuly]
    linie += ["", "", "\005Tekst: wolnelektury.pl (domena publiczna)"]
    return linie


def pan_tadeusz():
    ksiegi = re.compile(r"^(Księga (pierwsza|druga|trzecia|czwarta|piąta|szósta|siódma|ósma|"
                        r"dziewiąta|dziesiąta|jedenasta|dwunasta)|Epilog)$")
    linie = bez_stopki((ZRODLA / "PanTadeusz_WolneLektury.txt").read_text(encoding="utf-8").splitlines())
    start = next(i for i, l in enumerate(linie) if ksiegi.match(l))

    wynik = strona_tytulowa("Adam Mickiewicz", "Pan Tadeusz",
                            "czyli ostatni zajazd na Litwie", "",
                            "Historia szlachecka z roku 1811 i 1812",
                            "we dwunastu księgach wierszem")
    i = start
    while i < len(linie):
        l = linie[i].rstrip()
        if not ksiegi.match(l):
            wynik.append(l)
            i += 1
            continue
        wynik.append("\001" + l)
        i += 1
        if l == "Epilog":  # Epilog nie ma podtytułu ani streszczenia
            continue
        # podtytuł (krótki) i streszczenie (długie, bez wcięcia) - pierwsze niepuste linie
        for znacznik, pasuje in (("\002", lambda s, r: len(s) < 40),
                                 ("\003", lambda s, r: len(s) > 60 and not r.startswith(" "))):
            j = i
            while j < len(linie) and not linie[j].strip():
                j += 1
            if j < len(linie) and pasuje(linie[j].strip(), linie[j]):
                wynik.append(znacznik + linie[j].strip())
                i = j + 1
        wynik.append("")
    return wynik


def treny():
    wynik = strona_tytulowa("Jan Kochanowski", "Treny")
    for plik in sorted((ZRODLA / "treny").glob("*.txt")):
        linie = bez_stopki(plik.read_text(encoding="utf-8").splitlines())
        # 0: autor, 2: "Treny", 3: tytuł części, potem treść
        tytul = linie[3].strip().strip("[]")
        if ". (" in tytul:
            glowny, podtytul = tytul.split(". (", 1)
            wynik += ["\001" + glowny, "\002(" + podtytul, ""]
        else:
            wynik += ["\001" + tytul, ""]
        wynik += [l.rstrip() for l in linie[4:]]
    return wynik


def boska_komedia():
    # TXT zrobiony z EPUB-a Wolnych Lektur: wersy rozdzielone pustymi liniami, numery
    # przypisów doklejone do słów ("połowie12"), a przypisy (ok. 40% pliku) na końcu.
    # Pomijamy spis treści, wstęp tłumacza, przypisy i wstawki "wesprzyj nas" - zostaje sam poemat.
    linie = (ZRODLA / "BoskaKomedia_WolneLektury.txt").read_text(encoding="utf-8").splitlines()
    reklama = ("Wolne Lektury", "wolnelektury.pl", "nie mają stałego finansowania", "Aby spokojnie działać",
               "Dołącz i pomóż nam", "KRS:")
    linie = ["" if any(r in l for r in reklama) else l.strip() for l in linie]
    doklejony = re.compile(r"(?<=[^\W\d_]|[.,;:!?)\"'«»])\d+")  # "połowie12"
    osobny = re.compile(r" \d+(?=[\s.,;:!?]|$)")                # "druga 84 z"
    start = linie.index("Piekło", 300)
    koniec = linie.index("Przypisy:", start)

    wynik = strona_tytulowa("Dante Alighieri", "Boska Komedia", "tłum. Julian Korsak")
    czesc = None
    for i in range(start, koniec):
        l = doklejony.sub("", linie[i])
        if l in ("Piekło", "Czyściec", "Raj"):
            czesc = l
        elif re.fullmatch(r"Pieśń [IVXL]+", l):
            wynik += ["", f"\001{czesc} - {l}"]
        elif l and wynik[-1].startswith("\001"):
            # pierwsza linia pieśni to streszczenie, zwykle w nawiasie; tu liczby są prawdziwe
            wynik += ["\003" + (l[1:-1].strip() if l.startswith("(") and l.endswith(")") else l), ""]
        elif l:
            # w wersach nie ma prawdziwych liczb, więc każda to numer przypisu
            wynik.append(osobny.sub("", l))
    return wynik


class _Akapity(HTMLParser):
    """Zbiera (znacznik, tekst, klasa CSS) z <h1>-<h6>, <p>, <li> i <blockquote>.
    Reszta (np. ukryty znak wodny w <div><span style="font-size:1px">) jest pomijana.
    Obrazki (czytnik ich nie pokaże) zamienia na [rysunek] / [wzór], <sup> na ^."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.wynik, self.tekst, self.znacznik, self.klasa = [], [], None, ""

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "blockquote"):
            self.znacznik, self.tekst, self.klasa = tag, [], dict(attrs).get("class") or ""
        elif not self.znacznik:
            return
        elif tag == "br":
            self.tekst.append(" ")
        elif tag == "sup":
            self.tekst.append("^")
        elif tag == "img":
            alt = (dict(attrs).get("alt") or "").lower()
            self.tekst.append(" [wzór] " if alt.startswith("wzor") else " [rysunek] ")

    def handle_endtag(self, tag):
        if tag == self.znacznik:
            t = " ".join("".join(self.tekst).split())
            if t:
                self.wynik.append((tag, t, self.klasa))
            self.znacznik = None

    def handle_data(self, data):
        if self.znacznik:
            self.tekst.append(data)


def czytaj_epub(plik):
    """Zwraca {nazwa pliku w EPUB: [(znacznik, tekst), ...]} w kolejności czytania (spine)."""
    z = zipfile.ZipFile(plik)
    opf = re.search(r'full-path="([^"]+)"', z.read("META-INF/container.xml").decode()).group(1)
    tresc = z.read(opf).decode("utf-8")
    pliki = {}  # id -> href; kolejność atrybutów bywa różna
    for item in re.findall(r"<item\b[^>]*>", tresc):
        atr = dict(re.findall(r'\b(id|href)="([^"]+)"', item))
        pliki[atr["id"]] = atr["href"]
    rozdzialy = {}
    for idref in re.findall(r'<itemref\b[^>]*?idref="([^"]+)"', tresc):
        nazwa = normpath(join(dirname(opf), pliki[idref]))
        parser = _Akapity()
        parser.feed(z.read(nazwa).decode("utf-8"))
        rozdzialy[nazwa.rsplit("/", 1)[-1]] = parser.wynik
    return rozdzialy


def _palmdoc(dane):
    """Rozpakowuje rekord MOBI skompresowany PalmDOC (LZ77)."""
    wynik, i = bytearray(), 0
    while i < len(dane):
        c = dane[i]
        i += 1
        if c == 0 or 9 <= c <= 0x7f:
            wynik.append(c)
        elif c <= 8:                      # c kolejnych bajtów bez zmian
            wynik += dane[i:i + c]
            i += c
        elif c >= 0xc0:                   # spacja + znak
            wynik += bytes((32, c ^ 0x80))
        else:                             # powtórzenie: odległość 11 bitów, długość 3 bity
            c = (c << 8) | dane[i]
            i += 1
            odl, dl = (c >> 3) & 0x7ff, (c & 7) + 3
            for _ in range(dl):
                wynik.append(wynik[-odl])
    return bytes(wynik)


def czytaj_mobi(plik):
    """HTML z pliku MOBI (PalmDOC, bez DRM) jako bajty - odnośniki filepos= to pozycje w nich.
    Nie potrzeba calibre: rekordy tekstu są tylko spakowane LZ77, na końcu każdego
    są dodatkowe dane (flagi w nagłówku MOBI), które trzeba odciąć."""
    d = Path(plik).read_bytes()
    n = int.from_bytes(d[76:78])
    adresy = [int.from_bytes(d[78 + 8 * i:82 + 8 * i]) for i in range(n)] + [len(d)]
    r0 = d[adresy[0]:adresy[1]]
    assert int.from_bytes(r0[0:2]) == 2 and int.from_bytes(r0[12:14]) == 0, "tylko PalmDOC bez DRM"
    rekordy, flagi = int.from_bytes(r0[8:10]), int.from_bytes(r0[242:244])
    html = bytearray()
    for i in range(1, rekordy + 1):
        rek = d[adresy[i]:adresy[i + 1]]
        koniec, f = len(rek), flagi >> 1
        while f:                          # każdy bit: blok z długością zapisaną od tyłu
            if f & 1:
                dl, przesun, k = 0, 0, koniec
                while True:
                    k -= 1
                    dl |= (rek[k] & 0x7f) << przesun
                    przesun += 7
                    if rek[k] & 0x80 or przesun >= 28:
                        break
                koniec -= dl
            f >>= 1
        if flagi & 1:                     # bajty wielobajtowego znaku z następnego rekordu
            koniec -= (rek[koniec - 1] & 3) + 1
        html += _palmdoc(rek[:koniec])
    return bytes(html)


class _MobiAkapity(HTMLParser):
    """Bloki starego HTML-a z MOBI (Kindlegen): <p>, <blockquote>, wiersze tabel.
    Nagłówki to bloki napisane w całości <font size="5">; tytuły rozdziałów mają
    dodatkowo odnośnik do spisu treści. Zwraca (rodzaj, części rozdzielone <br>, atrybuty)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.wynik, self.blok, self.czcionki, self.tabela = [], None, [], None
        self.pogrubienie = self.kursywa = 0

    def _znaki(self, tekst):
        if self.blok is None:
            return
        duzy = "5" in self.czcionki
        b = self.blok
        b["czesci"][-1].append(tekst)
        if tekst.strip():
            b["znaki"] += len(tekst.strip())
            b["duze"] += len(tekst.strip()) * duzy
            b["grube"] += len(tekst.strip()) * (self.pogrubienie > 0)
            if len(b["czesci"]) == 1:
                b["kursywa_1"] = b.get("kursywa_1", True) and self.kursywa > 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "font":
            self.czcionki.append(a.get("size"))
        elif tag == "b":
            self.pogrubienie += 1
        elif tag == "i":
            self.kursywa += 1
        elif tag == "table":
            self.tabela = []
        elif tag == "tr" and self.tabela is not None:
            self.tabela.append([])
        elif tag == "td" and self.tabela is not None:
            self.blok = {"tag": "td", "czesci": [[]], "znaki": 0, "duze": 0, "grube": 0,
                         "cs": int(a.get("colspan") or 1), "rs": int(a.get("rowspan") or 1)}
        elif tag in ("p", "blockquote", "li", "h1") and self.tabela is None:
            self.blok = {"tag": tag, "czesci": [[]], "znaki": 0, "duze": 0, "grube": 0,
                         "align": a.get("align"), "spis": False}
        elif self.blok is None:
            return
        elif tag == "br":
            self.blok["czesci"].append([])
        elif tag == "sup":
            self._znaki("^")
        elif tag == "a" and a.get("filepos") == "0000003713":
            self.blok["spis"] = True      # odnośnik do spisu treści = tytuł rozdziału
        elif tag == "img" and self.tabela is None:
            self._znaki(" [rysunek] ")

    def handle_endtag(self, tag):
        if tag == "font" and self.czcionki:
            self.czcionki.pop()
        elif tag == "b":
            self.pogrubienie -= 1
        elif tag == "i":
            self.kursywa -= 1
        elif tag == "td" and self.blok:
            tekst = " ".join(" ".join("".join(c) for c in self.blok["czesci"]).split())
            self.tabela[-1].append((tekst, self.blok["cs"], self.blok["rs"]))
            self.blok = None
        elif tag == "table" and self.tabela is not None:
            self.wynik.append(("tabela", [w for w in self.tabela if any(t for t, _, _ in w)], {}))
            self.tabela = None
        elif self.blok and tag == self.blok["tag"]:
            czesci = [" ".join("".join(c).split()) for c in self.blok["czesci"]]
            czesci = [c for c in czesci if c]
            if czesci:
                self.wynik.append(("blok", czesci, self.blok))
            self.blok = None

    def handle_data(self, data):
        self._znaki(data)


def _siatka(wiersze):
    """Siatka pól (tekst, (wiersz, nr komórki), colspan, rowspan): komórka scalona
    (colspan/rowspan) zajmuje kilka pól, wszystkie z tym samym id. Zwraca (siatka, szerokość)."""
    siatka, zajete = [], {}
    for r, wiersz in enumerate(wiersze):
        rzad = []
        for n, komorka in enumerate(wiersz + [None]):
            while (r, len(rzad)) in zajete:
                rzad.append(zajete.pop((r, len(rzad))))
            if komorka is None:
                break
            tekst, cs, rs = komorka
            pole = (tekst, (r, n), cs, rs)
            for dk in range(cs):
                for dr in range(1, rs):
                    zajete[(r + dr, len(rzad))] = pole
                rzad.append(pole)
        siatka.append(rzad)
    szer = max(len(r) for r in siatka)
    siatka = [r + [("", (i, -k), 1, 1) for k in range(1, szer - len(r) + 1)]
              for i, r in enumerate(siatka)]
    return siatka, szer


_jedna = lambda rzad: len({p[1] for p in rzad if p[0]}) <= 1   # najwyżej jedna niepusta komórka


def _wiersze_naglowka(siatka, od=0):
    """Ile wierszy (licząc od początku) to nagłówek: pierwszy wiersz od 'od' i kolejne, w których
    pierwsza kolumna jest pusta albo zajęta przez rowspan z góry (wiersz danych ma tam etykietę)."""
    h = od + 1
    while h < len(siatka) and (not siatka[h][0][0] or siatka[h][0][1] == siatka[h - 1][0][1]) \
            and not _jedna(siatka[h]):
        h += 1
    return h


def _czysc_komorke(t):
    """Tekst komórki tak, jak trafi do pliku (zamiany znaków, ułamki, minus przy liczbie)."""
    t = re.sub(r"(\d)\^(\d+)/(\d+)", r"\1 \2/\3", unicodedata.normalize("NFC", t))
    t = re.sub(r"(^|[\s(])([+\-–]) (?=\d)", r"\1\2", t)   # "– 7,5" -> "–7,5"
    for a, b in ZAMIANY.items():
        t = t.replace(a, b)
    return t


# Tabele bokiem: czytnik rysuje je na osobnej stronie w poziomie (800 x 480).
# Te liczby muszą się zgadzać z firmware/czytnik/czytnik.ino (TAB_*).
TAB_SZER, TAB_MARGINES, TAB_ODSTEP = 800, 20, 14   # ekran, margines, odstęp między kolumnami
TAB_WYS, TAB_GORA, TAB_DOL, TAB_ODSTEP_WIERSZY = 480, 28, 52, 5   # wysokość, góra, stopka
TAB_CZCIONKI = [("ncenR12_te", 2), ("ncenR10_te", 1), ("ncenR08_te", 0)]   # od największej
TAB_PODPIS = "ncenB12_te"
_SZEROKOSCI = None


def _szer(tekst, czcionka):
    """Szerokość tekstu w pikselach w czcionce u8g2 (suma przesunięć liter)."""
    global _SZEROKOSCI
    if _SZEROKOSCI is None:
        import json
        _SZEROKOSCI = json.loads((Path(__file__).parent / "szerokosci_czcionek.json")
                                 .read_text(encoding="utf-8"))
    w = _SZEROKOSCI[czcionka]["w"]
    return sum(w.get(str(ord(c)), w["63"]) for c in tekst)


def _zawin(tekst, szer, czcionka):
    """Dzieli tekst na linie najwyżej 'szer' pikseli (po słowach)."""
    linie = []
    for slowo in tekst.split():
        if linie and _szer(linie[-1] + " " + slowo, czcionka) <= szer:
            linie[-1] += " " + slowo
        else:
            linie.append(slowo)
    return linie or [""]


def _tabela_bokiem(wiersze, podpis):
    """Tabela do narysowania w poziomie albo None, gdy się nie zmieści (nawet najmniejszą
    czcionką i z zawijaniem tekstu w komórkach). Format linii (znacznik \\007):
      \\007@C|N|x:sz,x:sz,...|LRR...|podpis   - C czcionka (0..2), N wierszy nagłówka,
                                             kolumny (lewa krawędź i szerokość), wyrównanie
      \\007kom\\tkom\\t...                      - wiersz; \\017 = ciąg dalszy komórki z lewej
                                             (colspan), \\013 = nowa linia w komórce"""
    siatka, szer = _siatka([[(_czysc_komorke(t), cs, rs) for t, cs, rs in w] for w in wiersze])
    s = 0
    while s < len(siatka) - 1 and _jedna(siatka[s]):   # tytuły nad nagłówkiem
        s += 1
    h = _wiersze_naglowka(siatka, s)
    liczbowa = lambda t: re.fullmatch(r"[\d\s.,%+\-$x/()*]+[a-d]?", t) is not None
    # komórki: (wiersz, pierwsza kolumna, ostatnia kolumna, tekst); rowspan tylko w pierwszym wierszu
    komorki = []
    for r, rzad in enumerate(siatka):
        for k, p in enumerate(rzad):
            if p[1][0] == r and (k == 0 or rzad[k - 1][1] != p[1]):
                ost = k
                while ost + 1 < szer and rzad[ost + 1][1] == p[1]:
                    ost += 1
                komorki.append((r, k, ost, p[0]))
    wyrownanie = ""
    for k in range(szer):
        dane = [t for r, a, b, t in komorki if a == b == k and r >= h and t]
        od_liczby = sum(bool(re.match(r"[+\-–(]?\d", t)) or t in ("-", "–") for t in dane)
        wyrownanie += "R" if k and dane and od_liczby >= 0.6 * len(dane) else "L"
    miejsce = TAB_SZER - 2 * TAB_MARGINES
    podpis_linie = _zawin(_czysc_komorke(podpis), miejsce, TAB_PODPIS) if podpis else []
    wersje = []   # (stron, linie pliku) dla każdej czcionki, która się mieści

    for czcionka, nr in TAB_CZCIONKI:
        if nr == 0 and wersje:
            break      # najmniejsza tylko wtedy, gdy większe się nie mieszczą
        # szerokość naturalna (bez zawijania) i najmniejsza (najdłuższe słowo; liczb nie łamiemy)
        nat, mini = [0] * szer, [0] * szer
        for r, a, b, t in komorki:
            if a == b:
                nat[a] = max(nat[a], _szer(t, czcionka))
                slowa = [t] if liczbowa(t) or r >= h and len(t) < 12 else t.split() or [""]
                mini[a] = max(mini[a], max(_szer(x, czcionka) for x in slowa))
        odstepy = TAB_ODSTEP * (szer - 1)
        if sum(nat) + odstepy <= miejsce:
            sz = nat[:]
        else:
            zapas = miejsce - odstepy - sum(mini)
            if zapas < 0:
                continue
            braki = [n - m for n, m in zip(nat, mini)]
            sz = [m + zapas * b // max(1, sum(braki)) for m, b in zip(mini, braki)]
        # komórki scalone: najdłuższe słowo musi się zmieścić w sumie kolumn
        for r, a, b, t in komorki:
            if a < b and t:
                brak = max(_szer(x, czcionka) for x in t.split()) - (sum(sz[a:b + 1]) + TAB_ODSTEP * (b - a))
                if brak > 0:
                    sz[b] += brak
        if sum(sz) + odstepy > miejsce:
            continue
        linie = {}
        for r, a, b, t in komorki:
            linie[(r, a)] = _zawin(t, sum(sz[a:b + 1]) + TAB_ODSTEP * (b - a), czcionka)
        if max(len(l) for (r, _), l in linie.items()) > 4:
            continue
        x = (TAB_SZER - sum(sz) - odstepy) // 2         # tabela na środku
        kolumny = []
        for w in sz:
            kolumny.append(f"{x}:{w}")
            x += w + TAB_ODSTEP
        wynik = [f"\007@{nr}|{h}|{','.join(kolumny)}|{wyrownanie}|" + "\013".join(podpis_linie)]
        wysokosci = []
        for r, rzad in enumerate(siatka):
            pola = []
            for k, p in enumerate(rzad):
                if k and rzad[k - 1][1] == p[1] and p[1][0] == r:
                    pola.append("\017")
                else:
                    pola.append("\013".join(linie.get((r, k), [""])))
            wynik.append("\007" + "\t".join(pola))
            wysokosci.append(max(p.count("\013") + 1 for p in pola))
        # ile stron zajmie - tak samo jak ulozTabele() w czytniku
        m = _SZEROKOSCI[czcionka]
        wys_linii = m["wznios"] - m["zejscie"] + 2
        mp = _SZEROKOSCI[TAB_PODPIS]
        y = TAB_GORA + len(podpis_linie) * (mp["wznios"] - mp["zejscie"] + 4) + (6 if podpis_linie else 0)
        y += 5 + sum(n * wys_linii + TAB_ODSTEP_WIERSZY for n in wysokosci[:h]) + 3
        stron, wolne, pierwszy = 1, TAB_WYS - TAB_DOL - y, True
        for n in wysokosci[h:]:
            w = n * wys_linii + TAB_ODSTEP_WIERSZY
            if w > wolne and not pierwszy:
                stron, wolne = stron + 1, TAB_WYS - TAB_DOL - y
            wolne -= w
            pierwszy = False
        wersje.append((stron, wynik))
    if not wersje:
        return None
    return min(wersje, key=lambda w: w[0])[1]   # najmniej stron, przy remisie większa czcionka


def _tabela_na_akapity(wiersze):
    """Tabela -> akapity (gdy nie mieści się nawet bokiem). Każdy wiersz danych to jeden akapit
    "etykieta - kolumna: wartość; kolumna: wartość". Nazwy kolumn składa z wielopiętrowego
    nagłówka (colspan/rowspan), np. "Poziom cen" + "hurtowych".
    Wiersz z jedną komórką (np. "Spółki chemiczne:") to podtytuł grupy."""
    siatka, szer = _siatka(wiersze)
    jedna = _jedna
    pierwsza = lambda rzad: next((p[0] for p in rzad if p[0]), "")

    wynik = []
    while siatka and szer > 1 and jedna(siatka[0]):   # tytuły nad nagłówkiem
        wynik.append("\002" + pierwsza(siatka.pop(0)))
    if not siatka:
        return wynik
    bez_scalen = all(cs == rs == 1 for w in wiersze for _, cs, rs in w)
    if bez_scalen and szer > len(siatka) and len(siatka) <= 4:   # szeroka i niska: obróć
        siatka = [list(k) for k in zip(*siatka)]
        szer = len(siatka[0])

    h = _wiersze_naglowka(siatka)
    kolumny = []                               # nazwa kolumny jako lista pięter nagłówka
    for k in range(szer):
        czesci = []
        for r in range(h):
            if siatka[r][k][0] and siatka[r][k][0] not in czesci:
                czesci.append(siatka[r][k][0])
        kolumny.append(czesci)
    liczba = lambda t: re.sub(r"(^|[\s(])([+\-–]) (?=\d)", r"\1\2", t)   # "- 7,5" -> "-7,5"

    for rzad in siatka[h:]:
        if jedna(rzad):
            wynik += ["", "\002" + pierwsza(rzad), ""]
            continue
        etykieta, grupy = [rzad[0][0]], []     # grupy: [górne piętro, [(reszta nazwy, wartość)]]
        for k in range(1, szer):
            if not rzad[k][0] or rzad[k][1] == rzad[k - 1][1]:   # puste albo colspan
                continue
            if not kolumny[k]:
                etykieta.append(rzad[k][0])    # kolumna bez nagłówka = część etykiety
                continue
            gora, reszta = kolumny[k][0], " ".join(kolumny[k][1:])
            if grupy and grupy[-1][0] == gora and reszta:
                grupy[-1][1].append((reszta, liczba(rzad[k][0])))
            else:
                grupy.append([gora, [(reszta, liczba(rzad[k][0]))]])
        wartosci = []
        for gora, pary in grupy:
            if len(pary) == 1:                 # "Dochód przed opodatkowaniem: 42,6"
                wartosci.append(f"{gora} {pary[0][0]}".strip() + f": {pary[0][1]}")
            else:                              # "Poziom cen (hurtowych: 38,0, konsumenckich: 35,4)"
                wartosci.append(f"{gora} (" + ", ".join(f"{n}: {w}" if n else w for n, w in pary) + ")")
        etykieta = ", ".join(e for e in etykieta if e)
        wynik.append("\006" + (etykieta + " - " if etykieta else "") + "; ".join(wartosci))
    return wynik


def inteligentny_inwestor():
    # MOBI (Studio EMKA 2010, Kindlegen; tekst w UTF-8). Rozdziały Grahama przeplatają się
    # z komentarzami Zweiga. Przypisy nie są klikalne: w tekście zostaje ^numer, a ich listy
    # ("Przypisy końcowe" Grahama i "Przypisy" Zweiga) są na końcu jako osobne rozdziały.
    # Tabele (czytnik ich nie narysuje) zamienia na akapity _tabela_na_akapity().
    html = czytaj_mobi(ZRODLA / "Inteligentny inwestor. Najlepsza książka o inwestowaniu "
                                "wartościowym (Benjamin Graham) (z-library.sk, 1lib.sk, z-lib.sk).mobi")
    spis = int(re.search(rb'type="toc"[^>]*filepos=(\d+)', html).group(1))
    poz = [int(p) for p in re.findall(rb"filepos=(\d+)", html[spis:])]
    motto, przypisy = poz[2], poz[-1]     # od motta (bez okładki i stopki redakcyjnej)
    tresc = (html[motto:przypisy] + b"<h1>Przypisy</h1>" + html[przypisy:spis]).decode("utf-8")
    parser = _MobiAkapity()
    parser.feed(tresc)

    wynik = strona_tytulowa("Benjamin Graham", "Inteligentny inwestor",
                            "Najlepsza książka o inwestowaniu wartościowym", "",
                            "z komentarzami Jasona Zweiga", "",
                            "przekład: Dariusz Bakalarz, Radosław Madejski")
    wynik[-1] = "\005Wydawnictwo Studio EMKA, Warszawa 2010"
    wynik += ["\001Motto", ""]
    for rodzaj, czesci, b in parser.wynik:
        if rodzaj == "tabela":
            # podpis "Tabela 2.1. ..." tuż przed tabelą idzie razem z nią na stronę w poziomie
            podpis, i = "", len(wynik) - 1
            while wynik[i] == "":
                i -= 1
            if re.match(r"[\002\006](Tabela|Ilustracja) \d", wynik[i]) and len(wynik[i]) < 250:
                podpis = wynik[i][1:]
            bokiem = _tabela_bokiem(czesci, podpis)
            if bokiem:
                if podpis:
                    del wynik[i:]
                wynik += [""] + bokiem + [""]
            else:
                wynik += [""] + _tabela_na_akapity(czesci) + [""]
            continue
        tekst = " ".join(czesci)
        if b["tag"] == "h1" or (b["spis"] and b["duze"] == b["znaki"]):
            if len(czesci) == 1:
                tytul = czesci[0]
                wynik += ["\001" + (tytul.capitalize() if tytul.isupper() else tytul), ""]
            elif b.get("kursywa_1"):      # "Jason Zweig" <br> "Słowo o Benjaminie Grahamie"
                wynik += ["\001" + " ".join(czesci[1:]), "\002" + czesci[0], ""]
            else:                         # "ROZDZIAŁ 1" <br> tytuł
                wynik += ["\001" + czesci[0].capitalize(), "\002" + " ".join(czesci[1:]), ""]
        elif b["duze"] == b["znaki"] or (b["grube"] == b["znaki"] and len(tekst) < 80):
            wynik += ["", "\002" + tekst, ""]
        elif b["align"] in ("center", "right"):
            wynik += ["\005" + c for c in czesci]     # np. motto: wersy rozdzielone <br>
        else:
            wynik.append("\006" + re.sub(r"^\^(\d+) ", r"\1. ", tekst))   # lista przypisów
    wynik = [re.sub(r"(\d)\^(\d+)/(\d+)", r"\1 \2/\3", l) for l in wynik]   # 28^1/4 -> 28 1/4
    return wynik + ["", "KONIEC"]


def mysli_nowoczesnego_polaka():
    # EPUB z Masterlabu: rozdziały to strona_0001..0013.xhtml (<h1> + akapity <p>).
    # Pomijamy okładkę, spis treści, stronę redakcyjną i ukryte znaki wodne.
    rozdzialy = czytaj_epub(ZRODLA / "Mysli_nowoczesnego_Polaka_Masterlab.epub")
    wynik = strona_tytulowa("Roman Dmowski", "Myśli nowoczesnego Polaka", "Wydanie piąte, Warszawa 1934")
    wynik[-1] = "Tekst: Wikiźródła / Masterlab (domena publiczna)"
    for nazwa, akapity in rozdzialy.items():
        if not nazwa.startswith("strona_"):
            continue
        for znacznik, tekst, _ in akapity:
            wynik += ["" + tekst] if znacznik.startswith("h") else ["" + tekst]
    return wynik + ["", "KONIEC"]


def _pdftotext(plik, *opcje):
    """Tekst PDF-a przez pdftotext (poppler; jest w Git for Windows w mingw64/bin).
    Usuwa ukryte spacje zerowej szerokości (U+200B, często z doklejoną zwykłą spacją)."""
    t = subprocess.run(["pdftotext", *opcje, "-enc", "UTF-8", str(plik), "-"],
                       capture_output=True, check=True).stdout.decode("utf-8")
    return re.sub("​ ?", "", t)


def bogactwo_narodow():
    # Pełne wydanie (PDF, 52 rozdziały). pdftotext daje dwie niedoskonałe wersje:
    #  - domyślna: 1 linia = 1 akapit, ale miejscami słowa wypadają z kolejności
    #    ("Okres ... intelektualnej samo, co banana" + osobno "wynosi", "tyle")
    #    i rozpadają się na kawałki ("dom owym", "ROZW AGĘ");
    #  - -raw: słowa poprawne i po kolei, ale tekst połamany na linie strony.
    # Bierzemy treść z -raw, a początki akapitów z wersji domyślnej: każdą jej linię
    # szukamy (same litery i cyfry) w -raw tuż za poprzednią. Linia zaczyna nowy akapit,
    # jeśli przed nią w -raw kończy się zdanie, albo to nagłówek / ramka "MYŚL ...".
    # Linie kontynuujące akapit po końcu strony i rozsypane słowa odpadają same.
    plik = ZRODLA / "Bogactwo narodow (Adam Smith) (z-library.sk, 1lib.sk, z-lib.sk).pdf"
    linie = [l.strip("\f ") for l in _pdftotext(plik).splitlines()]
    tekst = re.sub(r"(?<=\w-)\n", "", _pdftotext(plik, "-raw"))   # "Wal-\nMart"
    tekst = " ".join(tekst.split())
    pozycje = [i for i, ch in enumerate(tekst) if ch.isalnum()]
    alnum = "".join(tekst[i] for i in pozycje)
    klucz = lambda l: "".join(ch for ch in l if ch.isalnum())
    duze = lambda l: len(klucz(l)) > 3 and l.upper() == l and not klucz(l).isdigit()

    # treść: od wstępu (spis treści to jedna długa linia, więc nie pasuje)
    # do "MATERIAŁ ŹRÓDŁOWY" (przypisy do źródeł, w tekście nie ma do nich odnośników)
    start = [i for i, l in enumerate(linie) if klucz(l) == "WPROWADZENIE"][0]
    koniec = next(i for i, l in enumerate(linie) if klucz(l) == "MATERIAŁŹRÓDŁOWY")
    poz = alnum.find("WPROWADZENIE" + klucz(linie[start + 1])[:10])
    poczatki, przyjete = [], []
    for l in linie[start:koniec]:
        k = klucz(l)
        if len(k) < 3:
            continue
        # krótkie linie (np. rozsypane słowa) szukamy tylko tuż obok, długie dalej,
        # a bardzo długie w całej reszcie tekstu (żeby po zgubieniu się wrócić na trasę)
        krotka = len(k) < 15 and not duze(l)
        j = alnum.find(k[:12], poz, poz + (60 if krotka else 400))
        if j < 0 and len(k) >= 60:
            j = alnum.find(k[:40], poz)
        if j < 0:
            continue
        i = pozycje[j]
        # cytat i autor w ramce "MYŚL PRZEWODNIA" często nie kończą się kropką
        w_ramce = len(k) >= 15 and "MYŚLPRZEWODNIA" in [klucz(x) for x in przyjete[-3:]]
        if duze(l) or (przyjete and duze(przyjete[-1])) or w_ramce or                 tekst[:i].rstrip()[-1:] in ".!?\"”…:;)":
            poczatki.append(i)
            przyjete.append(l)
        elif krotka:
            continue           # odrzucone krótkie słowo mogło się trafić za daleko
        poz = j + len(k) - 5   # wersja domyślna bywa krótsza o rozsypane słowa
    poczatki.append(pozycje[alnum.find("MATERIAŁŹRÓDŁOWY", poz - 400)])
    akapity = [tekst[a:b].strip() for a, b in zip(poczatki, poczatki[1:])]

    wynik = strona_tytulowa("Karen McCreadie", "Adam Smith. Bogactwo narodów",
                            "przekład Dariusz Bakalarz")
    wynik[-1] = "\005Wydawnictwo Studio EMKA, Warszawa 2012"
    cytat = 0  # ile linii ramki "MYŚL PRZEWODNIA" (cytat + autor) zostało
    for a in akapity:
        if klucz(a) in ("MYŚLPRZEWODNIA", "MYŚLPODROZWAGĘ"):
            wynik += ["", "\002" + a]
            cytat = 2 if klucz(a) == "MYŚLPRZEWODNIA" else 0
        elif duze(a):
            wynik += ["\001" + a, ""]
        elif cytat:
            wynik.append("\005" + a)
            cytat -= 1
            if not cytat:
                wynik.append("")
        elif re.match(r"1[78]\d\d ", a):   # kalendarium: rozdziel lata
            wynik += ["\006" + r for r in re.split(r" (?=1[78]\d\d [A-ZŁŚŻ])", a)]
        else:
            wynik.append("\006" + a)
    return wynik + ["", "KONIEC"]


def bogactwo_narodow_smith():
    # Oryginał Smitha (Bellona/Dressler 2024, przekład PWN 1954). Plik zawiera tylko Księgę I
    # z pięciu - tak jak MOBI tego wydania. Cała treść w OEBPS/chapter_1.xhtml:
    # <h1> księga, <p class="CzT"> jej opis, <h2> rozdziały, <h3> części rozdziałów.
    # Słowa mają miękkie dywizy (U+00AD) - usuwa je oczysc(). Znak wodny w <div> jest pomijany.
    rozdzialy = czytaj_epub(ZRODLA / "Bogactwo narodów (Adam Smith) (z-library.sk, 1lib.sk, z-lib.sk).epub")
    wynik = strona_tytulowa("Adam Smith", "Bogactwo narodów", "Księga I", "",
                            "przekład: S. Wolff, O. Einfeld, Z. Sadowski,", "A. Prejbisz, B. Jasińska")
    wynik[-1] = "\005Wydawnictwo Bellona / Dressler, Warszawa 2024"
    for znacznik, tekst, klasa in rozdzialy["chapter_1.xhtml"]:
        if znacznik == "h1":
            wynik += ["\001" + tekst]
        elif "CzT" in klasa:
            wynik += ["\003" + tekst, ""]
        elif znacznik == "h2" and ": " in tekst:     # "Rozdział I: O podziale pracy"
            numer, tytul = tekst.split(": ", 1)
            wynik += ["\001" + numer, "\002" + tytul, ""]
        elif znacznik == "h2":
            wynik += ["\001" + tekst, ""]
        elif znacznik == "h3":
            wynik += ["", "\002" + tekst, ""]
        else:
            wynik.append("\006" + tekst)
    return wynik + ["", "\005KONIEC KSIĘGI I"]


def kwantechizm():
    # EPUB (calibre z Woblinka): text/part0001 dedykacja, 0002 wstęp, części (p.r + p.r1)
    # i rozdziały (p.r2 + p.r3), 0021 słowniczek (<li>). Okładka i stopka redakcyjna pominięte.
    rozdzialy = czytaj_epub(ZRODLA / "Kwantechizm 2.0, czyli klatka na ludzi (Andrzej Dragan) "
                                     "(z-library.sk, 1lib.sk, z-lib.sk).epub")
    wynik = strona_tytulowa("Andrzej Dragan", "Kwantechizm 2.0", "czyli klatka na ludzi")
    wynik[-1] = "\005Wydawnictwo Otwarte, Kraków 2022"
    tytuly = {"r": "\001", "r2": "\001", "r1": "\002", "r3": "\002"}
    for nazwa in [f"part{i:04d}.html" for i in range(1, 22)]:
        for znacznik, tekst, klasa in rozdzialy[nazwa]:
            if znacznik.startswith("h"):            # puste <h1>/<h2> są już odfiltrowane
                wynik += ["\001" + tekst, ""]
            elif klasa in tytuly:
                wynik += [tytuly[klasa] + tekst] + ([""] if tytuly[klasa] == "\002" else [])
            elif tekst == "† † †":
                wynik += ["", "\005* * *", ""]
            elif klasa == "cytat2":                 # wiersz Tuwima - wersy
                wynik.append(tekst)
            elif klasa in ("styl1", "cytat1", "cytat3", "separate", "separate1", "r_dedykacja"):
                wynik.append("\005" + tekst)
            else:                                   # styl, calibre5, cytat, separate2, li
                wynik.append("\006" + tekst)
    return wynik + ["", "KONIEC"]

_CYR = dict(zip("абвгдзийклмнопрстуфхцыэ", ["a","b","w","g","d","z","i","j","k","ł","m","n","o","p","r","s","t","u","f","ch","c","y","e"]))
_CYR.update({"ж": "ż", "ч": "cz", "ш": "sz", "щ": "szcz", "ъ": "", "ь": ""})
_MIEKKIE = {"н": "ń", "с": "ś", "з": "ź", "т": "ć", "д": "dź", "л": "l"}


def _cyrylica(tekst):
    """Transkrypcja rosyjskiej cyrylicy na polski alfabet (czcionka czytnika nie ma cyrylicy)."""
    wynik, poprz = [], " "
    for i, z in enumerate(tekst):
        m = z.lower()
        nast = tekst[i + 1].lower() if i + 1 < len(tekst) else " "
        if m in "еёюя":
            rdzen = {"е": "e", "ё": "o", "ю": "u", "я": "a"}[m]
            if poprz == "л" or (poprz in "жшчщц" and m == "е"):
                t = rdzen
            elif "а" <= poprz <= "я" and poprz not in "аеёиоуыэюяъь":
                t = "i" + rdzen
            else:
                t = "j" + rdzen
        elif m == "и" and poprz in "жшц":
            t = "y"
        elif m == "л" and nast in "еёюяиь":
            t = "l"
        elif m in _MIEKKIE and nast == "ь":
            t = _MIEKKIE[m]
        elif m in _CYR:
            t = _CYR[m]
        else:
            wynik.append(z)
            poprz = m
            continue
        wynik.append(t[:1].upper() + t[1:] if z != m and t else t)
        poprz = m
    return "".join(wynik)


def cholod(czesc):
    # EPUB z Wydawnictwa Literackiego (eLitera): wstęp, notesy Widucha, rejs, posłowie, przypis.
    # Akapity <p> z klasami chapter_title / chapter_date / paragraph_center / footnote.
    # Całość (~680 KB) nie mieści się w wolnym miejscu czytnika, więc są dwie części:
    # 1 = wstęp, pierwszy notes, rejs; 2 = drugi notes, posłowie, przypisy (od chapter3).
    rozdzialy = czytaj_epub(ZRODLA / "Chołod (Szczepan Twardoch) (z-library.sk, 1lib.sk, z-lib.sk).epub")
    wynik = strona_tytulowa("Szczepan Twardoch", "Chołod", f"Część {czesc} z 2")
    wynik[-1] = "\005Wydawnictwo Literackie, Kraków 2022"
    nazwy = list(rozdzialy)
    podzial = nazwy.index("chapter3_8.xhtml")
    for nazwa in (nazwy[:podzial] if czesc == 1 else nazwy[podzial:]):
        akapity = rozdzialy[nazwa]
        for _, tekst, klasa in akapity:
            tekst = unicodedata.normalize("NFC", tekst.replace("\u00ad", "")).replace("\u0301", "")
            tekst = _cyrylica(tekst).replace("β", "ss")
            if klasa == "chapter_title":
                wynik += ["\001" + tekst, ""]
            elif klasa == "chapter_date":
                wynik += ["", "\002" + tekst, ""]
            elif klasa == "paragraph_center":
                wynik += ["", "\005" + tekst, ""]
            else:
                wynik.append("\006" + tekst)
    return wynik + ["", "KONIEC CZĘŚCI 1 - dalej: Chołod, część 2" if czesc == 1 else "KONIEC"]


# nazwa pliku, tytuł i autor do menu, funkcja tworząca tekst
KSIAZKI = [
    ("pan_tadeusz", "Pan Tadeusz", "Adam Mickiewicz", pan_tadeusz),
    ("treny", "Treny", "Jan Kochanowski", treny),
    ("boska_komedia", "Boska Komedia", "Dante Alighieri", boska_komedia),
    ("mysli_nowoczesnego_polaka", "Myśli nowoczesnego Polaka", "Roman Dmowski", mysli_nowoczesnego_polaka),
    ("bogactwo_narodow", "Bogactwo narodów, Księga I", "Adam Smith", bogactwo_narodow_smith),
    ("bogactwo_narodow_omowienie", "Bogactwo narodów - omówienie", "Karen McCreadie", bogactwo_narodow),
    ("kwantechizm", "Kwantechizm 2.0", "Andrzej Dragan", kwantechizm),
    ("inteligentny_inwestor", "Inteligentny inwestor", "Benjamin Graham", inteligentny_inwestor),
    ("cholod_1", "Chołod, cz. 1", "Szczepan Twardoch", lambda: cholod(1)),
    ("cholod_2", "Chołod, cz. 2", "Szczepan Twardoch", lambda: cholod(2)),
]


def oczysc(linie):
    """Zamienia brakujące znaki, scala puste linie, usuwa puste na końcu."""
    czyste = []
    for l in linie:
        l = unicodedata.normalize("NFC", l)  # "ą" zapisane jako a + ogonek
        for a, b in ZAMIANY.items():
            l = l.replace(a, b)
        if l == "" and czyste and czyste[-1] == "":
            continue
        czyste.append(l)
    while czyste and czyste[-1] == "":
        czyste.pop()
    return czyste


CEL.mkdir(exist_ok=True)
for nazwa, tytul, autor, funkcja in KSIAZKI:
    linie = oczysc(funkcja())
    plik = CEL / f"{nazwa}.txt"
    with plik.open("w", encoding="utf-8", newline="\n") as f:
        f.write(f"#CZYTNIK|{tytul}|{autor}\n")
        for l in linie:
            f.write(l + "\n")
    print(f"{tytul}: {len(linie)} linii, {plik.stat().st_size} bajtów -> {plik}")
