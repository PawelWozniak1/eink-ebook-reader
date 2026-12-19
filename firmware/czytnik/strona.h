// Strona pokazywana w przeglądarce w trybie WiFi (siec.ino).
// Książki przerabia sama strona, w przeglądarce telefonu albo komputera:
//  - TXT z Wolnych Lektur (funkcja przygotuj), tak jak przygotuj_ksiazke.py,
//  - EPUB (to ZIP z plikami XHTML) i MOBI bez DRM (HTML spakowany PalmDOC).
// Wynik to plik czytnika: nagłówek #CZYTNIK|tytuł|autor i znaczniki rozdziałów.
// Za duża książka dzieli się na części; te, które się nie mieszczą, można pobrać na później.
#pragma once

const char STRONA[] PROGMEM = R"rawliteral(<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Czytnik</title>
<style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:0 auto;padding:16px;background:#f4f2ec;color:#222}
h1{font-size:1.6em;margin:.2em 0 .6em}
section{background:#fff;border-radius:10px;padding:14px 16px;margin-bottom:16px;box-shadow:0 1px 3px #0002}
h2{font-size:1.15em;margin:0 0 .6em}
.k{display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #eee}
.k:first-child{border-top:0}
.k div{flex:1}
.k small{color:#666}
button{font:inherit;padding:8px 14px;border:0;border-radius:8px;background:#2d5d8a;color:#fff;cursor:pointer}
button.usun{background:#b33;padding:6px 10px}
button:disabled{opacity:.5}
input[type=text],input[type=password]{font:inherit;width:100%;box-sizing:border-box;padding:8px;margin:4px 0 10px;border:1px solid #bbb;border-radius:6px}
progress{width:100%;height:14px}
.info{color:#555;font-size:.9em}
#stan div{margin:4px 0}
</style>
</head>
<body>
<h1>📖 Czytnik</h1>

<section>
<h2>Gra</h2>
<p class="info">Kółko i krzyżyk na dwa telefony połączone z czytnikiem.</p>
<p><button onclick="location.href='/gra'">Zagraj w kółko i krzyżyk</button></p>
</section>

<section>
<h2>Książki</h2>
<div id="lista">Wczytuję…</div>
<p class="info" id="miejsce"></p>
</section>

<section>
<h2>Dodaj książkę</h2>
<p class="info">Wybierz książkę w formacie <b>EPUB</b>, <b>MOBI</b> albo <b>TXT</b> z <b>wolnelektury.pl</b>
(można kilka naraz). Strona sama przerobi ją dla czytnika. Książki z zabezpieczeniem DRM
(np. kupione na Kindle) nie zadziałają. Plik o tej samej nazwie zostanie zastąpiony.</p>
<input type="file" id="pliki" accept=".epub,.mobi,.azw,.azw3,.prc,.txt,application/epub+zip,text/plain" multiple>
<p><label><input type="checkbox" id="przypisy"> Dołącz przypisy (objaśnienia trafią na koniec rozdziału albo książki, w tekście zostaną numerki [1])</label></p>
<p><button id="wgraj">Wgraj</button></p>
<progress id="postep" value="0" max="1" hidden></progress>
<p id="teraz" class="info"></p>
<div id="stan"></div>
</section>

<section>
<h2>Domowa sieć WiFi</h2>
<p class="info" id="siecInfo"></p>
<form id="siec">
<label>Nazwa sieci<input type="text" name="ssid" id="ssid" autocomplete="off"></label>
<label>Hasło<input type="password" name="haslo" placeholder="puste = bez zmian"></label>
<button>Zapisz</button> <span id="siecStan"></span>
</form>
</section>

<section>
<h2>Aktualizacja programu</h2>
<p class="info">W Arduino IDE: <i>Szkic → Eksportuj skompilowany plik binarny</i>.
Potem wybierz tutaj plik <b>czytnik.ino.bin</b> z folderu <i>build</i> obok szkicu
(nie ten z „merged” w nazwie).</p>
<input type="file" id="bin" accept=".bin">
<p><button id="aktualizuj">Wgraj program</button></p>
<progress id="postepBin" value="0" max="1" hidden></progress>
<p id="stanBin"></p>
</section>

<script>
const $ = id => document.getElementById(id);
const kb = n => n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.round(n / 1024) + ' KB';
const PL = {'ą': 'a', 'ć': 'c', 'ę': 'e', 'ł': 'l', 'ń': 'n', 'ó': 'o', 'ś': 's', 'ź': 'z', 'ż': 'z'};

// bezpieczna nazwa pliku, np. "Pan Tadeusz" -> "pan_tadeusz"
function slug(s) {
  s = s.toLowerCase().replace(/[ąćęłńóśźż]/g, c => PL[c]).normalize('NFD').replace(/[̀-ͯ]/g, '');
  return s.replace(/[^a-z0-9]+/g, '_').replace(/^_+/, '').slice(0, 24).replace(/_+$/, '') || 'ksiazka';
}

// ===== znaki =====
// Czcionki czytnika (u8g2 "_te") mają ASCII, Latin-1 i Latin Extended-A (polskie litery)
// oraz kilka znaków dalej. Reszta jest zamieniana na podobne znaki albo wypada.
const ZAKRESY = [0x20, 0x7e, 0xa0, 0x17e, 0x186, 0x186, 0x189, 0x189, 0x18e, 0x18e, 0x192, 0x192, 0x197, 0x197,
  0x19a, 0x19a, 0x19d, 0x19d, 0x19f, 0x1a1, 0x1a7, 0x1a8, 0x1ae, 0x1b0, 0x1b5, 0x1b6, 0x1bb, 0x1bc, 0x1c0, 0x1c0,
  0x1c2, 0x1c3, 0x1cd, 0x1ed, 0x1f0, 0x1f0, 0x1f4, 0x1f5, 0x1f8, 0x21b, 0x21e, 0x21f, 0x226, 0x233, 0x20ac, 0x20ac];
function wCzcionce(k) {
  for (let i = 0; i < ZAKRESY.length; i += 2) if (k >= ZAKRESY[i] && k <= ZAKRESY[i + 1]) return true;
  return false;
}
const ZAMIANY = {'—': '-', '–': '-', '‐': '-', '‑': '-', '‒': '-', '―': '-', '−': '-', '…': '...',
  '„': '"', '”': '"', '“': '"', '‟': '"', '«': '"', '»': '"', '‹': "'", '›': "'", '’': "'", '‘': "'", '‚': ',',
  '‛': "'", '′': "'", '″': '"', '\u00a0': ' ', '•': '-', '◦': '-', '▪': '-', '■': '-', '●': '-', '‣': '-',
  '∙': '·', '∗': '*', '†': '+', '‡': '++', '→': '->', '←': '<-', '↔': '<->', '⇒': '=>', '⇐': '<=',
  '≤': '<=', '≥': '>=', '≠': '!=', '≈': '~', '∼': '~', '∞': 'nieskończoność', '√': 'pierwiastek z ',
  '™': '(TM)', '№': 'Nr', '℃': '°C', '⅓': '1/3', '⅔': '2/3', '⅛': '1/8', '⁄': '/', '∕': '/', '⟨': '<',
  '⟩': '>', '〈': '<', '〉': '>', '✓': 'v', '✔': 'v', '✗': 'x', '✘': 'x', '★': '*', '☆': '*', '◆': '*',
  '♦': '*', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl', 'ﬅ': 'st', 'ﬆ': 'st', 'ẞ': 'SS',
  'Ω': 'Omega', '\u2028': ' ', '\u2029': ' ', '\t': ' ', '\n': ' ', '\r': ' '};
const INDEKSY = '⁰¹²³⁴⁵⁶⁷⁸⁹';

// rosyjska (i ukraińska) cyrylica -> polski alfabet, jak w przygotuj_ksiazke.py
const CYR = {а: 'a', б: 'b', в: 'w', г: 'g', д: 'd', з: 'z', и: 'i', й: 'j', к: 'k', л: 'ł', м: 'm', н: 'n',
  о: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'ch', ц: 'c', ы: 'y', э: 'e', ж: 'ż', ч: 'cz',
  ш: 'sz', щ: 'szcz', ъ: '', ь: '', і: 'i', ї: 'ji', є: 'je', ґ: 'g', ў: 'u'};
const MIEKKIE = {н: 'ń', с: 'ś', з: 'ź', т: 'ć', д: 'dź', л: 'l'};
function cyrylica(tekst) {
  let wynik = '', poprz = ' ';
  const znaki = [...tekst];
  znaki.forEach((z, i) => {
    const m = z.toLowerCase(), nast = (znaki[i + 1] || ' ').toLowerCase();
    let t;
    if ('еёюя'.includes(m)) {
      const rdzen = {е: 'e', ё: 'o', ю: 'u', я: 'a'}[m];
      if (poprz === 'л' || ('жшчщц'.includes(poprz) && m === 'е')) t = rdzen;
      else if (poprz >= 'а' && poprz <= 'я' && !'аеёиоуыэюяъь'.includes(poprz)) t = 'i' + rdzen;
      else t = 'j' + rdzen;
    } else if (m === 'и' && 'жшц'.includes(poprz)) t = 'y';
    else if (m === 'л' && 'еёюяиь'.includes(nast)) t = 'l';
    else if (MIEKKIE[m] && nast === 'ь') t = MIEKKIE[m];
    else if (m in CYR) t = CYR[m];
    else { wynik += z; poprz = m; return; }
    wynik += z !== m && t ? t[0].toUpperCase() + t.slice(1) : t;
    poprz = m;
  });
  return wynik;
}

// greka: pojedyncza litera (np. we wzorze) -> nazwa, całe słowo -> litery łacińskie
const GREKA = 'αaβbγgδdεeζzηeθthιiκkλlμmνnξksοoπpρrσsςsτtυyφfχchψpsωo';
const NAZWY_GRECKIE = {α: 'alfa', β: 'beta', γ: 'gamma', δ: 'delta', ε: 'epsilon', ζ: 'dzeta', η: 'eta',
  θ: 'theta', ι: 'jota', κ: 'kappa', λ: 'lambda', μ: 'mi', ν: 'ni', ξ: 'ksi', ο: 'omikron', π: 'pi', ρ: 'ro',
  σ: 'sigma', ς: 'sigma', τ: 'tau', υ: 'ypsilon', φ: 'fi', χ: 'chi', ψ: 'psi', ω: 'omega'};
function greka(tekst) {
  return tekst.replace(/[\u0370-\u03ff\u1f00-\u1fff]+/g, (slowo, gdzie, calosc) => {
    const s = slowo.normalize('NFD').replace(/[\u0300-\u036f\u0345]/g, '');
    const duza = c => c !== c.toLowerCase();
    const wSlowie = /\p{L}/u.test(calosc[gdzie - 1] || '') || /\p{L}/u.test(calosc[gdzie + slowo.length] || '');
    if (s === 'β' && wSlowie) return 'ss';
    if ([...s].length === 1 && !wSlowie) {
      const n = NAZWY_GRECKIE[s.toLowerCase()] || '';
      return duza(s) ? n.charAt(0).toUpperCase() + n.slice(1) : n;
    }
    return [...s].map(c => {
      const i = GREKA.indexOf(c.toLowerCase());
      if (i < 0) return '';
      const t = GREKA.slice(i + 1).match(/^[a-z]+/)[0];
      return duza(c) ? t[0].toUpperCase() + t.slice(1) : t;
    }).join('');
  });
}

// zamienia znaki, których czytnik nie narysuje
function znakiCzytnika(t) {
  t = t.normalize('NFC').replace(/[\u00ad\u200b-\u200f\u2060\ufeff\u034f\u0300-\u036f]/g, '');
  if (/[\u0400-\u04ff]/.test(t)) t = cyrylica(t);
  if (/[\u0370-\u03ff\u1f00-\u1fff]/.test(t)) t = greka(t);
  let w = '';
  for (const z of t) {
    const k = z.codePointAt(0);
    if (k >= 0x20 && k < 0x7f) w += z;
    else if (z in ZAMIANY) w += ZAMIANY[z];
    else if ((k >= 0x2000 && k <= 0x200a) || k === 0x202f || k === 0x205f || k === 0x3000) w += ' ';
    else if (k >= 0x2070 && k <= 0x2079 && !wCzcionce(k)) w += '^' + INDEKSY.indexOf(z);
    else if (k >= 0x2080 && k <= 0x2089) w += k - 0x2080;
    else if (wCzcionce(k)) w += z;
    else {
      const baza = z.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
      if (baza && [...baza].every(c => wCzcionce(c.codePointAt(0)))) w += baza;
    }
  }
  return w;
}

const strona = (autor, tytul, podtytuly, stopka) =>
  ['\x05', '\x05' + autor, '', '\x04' + tytul, '', ...podtytuly.map(p => '\x05' + p), '', '', ...(stopka ? ['\x05' + stopka] : [])];

// jedna pusta linia zamiast kilku, bez pustych na początku i końcu
function bezPustych(linie) {
  const czyste = [];
  for (const l of linie) {
    if (l === '' && (!czyste.length || czyste[czyste.length - 1] === '')) continue;
    czyste.push(l);
  }
  while (czyste.length && czyste[czyste.length - 1] === '') czyste.pop();
  return czyste;
}

// ===== TXT =====
// Zamienia TXT z Wolnych Lektur na format czytnika. Plik już przygotowany
// (z przygotuj_ksiazke.py, zaczyna się od #CZYTNIK|) zostaje bez zmian.
// Zwraca {tytul, autor, strona: strona tytułowa, tekst: reszta linii}.
function przygotuj(tekst, nazwaPliku) {
  tekst = tekst.replace(/^﻿/, '').replace(/\r\n?/g, '\n');
  if (tekst.startsWith('#CZYTNIK|')) {
    const linie = tekst.replace(/\n$/, '').split('\n');
    const [, tytul, autor = ''] = linie[0].split('|');
    return {tytul, autor, strona: [], tekst: linie.slice(1)};
  }

  let linie = tekst.split('\n');
  const stopka = linie.indexOf('-----');  // stopka licencyjna
  if (stopka >= 0) linie = linie.slice(0, stopka);
  linie = linie.map(l => znakiCzytnika(l).replace(/\s+$/, ''));

  // początek pliku: autor, pusta linia, tytuł, podtytuły, ISBN, puste linie
  const autor = (linie[0] || '').trim();
  const tytul = (linie[2] || '').trim() || nazwaPliku.replace(/\.txt$/i, '');
  let i = 3;
  const podtytuly = [];
  while (i < linie.length && linie[i].trim() && !/^ISBN/.test(linie[i])) podtytuly.push(linie[i++].trim());
  while (i < linie.length && (!linie[i].trim() || /^ISBN/.test(linie[i]))) i++;

  // Proza (np. Lalka): każdy akapit to jedna długa linia, akapity oddziela pusta linia.
  // Wiersz (np. Pan Tadeusz): krótkie wersy, zwrotki oddziela pusta linia.
  const tekstKsiazki = linie.slice(i).filter(l => l.trim());
  const razem = tekstKsiazki.reduce((s, l) => s + l.length, 0);
  const wDlugich = tekstKsiazki.filter(l => l.length > 100).reduce((s, l) => s + l.length, 0);
  const proza = wDlugich > razem / 2;

  // Wolne Lektury dają co najmniej 3 puste linie przed nagłówkiem (akapity i zwrotki mają 1).
  // Krótki nagłówek tuż pod innym (np. "Zamek" pod "Księga druga") to podtytuł,
  // chyba że sam wygląda na rozdział (np. "I. Jak wygląda firma..." pod "Tom I").
  const ROZDZIAL = /^(rozdział|księga|część|tom|akt|scena|odsłona|epilog|prolog|zakończenie|wstęp)(?=[\s.:]|$)|^[IVXLC]+(\.|$)/i;
  const wynik = [];
  let puste = 0, pierwsza = true, poNaglowku = false;
  for (; i < linie.length; i++) {
    const l = linie[i].replace(/\*([^*]+)\*/g, '$1');  // *wyróżnienie* -> wyróżnienie
    const t = l.trim();
    if (!t) { puste++; continue; }
    if (t.length < 100 && (puste >= 3 || (pierwsza && ROZDZIAL.test(t)))) {
      wynik.push((poNaglowku && !ROZDZIAL.test(t) ? '\x02' : '\x01') + t, '');
      poNaglowku = true;
    } else {
      if (proza) wynik.push('\x06' + t);   // akapit: wcięty i wyjustowany, bez odstępu
      else {
        if (puste && !poNaglowku) wynik.push('');  // odstęp między zwrotkami
        wynik.push(l);
      }
      poNaglowku = false;
    }
    puste = 0;
    pierwsza = false;
  }

  return {tytul, autor, strona: strona(autor, tytul, podtytuly, 'Tekst: wolnelektury.pl (domena publiczna)'),
          tekst: [...bezPustych(wynik), '', 'KONIEC']};
}

// ===== EPUB i MOBI: odczyt =====
const latin1 = b => new TextDecoder('latin1').decode(b);
const zwin = t => t.replace(/\s+/g, ' ').trim();
const nazwaTagu = e => e.localName.toLowerCase().replace(/^.*:(?=.)/, '');
// elementy o danej nazwie (bez przestrzeni nazw, np. dc:title -> title)
const elementy = (gdzie, nazwa) => [...gdzie.getElementsByTagName('*')].filter(e => nazwaTagu(e) === nazwa);
// atrybut bez przestrzeni nazw, np. epub:type -> type
const atrybut = (e, nazwa) => {
  for (const a of e.attributes) if (a.localName === nazwa || a.name.endsWith(':' + nazwa)) return a.value;
  return '';
};
const klasy = e => (e.getAttribute('class') || '').split(/\s+/).filter(Boolean);

function dekoduj(bajty) {
  const m = latin1(bajty.subarray(0, 400)).match(/encoding\s*=\s*["']([\w.:-]+)|charset=["']?([\w-]+)/i);
  try { return new TextDecoder(m ? m[1] || m[2] : 'utf-8').decode(bajty); }
  catch (e) { return new TextDecoder().decode(bajty); }
}

function parsuj(tekst, typ) {
  const d = new DOMParser().parseFromString(tekst, typ || 'application/xhtml+xml');
  if (!d.getElementsByTagName('parsererror').length && d.documentElement) return d;
  // np. &nbsp; bez deklaracji - wtedy luźniejszy parser HTML
  return new DOMParser().parseFromString(tekst.replace(/^\s*<\?xml[^>]*>/, ''), 'text/html');
}

async function otworzZip(dane) {
  const v = new DataView(dane.buffer, dane.byteOffset, dane.byteLength);
  let k = dane.length - 22;
  while (k >= 0 && v.getUint32(k, true) !== 0x06054b50) k--;
  if (k < 0) throw new Error('uszkodzony plik EPUB');
  const pliki = new Map();
  for (let i = 0, p = v.getUint32(k + 16, true), ile = v.getUint16(k + 10, true); i < ile; i++) {
    if (v.getUint32(p, true) !== 0x02014b50) break;
    const dlNazwy = v.getUint16(p + 28, true);
    pliki.set(new TextDecoder().decode(dane.subarray(p + 46, p + 46 + dlNazwy)),
              {metoda: v.getUint16(p + 10, true), rozmiar: v.getUint32(p + 20, true), adres: v.getUint32(p + 42, true)});
    p += 46 + dlNazwy + v.getUint16(p + 30, true) + v.getUint16(p + 32, true);
  }
  return async nazwa => {
    const f = pliki.get(nazwa);
    if (!f) return null;
    const start = f.adres + 30 + v.getUint16(f.adres + 26, true) + v.getUint16(f.adres + 28, true);
    const surowe = dane.subarray(start, start + f.rozmiar);
    if (f.metoda === 0) return surowe;
    if (f.metoda !== 8) throw new Error('nieznana kompresja w pliku EPUB');
    const s = new Blob([surowe]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Uint8Array(await new Response(s).arrayBuffer());
  };
}

// "OEBPS/text/a.xhtml" + "../img/b.png#x" -> ["OEBPS/img/b.png", "x"]
function rozbijHref(baza, href) {
  const h = href.indexOf('#');
  let p = h < 0 ? href : href.slice(0, h), kotwica = h < 0 ? '' : href.slice(h + 1);
  try { p = decodeURIComponent(p); kotwica = decodeURIComponent(kotwica); } catch (e) {}
  if (!p) return [baza, kotwica];
  const wynik = [];
  for (const c of (baza.slice(0, baza.lastIndexOf('/') + 1) + p).split('/')) {
    if (c === '..') wynik.pop();
    else if (c && c !== '.') wynik.push(c);
  }
  return [wynik.join('/'), kotwica];
}

// "Smith, Adam" -> "Adam Smith"
const imieNazwisko = s => s.replace(/^([^,]+),\s*([^,]+)$/, '$2 $1');

// strony pomijane w całości (okładka, strona tytułowa, prawa autorskie, spis treści)
const TYPY_POMIJANE = /^(cover|title-?page|copyright(-page)?|toc|colophon|index|loi|lot|imprint)$/i;

// Zwraca {tytul, autor, wydawca, rok, dokumenty: [{sciezka, dok, pomin}], spis: [{klucz, tytul, poziom}], css}
async function czytajEpub(dane) {
  const czytaj = await otworzZip(dane);
  const kontener = await czytaj('META-INF/container.xml');
  if (!kontener) throw new Error('to nie jest plik EPUB');
  const szyfr = await czytaj('META-INF/encryption.xml');
  if (szyfr && /\.x?html?["']/i.test(dekoduj(szyfr))) throw new Error('książka jest zabezpieczona (DRM)');
  const sciezkaOpf = (dekoduj(kontener).match(/full-path\s*=\s*["']([^"']+)/) || [])[1];
  const opfBajty = sciezkaOpf && await czytaj(sciezkaOpf);
  if (!opfBajty) throw new Error('uszkodzony plik EPUB (brak opisu książki)');
  const opf = parsuj(dekoduj(opfBajty), 'application/xml');

  // metadane; tłumacz, ilustrator itp. to nie autor
  const meta = n => elementy(opf, n).map(e => zwin(e.textContent)).filter(Boolean);
  const role = new Map(elementy(opf, 'meta').filter(m => m.getAttribute('property') === 'role')
                       .map(m => [(m.getAttribute('refines') || '').slice(1), zwin(m.textContent)]));
  const tworcy = elementy(opf, 'creator').map(e => ({kto: zwin(e.textContent), rola: atrybut(e, 'role') || role.get(e.getAttribute('id')) || ''}))
                                         .filter(t => t.kto);
  const autorzy = tworcy.filter(t => !t.rola || t.rola === 'aut');
  const ksiazka = {
    tytul: meta('title')[0] || '',
    autor: (autorzy.length ? autorzy : tworcy.slice(0, 1)).slice(0, 3).map(t => imieNazwisko(t.kto)).join(', '),
    wydawca: meta('publisher')[0] || '',
    rok: ((meta('date')[0] || '').match(/\d{4}/) || [''])[0],
    dokumenty: [], spis: [], css: new Map()
  };
  ksiazka.wl = /wolne ?lektury|nowoczesna polska/i.test(ksiazka.wydawca);

  const manifest = new Map();
  for (const e of elementy(opf, 'item')) {
    manifest.set(e.getAttribute('id'), {sciezka: rozbijHref(sciezkaOpf, e.getAttribute('href') || '')[0],
                                        typ: e.getAttribute('media-type') || '', wlasciwosci: e.getAttribute('properties') || ''});
  }

  // strony do pominięcia: sciezka -> true (cała strona) / false (odnośnik do miejsca w środku)
  const pomijane = new Map();
  const pomin = ([sciezka, kotwica]) => pomijane.set(sciezka, pomijane.get(sciezka) || !kotwica);
  for (const e of elementy(opf, 'reference')) if (TYPY_POMIJANE.test(e.getAttribute('type') || '')) pomin(rozbijHref(sciezkaOpf, e.getAttribute('href') || ''));

  // spis treści: EPUB 3 (nav) albo EPUB 2 (NCX)
  const nav = [...manifest.values()].find(m => /(^|\s)nav(\s|$)/.test(m.wlasciwosci));
  if (nav) {
    const b = await czytaj(nav.sciezka);
    const d = b && parsuj(dekoduj(b));
    for (const n of d ? elementy(d, 'nav') : []) {
      const typ = atrybut(n, 'type') + ' ' + (n.getAttribute('role') || '');
      for (const a of elementy(n, 'a')) {
        if (!a.getAttribute('href')) continue;
        const cel = rozbijHref(nav.sciezka, a.getAttribute('href'));
        if (/landmarks/.test(typ)) { if (TYPY_POMIJANE.test(atrybut(a, 'type'))) pomin(cel); continue; }
        if (!/toc/.test(typ)) continue;
        let poziom = 0;
        for (let e = a; e && e !== n; e = e.parentNode) if (nazwaTagu(e) === 'li') poziom++;
        ksiazka.spis.push({klucz: cel.join('#'), tytul: zwin(a.textContent), poziom: Math.max(poziom, 1)});
      }
    }
  }
  const spine = elementy(opf, 'spine')[0];
  const ncx = manifest.get(spine && spine.getAttribute('toc')) || [...manifest.values()].find(m => /dtbncx/.test(m.typ));
  if (!ksiazka.spis.length && ncx) {
    const b = await czytaj(ncx.sciezka);
    for (const p of b ? elementy(parsuj(dekoduj(b), 'application/xml'), 'navpoint') : []) {
      const tekst = elementy(p, 'text')[0], cel = elementy(p, 'content')[0];
      if (!tekst || !cel) continue;
      let poziom = 0;
      for (let e = p; e; e = e.parentNode) if (e.nodeType === 1 && nazwaTagu(e) === 'navpoint') poziom++;
      ksiazka.spis.push({klucz: rozbijHref(ncx.sciezka, cel.getAttribute('src') || '').join('#'), tytul: zwin(tekst.textContent), poziom});
    }
  }

  // style: które klasy są wyśrodkowane, pogrubione, większe albo ukryte
  for (const m of manifest.values()) if (/css/.test(m.typ)) { const b = await czytaj(m.sciezka); if (b) czytajCss(dekoduj(b), ksiazka.css); }

  // treść w kolejności czytania (spine); strony "linear=no" to dodatki
  for (const e of spine ? elementy(spine, 'itemref') : []) {
    const m = manifest.get(e.getAttribute('idref'));
    if (!m || m === nav || e.getAttribute('linear') === 'no' || !/html|xml/.test(m.typ)) continue;
    const b = await czytaj(m.sciezka);
    if (!b) continue;
    const dok = parsuj(dekoduj(b));
    for (const s of dok.getElementsByTagName('style')) czytajCss(s.textContent, ksiazka.css);
    const p = pomijane.get(m.sciezka);
    // np. strona tytułowa z kotwicą na samym początku: krótka, więc też do pominięcia
    const nazwa = m.sciezka.split('/').pop();
    const tekst = zwin(dok.documentElement.textContent);
    ksiazka.dokumenty.push({sciezka: m.sciezka, dok,
      pomin: p === true || (tekst.length < 5000 && ileStopki(tekst) >= 2) || (p === false && zwin(dok.documentElement.textContent).length < 3000) ||
             /^jacket\d*\.x?html?$/i.test(nazwa) ||   // opis książki doklejany przez Calibre
             (ksiazka.wl && /^(title|support|last|fund\d*)\.x?html?$/i.test(nazwa))});
  }
  return ksiazka;
}

function czytajCss(css, mapa) {
  css = css.replace(/\/\*[\s\S]*?\*\//g, '');
  for (const [, selektory, cialo] of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
    const cechy = {
      srodek: /text-align\s*:\s*center/i.test(cialo),
      gruby: /font-weight\s*:\s*(bold|bolder|[6-9]00)/i.test(cialo),
      duzy: /font-size\s*:\s*(x*-?large|larger|(1\.[2-9]\d*|[2-9](\.\d+)?)\s*r?em|(1[2-9]\d|[2-9]\d\d)\s*%)/i.test(cialo),
      ukryty: /display\s*:\s*none|visibility\s*:\s*hidden/i.test(cialo) || MALUTKI.test(cialo)
    };
    if (!Object.values(cechy).some(Boolean)) continue;
    for (const s of selektory.split(',')) {
      const ostatni = s.trim().split(/[\s>+~]+/).pop() || '';
      const k = ostatni.match(/\.[\w-]+/g);
      if (!k || k.length !== 1 || /:/.test(ostatni)) continue;  // tylko proste ".klasa" / "p.klasa"
      const stare = mapa.get(k[0].slice(1)) || {};
      for (const c in cechy) stare[c] = stare[c] || cechy[c];
      mapa.set(k[0].slice(1), stare);
    }
  }
}
// tekst tak mały, że niewidoczny (np. ukryty znak wodny)
const MALUTKI = /font-size\s*:\s*(0+(\.0\d*)?(px|pt|em|rem|%)?|[0-2](\.\d+)?px|0?\.[01]\d*r?em)\s*(;|!|$)/i;

function palmdoc(d, wyj, w) {
  for (let i = 0; i < d.length; ) {
    const c = d[i++];
    if (c === 0 || (c >= 9 && c <= 0x7f)) wyj[w++] = c;
    else if (c <= 8) for (let j = 0; j < c; j++) wyj[w++] = d[i++];   // c bajtów bez zmian
    else if (c >= 0xc0) { wyj[w++] = 32; wyj[w++] = c ^ 0x80; }     // spacja + znak
    else {                                                            // powtórzenie: odległość 11 bitów, długość 3 bity
      const x = (c << 8) | d[i++], odl = (x >> 3) & 0x7ff, dl = (x & 7) + 3;
      for (let j = 0; j < dl; j++, w++) wyj[w] = wyj[w - odl];
    }
  }
  return w;
}

// MOBI: rekordy tekstu (PalmDOC) sklejone w jeden HTML. Odnośniki filepos= to pozycje
// w tych bajtach, więc przed dekodowaniem wstawiamy tam kotwice <a id="fpN">.
function czytajMobi(dane) {
  const v = new DataView(dane.buffer, dane.byteOffset, dane.byteLength);
  const n = v.getUint16(76), adres = i => i < n ? v.getUint32(78 + 8 * i) : dane.length;
  const r0 = adres(0);
  const kompresja = v.getUint16(r0), rekordy = v.getUint16(r0 + 8);
  if (v.getUint16(r0 + 12)) throw new Error('książka jest zabezpieczona (DRM)');
  if (kompresja === 17480) throw new Error('ten MOBI jest spakowany metodą HUFF/CDIC (pliki ze sklepu Kindle) - przerób go najpierw na EPUB, np. w Calibre');
  if (kompresja !== 1 && kompresja !== 2) throw new Error('nieznana kompresja pliku MOBI');
  const ksiazka = {tytul: '', autor: '', wydawca: '', rok: '', spis: [], css: new Map()};
  let kodowanie = 'windows-1252', flagi = 0;
  if (latin1(dane.subarray(r0 + 16, r0 + 20)) === 'MOBI') {
    const dl = v.getUint32(r0 + 20);
    if (v.getUint32(r0 + 28) === 65001) kodowanie = 'utf-8';
    if (dl >= 0xe4) flagi = v.getUint16(r0 + 0xf2);
    const dek = new TextDecoder(kodowanie), od = r0 + v.getUint32(r0 + 84);
    ksiazka.tytul = dek.decode(dane.subarray(od, od + v.getUint32(r0 + 88)));
    let p = r0 + 16 + dl;
    if ((v.getUint32(r0 + 128) & 0x40) && latin1(dane.subarray(p, p + 4)) === 'EXTH') {
      const autorzy = [];
      for (let i = 0, ile = v.getUint32(p + 8), q = p + 12; i < ile; i++) {
        const typ = v.getUint32(q), d = v.getUint32(q + 4), t = zwin(dek.decode(dane.subarray(q + 8, q + d)));
        if (typ === 100 && t) autorzy.push(imieNazwisko(t));
        else if (typ === 503 && t) ksiazka.tytul = t;
        else if (typ === 101) ksiazka.wydawca = t;
        else if (typ === 106) ksiazka.rok = (t.match(/\d{4}/) || [''])[0];
        q += d;
      }
      ksiazka.autor = autorzy.slice(0, 3).join(', ');
    }
  }

  let wyj = new Uint8Array(rekordy * 4096 + 65536), w = 0;
  for (let i = 1; i <= rekordy; i++) {
    const rek = dane.subarray(adres(i), adres(i + 1));
    let koniec = rek.length;
    // na końcu rekordu są dodatkowe dane (flagi w nagłówku), każda z długością zapisaną od tyłu
    for (let f = flagi >> 1; f; f >>= 1) {
      if (!(f & 1)) continue;
      let dl = 0, przes = 0, k = koniec;
      do { k--; dl |= (rek[k] & 0x7f) << przes; przes += 7; } while (!(rek[k] & 0x80) && przes < 28);
      koniec -= dl;
    }
    if (flagi & 1) koniec -= (rek[koniec - 1] & 3) + 1;  // bajty wielobajtowego znaku z następnego rekordu
    if (koniec <= 0) continue;
    if (wyj.length - w < koniec * 8 + 16) { const nowy = new Uint8Array(wyj.length * 2 + koniec * 8); nowy.set(wyj); wyj = nowy; }
    if (kompresja === 1) { wyj.set(rek.subarray(0, koniec), w); w += koniec; }
    else w = palmdoc(rek.subarray(0, koniec), wyj, w);
  }
  const html = wyj.subarray(0, w), s = latin1(html);

  const pozycje = [...new Set([...s.matchAll(/filepos\s*=\s*["']?0*(\d+)/gi)].map(m => +m[1]))]
                  .filter(p => p < html.length).sort((a, b) => a - b);
  const enc = new TextEncoder(), kawalki = [];
  let od = 0;
  for (const p of pozycje) {
    const lt = s.lastIndexOf('<', p), gt = s.lastIndexOf('>', p - 1);
    const q = Math.max(od, lt > gt ? lt : p);   // nie wstawiaj w środek znacznika
    kawalki.push(html.subarray(od, q), enc.encode('<a id="fp' + p + '"></a>'));
    od = q;
  }
  kawalki.push(html.subarray(od));
  const razem = new Uint8Array(kawalki.reduce((s, k) => s + k.length, 0));
  kawalki.reduce((p, k) => (razem.set(k, p), p + k.length), 0);
  const dok = new DOMParser().parseFromString(new TextDecoder(kodowanie).decode(razem), 'text/html');
  for (const a of dok.querySelectorAll('a[filepos]')) a.setAttribute('href', '#fp' + parseInt(a.getAttribute('filepos'), 10));

  // Spis treści: odnośniki od miejsca wskazanego w <guide> do najbliższego podziału strony,
  // a bez <guide> akapity, które są w całości odnośnikiem (nie numerkiem przypisu).
  const odnosnik = a => /^#fp\d+$/.test(a.getAttribute('href') || '');
  let linki = [];
  const ref = dok.querySelector('reference[type="toc" i][filepos]');
  const start = ref && dok.getElementById('fp' + parseInt(ref.getAttribute('filepos'), 10));
  if (start) {
    const tw = dok.createTreeWalker(dok.body, NodeFilter.SHOW_ELEMENT);
    tw.currentNode = start;
    for (let e; (e = tw.nextNode()); ) {
      if (e.localName === 'mbp:pagebreak' && linki.length) break;
      if (e.localName === 'a' && odnosnik(e)) linki.push(e);
    }
  }
  if (linki.length < 3) {
    linki = [...dok.querySelectorAll('a[href^="#fp"]')].filter(a => {
      const b = blokRodzic(a), t = zwin(a.textContent);
      return b && zwin(b.textContent) === t && !/^[\W\d_]*$/.test(t);
    });
  }
  ksiazka.spis = linki.map(a => ({klucz: a.getAttribute('href'), tytul: zwin(a.textContent), poziom: 1}));
  ksiazka.dokumenty = [{sciezka: '', dok, pomin: false}];
  ksiazka.wl = /wolne ?lektury|nowoczesna polska/i.test(ksiazka.wydawca);
  return ksiazka;
}

// ===== EPUB i MOBI: z HTML-a do bloków tekstu =====
const BLOKI = new Set(('p div h1 h2 h3 h4 h5 h6 li ul ol dl dt dd blockquote pre table thead tbody tfoot tr td th ' +
                       'caption section article aside header footer figure figcaption center body main nav hgroup address ' +
                       'details summary').split(' '));
const POMIN = new Set(('script style head title svg rt rp audio video object iframe noscript template button input ' +
                       'select textarea map').split(' '));
const blokRodzic = e => { for (e = e.parentNode; e && e.nodeType === 1; e = e.parentNode) if (BLOKI.has(nazwaTagu(e))) return e; return null; };
const SMIECI = /^(okładka|cover|strona tytułowa|karta tytułowa|title ?page|spis treści|table of contents|contents|spis|treść|prawa autorskie|copyright( notice| page)?|strona redakcyjna|karta redakcyjna|stopka redakcyjna|metryczka|reklama|indeks|index|strona przedtytułowa|o książce|colophon|kolofon)[\s.:]*$/i;
// dopiski Wolnych Lektur (zbiórka, licencja, strona tytułowa) - w MOBI nie mają klas, więc po treści
const SMIECI_WL_TEKST = /wolne ?lektur|wolnych lektur|wolnelektury\.pl|^ISBN|fundacj[aię] (nowoczesna polska|wolne lektury)|1% podatku|KRS|darowizn|^Plik wygenerowany|Licencji Wolnej Sztuki|domenie publicznej|^(Tekst opracowany na podstawie|Wydawca:|Publikacja zrealizowana|Opracowanie redakcyjne|Okładka na podstawie|E-book można pobrać|Wszystkie zasoby|Wszystkie materiały dodatkowe|Utwór opracowany|Ta lektura, podobnie|Książka, którą czytasz|Jeśli tak jak my|Przekaż|Wesprzyj)/i;
// stopka redakcyjna, prawa autorskie, reklamy wydawcy (strona z co najmniej dwoma takimi zwrotami wypada)
const STOPKA = /ISBN|©|copyright|all rights reserved|prawa zastrzeżone|tytuł (wydania )?oryginał|tytuł oryginalny|korekta:|redakcja:|redaktor[\p{L} ]{0,25}:|skład( i łamanie)?:|projekt okładki|zdjęcie na okładce|znakiem wodnym|wydanie (i|pierwsze)\b|printed in|thank you for buying|sign up for|newsletter|konwersja:|wersja elektroniczna|wydawnictwo .{0,40}(sp\. z o\.o\.|s\.a\.)|ul\. .{0,40}\d{2}-\d{3}/iu;
// liczą się różne zwroty, nie powtórzenia tego samego słowa
const ileStopki = t => new Set((t.match(new RegExp(STOPKA.source, 'giu')) || []).map(z => z.toLowerCase().slice(0, 6))).size;
const PRZYPISY = /^(przypisy|notes|footnotes|endnotes|objaśnienia)[\s.:]*$/i;
const ZNACZNIK_PRZYPISU = /^[[(]?(\d{1,4}|[*†‡]+)[\])]?\.?$/;

// Odnośniki do przypisów (numerki w tekście) i miejsca, gdzie są objaśnienia ("sciezka#id").
function znajdzPrzypisy(dokumenty) {
  const odnosniki = new Set(), cele = new Set(), wedlugSciezki = new Map(dokumenty.map(d => [d.sciezka, d.dok]));
  for (const {sciezka, dok} of dokumenty) {
    for (const a of dok.getElementsByTagName('a')) {
      const href = a.getAttribute('href');
      if (!href || /^[a-z][\w+.-]*:/i.test(href)) continue;
      const t = zwin(a.textContent), typ = atrybut(a, 'type') + ' ' + (a.getAttribute('role') || '');
      let przypis = /noteref/.test(typ);
      if (!przypis && ZNACZNIK_PRZYPISU.test(t)) {
        const b = blokRodzic(a);
        przypis = b && zwin(b.textContent).length > t.length + 15;
      }
      if (przypis) { odnosniki.add(a); cele.add(rozbijHref(sciezka, href).join('#')); }
    }
  }
  // objaśnienie ma odnośnik z powrotem do numerka - numerek w tekście nie jest objaśnieniem
  for (const k of [...cele]) {
    const i = k.indexOf('#'), dok = wedlugSciezki.get(k.slice(0, i)), id = k.slice(i + 1);
    const e = dok && id && (dok.getElementById(id) || dok.querySelector('[id="' + CSS.escape(id) + '"]'));
    if (!e) continue;
    const nast = e.nextElementSibling;
    const wNumerku = x => x && (odnosniki.has(x) || odnosniki.has(x.closest('a')) ||
                                (zwin(x.textContent).length <= 8 && [...x.getElementsByTagName('a')].some(a => odnosniki.has(a))));
    if (wNumerku(e) || (!zwin(e.textContent) && wNumerku(nast))) cele.delete(k);
  }
  return {odnosniki, cele};
}

function ukryty(e, css) {
  const s = e.getAttribute('style') || '';
  if (/display\s*:\s*none|visibility\s*:\s*hidden/i.test(s) || MALUTKI.test(s) || e.hasAttribute('hidden')) return true;
  return klasy(e).some(k => (css.get(k) || {}).ukryty);
}
const cechaKlasy = (e, css, c) => klasy(e).some(k => (css.get(k) || {})[c]);
function wysrodkowany(e, css) {
  for (let i = 0; e && e.nodeType === 1 && i < 4 && nazwaTagu(e) !== 'body'; e = e.parentNode, i++) {
    const s = e.getAttribute('style') || '';
    if (/text-align\s*:\s*(left|right|justify)/i.test(s)) return false;
    if (nazwaTagu(e) === 'center' || /^center$/i.test(e.getAttribute('align') || '') ||
        /text-align\s*:\s*center/i.test(s) || cechaKlasy(e, css, 'srodek')) return true;
  }
  return false;
}
const grubyEl = (e, css) => /^(b|strong)$/.test(nazwaTagu(e)) || /font-weight\s*:\s*(bold|[6-9]00)/i.test(e.getAttribute('style') || '') || cechaKlasy(e, css, 'gruby');
const duzyEl = (e, css) => nazwaTagu(e) === 'big' || /^(\+[1-4]|[4-7])$/.test(e.getAttribute('size') || '') ||
                           /font-size\s*:\s*(x*-?large|(1\.[2-9]|[2-9])\d*\s*r?em)/i.test(e.getAttribute('style') || '') || cechaKlasy(e, css, 'duzy');

// Przechodzi przez HTML i zwraca bloki:
//  {rodzaj: 'n', poziom, linie}  nagłówek (h1-h6 albo klasa "title")
//  {rodzaj: 'p', tekst, styl}    akapit (styl = krótki i pogrubiony/większy, może być tytułem)
//  {rodzaj: 'w', linie, grupa}   wersy wiersza (grupa = zwrotka)
//  {rodzaj: 's', linie, styl}    tekst wyśrodkowany
//  {rodzaj: 'l', tekst}          akapit z samego odnośnika (np. linia spisu treści)
//  {rodzaj: 'hr'}                przerwa między scenami
//  {rodzaj: 'spis', tytul, poziom}  tu zaczyna się pozycja spisu treści
function zbierzBloki(ks, opcje) {
  const {odnosniki, cele} = znajdzPrzypisy(ks.dokumenty);
  // Pozycje spisu typu "Okładka", "Karta redakcyjna", "Spis treści" (i "Przypisy", gdy bez przypisów)
  // nie są rozdziałami: tekst od nich do następnej pozycji spisu (najdalej do końca strony) wypada.
  const kotwice = new Map(), dlugosc = new Map(ks.dokumenty.map(d => [d.sciezka, zwin(d.dok.documentElement.textContent).length]));
  for (const w of ks.spis) {
    w.tytul = zwin(znakiCzytnika(w.tytul));
    const przedrostek = zwin(znakiCzytnika(ks.tytul)) + ', ';
    if (ks.tytul && w.tytul.toLowerCase().startsWith(przedrostek.toLowerCase()) && w.tytul.length > przedrostek.length) w.tytul = w.tytul.slice(przedrostek.length);
    if (!w.tytul || /^(początek utworu|początek|start|tekst|text|begin)$/i.test(w.tytul)) continue;   // nic nie znaczy
    w.smieci = SMIECI.test(w.tytul) || (ks.wl && SMIECI_WL_TEKST.test(w.tytul)) || (!opcje.przypisy && PRZYPISY.test(w.tytul) && 'przypisy');
    const [sciezka, kotwica] = [w.klucz.slice(0, w.klucz.indexOf('#')), w.klucz.slice(w.klucz.indexOf('#') + 1)];
    if (w.smieci && dlugosc.has(sciezka) && (!kotwica || dlugosc.get(sciezka) < 3000))
      for (const d of ks.dokumenty) if (d.sciezka === sciezka) d.pomin = true;
    if (!kotwice.has(w.klucz)) kotwice.set(w.klucz, w);
  }
  const css = ks.css, bloki = [];
  const SMIECI_WL = /^(fundraising|title-page|info|minor-info|footer)$/;

  for (const d of ks.dokumenty) {
    if (d.pomin) continue;
    const body = d.dok.body || d.dok.getElementsByTagName('body')[0] || d.dok.documentElement;
    let czekajace = [];   // pozycje spisu treści czekające na pierwszy blok z tekstem
    const naPoczatku = kotwice.get(d.sciezka + '#');
    if (naPoczatku) czekajace.push(naPoczatku);
    let bufor = '', znaki = 0, grubych = 0, duzych = 0, wLinkach = 0;
    let gruby = 0, duzy = 0, link = 0, plasko = 0, przypisBloku = false, nastepnyPrzypis = false, wSmieciach = false, ostatniWSmieciach = [], prefiks = '';

    // <br> zapisujemy jako BR; zwykłe znaki nowej linii w HTML to tylko odstępy (poza <pre>)
    const BR = '\ue000';
    let wPre = 0;
    const dodaj = t => {
      bufor += wPre ? t.replace(/\n/g, BR) : t;
      const n = t.replace(/\s/g, '').length;
      znaki += n; grubych += gruby > 0 ? n : 0; duzych += duzy > 0 ? n : 0; wLinkach += link > 0 ? n : 0;
    };

    const domknij = wl => {
      const surowy = bufor, zn = znaki, gr = grubych, du = duzych, li = wLinkach, przypis = przypisBloku;
      bufor = ''; znaki = grubych = duzych = wLinkach = 0; przypisBloku = false;
      const pre = !!(wl.closest && wl.closest('pre'));
      let linie = surowy.split(BR).map(l => pre ? znakiCzytnika(l).replace(/\s+$/, '') : zwin(znakiCzytnika(l)));
      while (linie.length && !linie[0].trim()) linie.shift();
      while (linie.length && !linie[linie.length - 1].trim()) linie.pop();
      if (!linie.length) return;
      if (prefiks) { linie[0] = prefiks + linie[0]; prefiks = ''; }   // numer z <li> przed pierwszym blokiem w środku
      if (przypis || nastepnyPrzypis) { nastepnyPrzypis = false; return; }
      for (const w of czekajace) {
        wSmieciach = w.smieci;
        if (!w.smieci) bloki.push({rodzaj: 'spis', ...w});
      }
      czekajace = [];
      if (ks.wl && SMIECI_WL_TEKST.test(linie.join(' '))) return;
      if (linie.length === 1 && /^(?=.*\d)(?=.*[a-z])[a-z\d]{20,}$/i.test(linie[0])) return;   // identyfikator znaku wodnego

      const tekst = linie.filter(Boolean).join(' ');
      const tag = nazwaTagu(wl), rodzic = wl.parentNode && wl.parentNode.nodeType === 1 ? wl.parentNode : null;
      let h = null;
      for (let e = wl; e && e.nodeType === 1 && nazwaTagu(e) !== 'body'; e = e.parentNode) if (/^h[1-6]$/.test(nazwaTagu(e))) { h = e; break; }
      const klasyW = [...klasy(wl), ...(rodzic ? klasy(rodzic) : [])];
      const klasaTytulu = klasyW.some(k => /title|tytul|heading|naglowek/i.test(k));
      const styl = (gr / zn > 0.8 || du / zn > 0.8 || grubyEl(wl, css) || duzyEl(wl, css)) &&
                   tekst.length < 100 && !/[.,;:]$/.test(tekst);
      // obszar do pominięcia (np. od "Spis treści") kończy się na pierwszym prawdziwym nagłówku
      if (wSmieciach === true && (h || klasaTytulu) && li / zn < 0.5 && !SMIECI.test(tekst)) wSmieciach = false;
      const start = bloki.length;

      if ((h || klasaTytulu) && tekst.length <= 200) {
        const poziom = h ? +nazwaTagu(h)[1] : klasyW.some(k => /sub-?title|podtytul/i.test(k)) ? 3 : 2;
        bloki.push({rodzaj: 'n', poziom, linie: linie.filter(Boolean)});
      } else if (pre) bloki.push({rodzaj: 'w', linie, grupa: wl});
      else if (li / zn > 0.9) bloki.push({rodzaj: 'l', tekst});
      else if (klasyW.some(k => /verse|wers|poem|poezj|stanza|strof|^line$|linia/i.test(k)) ||
               (linie.length >= 2 && linie.every(l => l.length < 90) && tekst.length / linie.length < 55)) {
        // wersy: każdy w osobnym <div class="verse"> (zwrotka = rodzic) albo rozdzielone <br> (zwrotka = akapit)
        bloki.push({rodzaj: 'w', linie, grupa: linie.length === 1 && rodzic ? rodzic : wl});
      } else if (wysrodkowany(wl, css) && tekst.length < 300) bloki.push({rodzaj: 's', linie: linie.filter(Boolean), styl});
      else {
        const odstep = /^[1-9]/.test(wl.getAttribute('height') || '') || /margin-top\s*:\s*[1-9.]/.test(wl.getAttribute('style') || '');
        for (const l of linie) if (l) bloki.push({rodzaj: 'p', tekst: l, styl: styl && linie.length === 1, odstep});
      }
      // W obszarze do pominięcia (strona redakcyjna, spis) są same krótkie linie. Długi akapit
      // to już treść: obszar się kończy, a tytuł tuż przed nim (np. "Wstęp") wraca.
      if (wSmieciach) {
        const nowe = bloki.splice(start);
        if (tekst.length >= 300 && li / zn < 0.5 && wSmieciach !== 'przypisy') {   // objaśnienia bywają długie
          wSmieciach = false;
          const t = ostatniWSmieciach.filter(b => b.styl || b.rodzaj === 'n');
          bloki.push(...t, ...nowe);
        } else ostatniWSmieciach = nowe;
      }
    };

    const wezel = (n, wl) => {
      if (n.nodeType === 3) { dodaj(n.data); return; }
      if (n.nodeType !== 1) return;
      const tag = nazwaTagu(n);
      if (POMIN.has(tag) || ukryty(n, css)) return;
      if (ks.wl && klasy(n).some(k => SMIECI_WL.test(k))) return;
      const typ = atrybut(n, 'type') + ' ' + (n.getAttribute('role') || '');
      const id = n.getAttribute('id') || (tag === 'a' && n.getAttribute('name'));
      if (id) {
        const k = d.sciezka + '#' + id, w = kotwice.get(k);
        if (w && !czekajace.includes(w)) czekajace.push(w);
        if (!opcje.przypisy && cele.has(k)) {
          if (BLOKI.has(tag) && tag !== 'body') return;          // cały blok z objaśnieniem
          if (zwin(n.textContent)) przypisBloku = true; else nastepnyPrzypis = true;
        }
      }
      if (!opcje.przypisy && tag !== 'a' && (/(^|\s)(footnotes?|endnotes?|rearnotes?|doc-(foot|end)notes?)(\s|$)/.test(typ) ||
          /^(footnotes|przypisy)$/i.test(n.getAttribute('id') || ''))) return;
      if (odnosniki.has(n)) {
        // numerek na początku objaśnienia (odnośnik z powrotem do tekstu) bez nawiasów: "12. ..."
        const nr = zwin(n.textContent).replace(/^[[(]|[\])]$/g, '');
        if (opcje.przypisy) dodaj(bufor.trim() ? '[' + nr + ']' : nr);
        return;
      }
      if (tag === 'br') { bufor += plasko ? ' ' : BR; return; }
      if (tag === 'img' || tag === 'image') return;
      if (tag === 'math') { dodaj(' [wzór] '); return; }
      if (tag === 'sup' && /^\s*[\d+−-]+\s*$/.test(n.textContent) && ![...n.getElementsByTagName('a')].some(a => odnosniki.has(a))) {
        dodaj('^' + n.textContent.trim());
        return;
      }
      if (tag === 'mbp:pagebreak' || tag === 'hr') {
        if (!plasko) { domknij(wl); if (tag === 'hr') bloki.push({rodzaj: 'hr'}); else wSmieciach = false; }
        return;
      }
      if (plasko && BLOKI.has(tag)) {   // w komórce tabeli bloki są zwykłym tekstem
        dodaj(' ');
        for (const c of n.childNodes) wezel(c, wl);
        dodaj(' ');
        return;
      }
      if (tag === 'table') {
        const wiersze = [...n.querySelectorAll('tr')].filter(r => r.closest('table') === n);
        // tabela układu (jedna kolumna) to zwykłe bloki; prawdziwa tabela: wiersz = akapit "a · b · c"
        if (wiersze.every(r => [...r.children].filter(c => /^t[dh]$/.test(nazwaTagu(c))).length <= 1)) {
          domknij(wl);
          for (const c of n.childNodes) wezel(c, n);
          domknij(n);
          return;
        }
        domknij(wl);
        const komorki = wiersze.map(r => [...r.children].filter(c => /^t[dh]$/.test(nazwaTagu(c))).map(c => {
          plasko++;
          for (const x of c.childNodes) wezel(x, r);
          plasko--;
          const t = zwin(znakiCzytnika(bufor));
          bufor = ''; znaki = grubych = duzych = wLinkach = 0;
          return {t, cs: parseInt(c.getAttribute('colspan'), 10) || 1, rs: parseInt(c.getAttribute('rowspan'), 10) || 1, th: nazwaTagu(c) === 'th'};
        }));
        const wynik = tabelaNaBloki(komorki);
        if (wynik.length && !wSmieciach) {
          for (const w of czekajace) if (!w.smieci) bloki.push({rodzaj: 'spis', ...w});
          czekajace = [];
          bloki.push(...wynik);
        }
        return;
      }
      if (BLOKI.has(tag)) {
        domknij(wl);
        if (tag === 'li') {
          const lista = n.parentNode;
          if (lista && nazwaTagu(lista) === 'ol') {
            const nr = [...lista.children].filter(c => nazwaTagu(c) === 'li').indexOf(n) + (parseInt(lista.getAttribute('start'), 10) || 1);
            prefiks = nr + '. ';
          } else prefiks = '- ';
        }
        wPre += tag === 'pre';
        for (const c of n.childNodes) wezel(c, n);
        wPre -= tag === 'pre';
        domknij(n);
        return;
      }
      // element w linii: liczymy, ile tekstu jest pogrubione, większe albo w odnośniku
      const g = grubyEl(n, css), du = duzyEl(n, css);
      const li = tag === 'a' && !!n.getAttribute('href') && !/^[a-z][\w+.-]*:/i.test(n.getAttribute('href'));
      gruby += g; duzy += du; link += li;
      for (const c of n.childNodes) wezel(c, wl);
      gruby -= g; duzy -= du; link -= li;
    };

    wezel(body, body);
    domknij(body);
    // rozdział bez tekstu (np. sam obrazek) zostaje jako tytuł; na początku książki to okładka
    if (bloki.length) for (const w of czekajace) if (!w.smieci) bloki.push({rodzaj: 'spis', ...w});
  }
  return bloki;
}

// Tabela -> akapity "etykieta - kolumna: wartość; kolumna: wartość" (jak _tabela_na_akapity
// w przygotuj_ksiazke.py). Nazwy kolumn z nagłówka (także wielopiętrowego, colspan/rowspan).
// Wiersz z jedną komórką to śródtytuł; tabela bez nagłówka: komórki rozdzielone " · ".
function tabelaNaBloki(wiersze) {
  wiersze = wiersze.filter(w => w.some(k => k.t));
  const g = [];
  wiersze.forEach((w, r) => {
    g[r] = g[r] || [];
    let c = 0;
    for (const k of w) {
      while (g[r][c]) c++;
      for (let i = 0; i < k.rs && r + i < wiersze.length; i++)
        for (let j = 0; j < k.cs; j++) (g[r + i] = g[r + i] || [])[c + j] = k;
      c += k.cs;
    }
  });
  if (!g.length) return [];
  const szer = Math.max(...g.map(w => w.length)), pusta = {t: ''};
  for (const w of g) for (let i = 0; i < szer; i++) w[i] = w[i] || pusta;
  const pierwsza = r => (r.find(k => k.t) || pusta).t;
  const jedna = r => new Set(r.filter(k => k.t)).size <= 1;
  if (szer === 1) return g.map(r => ({rodzaj: 'p', tekst: pierwsza(r)}));
  const wynik = [];
  let r0 = 0;
  while (r0 < g.length && jedna(g[r0])) wynik.push({rodzaj: 'pt', tekst: pierwsza(g[r0++])});   // tytuł nad tabelą
  const liczby = r => r.some(k => /\d/.test(k.t));
  let h = 0;
  while (r0 + h < g.length - 1 && h < 3 && g[r0 + h].every(k => !k.t || k.th)) h++;
  if (!h && r0 + 1 < g.length && !liczby(g[r0]) && g.slice(r0 + 1).some(liczby)) h = 1;
  const kolumny = [];
  for (let k = 0; k < szer; k++) kolumny.push([...new Set(g.slice(r0, r0 + h).map(r => r[k].t).filter(Boolean))].join(' '));
  for (const r of g.slice(r0 + h)) {
    if (jedna(r)) { wynik.push({rodzaj: 'pt', tekst: pierwsza(r)}); continue; }
    const etykieta = [r[0].t], pary = [];
    for (let k = 1; k < szer; k++) {
      if (!r[k].t || r[k] === r[k - 1]) continue;   // puste albo scalone z poprzednią
      if (kolumny[k]) pary.push(kolumny[k] + ': ' + r[k].t); else etykieta.push(r[k].t);
    }
    const e = etykieta.filter(Boolean);
    wynik.push({rodzaj: 'p', tekst: pary.length ? (e.length ? e.join(', ') + ' - ' : '') + pary.join('; ') : e.join(' · ')});
  }
  return wynik;
}

// ===== bloki -> linie pliku czytnika =====
function ulozLinie(bloki, ks) {
  // na początku książki: powtórzony tytuł, autor, tłumacz (jest już na stronie tytułowej)
  const proste = t => (t || '').toLowerCase().replace(/[^\p{L}\d]+/gu, '');
  const znane = new Set([proste(ks.tytul), proste(ks.autor)].filter(Boolean));
  for (let i = 0; i < bloki.length; i++) {
    const b = bloki[i], t = b.tekst || (b.linie || []).join(' ') || b.tytul || '';
    if (b.rodzaj === 'w' || (b.rodzaj === 'p' && t.length >= 80)) break;
    if (b.rodzaj === 'spis' && !znane.has(proste(t))) break;
    // także kawałki, np. imię i nazwisko autora w osobnych liniach strony tytułowej
    const p = proste(t), q = proste(t.replace(/^(tłum|przeł|przekład)\S*\s*/i, ''));
    if (znane.has(p) || (b.rodzaj !== 'spis' && (znane.has(q) || (p.length >= 3 && [...znane].some(z => z.includes(p)))))) bloki.splice(i--, 1);
  }

  // przed pierwszym rozdziałem: akapity ze stopki redakcyjnej (w MOBI cała książka to jeden dokument)
  const pierwszy = bloki.findIndex(b => b.rodzaj === 'spis' || (b.rodzaj === 'n' && !SMIECI.test(b.linie.join(' '))));
  // Gdy jest ich kilka, wypada wszystko od pierwszego do ostatniego i krótkie linie tuż za nim (adres, telefon).
  if (pierwszy > 0) {
    const tekstBloku = b => b.tekst || (b.linie || []).join(' ');
    const krotki = b => tekstBloku(b).length < 300;   // długie akapity to już treść (np. wstęp)
    const trafienia = bloki.slice(0, pierwszy).map((b, i) => krotki(b) && STOPKA.test(tekstBloku(b)) ? i : -1).filter(i => i >= 0);
    let od = trafienia[0], do_ = trafienia[trafienia.length - 1] + 1;
    if (trafienia.length >= 2) while (do_ < pierwszy && tekstBloku(bloki[do_]).length < 120) do_++;
    else do_ = od + 1;
    if (trafienia.length) bloki.splice(od, do_ - od, ...bloki.slice(od, do_).filter(b => !krotki(b)));
  }

  // ciąg co najmniej 4 krótkich akapitów to wersy (np. wiersz w MOBI, gdzie każdy wers to <p>);
  // w prozie czytnik i tak rysuje linie bez znacznika jak akapity
  for (let i = 0; i < bloki.length; ) {
    const krotki = b => b && b.rodzaj === 'p' && !b.styl && b.tekst.length < 70;
    if (!krotki(bloki[i])) { i++; continue; }
    let j = i;
    while (krotki(bloki[j])) j++;
    if (j - i >= 4) {
      let grupa = {};
      for (let k = i; k < j; k++) {
        if (bloki[k].odstep && k > i) grupa = {};
        bloki[k] = {rodzaj: 'w', linie: [bloki[k].tekst], grupa};
      }
    }
    i = j;
  }

  // spis treści w tekście (co najmniej 3 linie z samych odnośników) wypada
  for (let i = 0; i < bloki.length; i++) {
    if (bloki[i].rodzaj !== 'l') continue;
    let j = i, linkow = 0, inne = 0;
    while (j < bloki.length) {
      const b = bloki[j];
      if (b.rodzaj === 'l') { linkow++; inne = 0; }
      else if (b.rodzaj === 'spis') {}
      else if (inne < 2 && ['n', 's', 'p'].includes(b.rodzaj) && (b.tekst || b.linie.join(' ')).length < 80) inne++;
      else break;
      j++;
    }
    j -= inne;
    if (linkow >= 3) {
      const przed = bloki[i - 1];
      const od = przed && przed.rodzaj !== 'spis' && SMIECI.test(przed.tekst || (przed.linie || []).join(' ')) ? i - 1 : i;
      const spis = bloki.slice(od, j).filter(b => b.rodzaj === 'spis');
      bloki.splice(od, j - od, ...spis);
      i = od + spis.length - 1;
    } else bloki[i] = {rodzaj: 'p', tekst: bloki[i].tekst};
  }

  // Rozdziały: ze spisu treści książki, a gdy go nie ma (albo ma mniej niż 3 pozycje),
  // z nagłówków: najwyższy poziom, który występuje co najmniej 2 razy, i wyższe.
  const maSpis = bloki.filter(b => b.rodzaj === 'spis').length >= 3;
  const ileH = [0, 0, 0, 0, 0, 0, 0];
  for (const b of bloki) if (b.rodzaj === 'n') ileH[b.poziom]++;
  const poziomRozdzialu = ileH.findIndex((n, i) => i && n >= 2) > 0 ? ileH.findIndex((n, i) => i && n >= 2) : ileH.findIndex((n, i) => i && n) ;
  const bezNaglowkow = poziomRozdzialu < 1;

  const wynik = [];
  let czekajace = [], poNaglowku = false, ostPoziom = 9, grupa = null, podTytulem = false;
  const rozdzial = t => { wynik.push('\x01' + t, ''); poNaglowku = true; podTytulem = true; };
  const podtytul = t => { wynik.push('\x02' + t, ''); poNaglowku = true; };
  for (const b of bloki) {
    if (b.rodzaj === 'spis') { if (maSpis) czekajace.push(b); continue; }
    if (b.rodzaj !== 'w' && grupa) { wynik.push(''); grupa = null; }
    const linie = b.linie || [b.tekst];
    if (czekajace.length) {
      const ost = czekajace.pop();
      for (const c of czekajace) if (c.tytul !== ost.tytul) rozdzial(c.tytul);
      czekajace = [];
      // tytuł rozdziału z nagłówka w tekście (pełniejszy niż w spisie), chyba że to sam numer
      if ((b.rodzaj === 'n' || b.styl) && linie.join(' ').length < 150) {
        const t = linie[0].length <= 6 && ost.tytul.includes(linie[0]) ? ost.tytul : linie[0];
        if (ost.poziom >= 3) podtytul(t); else rozdzial(t);
        linie.slice(1).forEach(podtytul);
        ostPoziom = b.poziom || 9;
        continue;
      }
      if (ost.poziom >= 3) podtytul(ost.tytul); else rozdzial(ost.tytul);
    }
    switch (b.rodzaj) {
      case 'n': {
        // bez spisu: nagłówek rozdziału (albo wyższy, np. część) od nowej strony; nagłówek tego samego
        // poziomu tuż pod innym to podtytuł; niższe poziomy to śródtytuły
        const nowy = !maSpis && b.poziom <= poziomRozdzialu && (!poNaglowku || b.poziom > ostPoziom);
        if (nowy) rozdzial(linie[0]); else podtytul(linie[0]);
        linie.slice(1).forEach(podtytul);
        ostPoziom = b.poziom;
        break;
      }
      case 'p':
        podTytulem = false;
        if (b.styl && bezNaglowkow && !maSpis) { if (poNaglowku) podtytul(b.tekst); else rozdzial(b.tekst); ostPoziom = 1; }
        else if (b.styl) podtytul(b.tekst);
        else { wynik.push('\x06' + b.tekst); poNaglowku = false; }
        break;
      case 's':
        if (b.styl && bezNaglowkow && !maSpis && !poNaglowku && linie.length === 1) { rozdzial(linie[0]); ostPoziom = 1; break; }
        // podtytuł rozdziału: tylko jedna linia tuż pod tytułem (kolejne, np. dedykacja, zostają wyśrodkowane)
        if (podTytulem && linie.length === 1 && linie[0].length < 100) { podtytul(linie[0]); podTytulem = false; break; }
        podTytulem = false;
        wynik.push('', ...linie.map(l => '\x05' + l), '');
        poNaglowku = false;
        break;
      case 'w':
        if (grupa && b.grupa !== grupa) wynik.push('');   // nowa zwrotka
        wynik.push(...b.linie);
        grupa = b.grupa;
        poNaglowku = false;
        break;
      case 'hr':
        wynik.push('', '\x05* * *', '');
        break;
      case 'pt':
        podtytul(b.tekst);
        break;
    }
  }

  // puste rozdziały (np. "Spis treści" bez treści) wypadają; ten sam tytuł dwa razy pod rząd - raz
  let linie = bezPustych(wynik);
  const tresc = i => { for (let j = i + 1; j < linie.length; j++) if (linie[j] && linie[j][0] !== '\x02') return linie[j]; return null; };
  linie = linie.filter((l, i) => {
    if (l[0] !== '\x01') return true;
    const nast = tresc(i);
    if (nast === null) return false;
    if (nast[0] === '\x01' && (SMIECI.test(l.slice(1)) || nast === l || proste(l.slice(1)) === proste(ks.tytul))) return false;
    return true;
  });
  return bezPustych(linie);
}

function odmiana(n, jeden, kilka, wiele) {
  const r = n % 100, j = n % 10;
  return n + ' ' + (n === 1 ? jeden : j >= 2 && j <= 4 && (r < 12 || r > 14) ? kilka : wiele);
}

// EPUB/MOBI -> {tytul, autor, strona, tekst}
function ulozKsiazke(ks, opcje) {
  const tekst = ulozLinie(zbierzBloki(ks, opcje), ks);
  if (!tekst.some(l => l.trim())) throw new Error('nie znalazłem w książce tekstu (może to same obrazki?)');
  const tytul = zwin(znakiCzytnika(ks.tytul)), autor = zwin(znakiCzytnika(ks.autor));
  // tekst przed pierwszym rozdziałem (dedykacja, motto) nie może wejść na stronę tytułową;
  // nową stronę zaczyna tylko rozdział, więc dostaje rozdział z tytułem książki
  if (tekst[0] && tekst[0][0] !== '\x01') tekst.unshift('\x01' + (tytul || 'Początek'), '');
  const stopka = zwin(znakiCzytnika([ks.wydawca, ks.rok].filter(Boolean).join(', ')));
  return {tytul, autor, strona: strona(autor, tytul, [], stopka), tekst: [...tekst, '', 'KONIEC']};
}

// plik (File) -> {nazwa, tytul, autor, strona, tekst}
async function przygotujPlik(plik, opcje) {
  const dane = new Uint8Array(await plik.arrayBuffer());
  const nazwa = plik.name.replace(/\.[^.]+$/, '');
  const czysta = nazwa.replace(/\s*\((z-library|1lib|z-lib)[^)]*\)/gi, '').replace(/\s*\([^)]*\)\s*$/, '');
  let ks;
  if (dane[0] === 0x50 && dane[1] === 0x4b && dane[2] === 3) ks = ulozKsiazke(await czytajEpub(dane), opcje);
  else if (dane.length > 78 && /^(BOOKMOBI|TEXtREAd)$/.test(latin1(dane.subarray(60, 68)))) ks = ulozKsiazke(czytajMobi(dane), opcje);
  else if (latin1(dane.subarray(0, 5)) === '%PDF-') throw new Error('PDF nie jest obsługiwany - poszukaj EPUB albo TXT');
  else if (/\.(epub|mobi|azw3?|prc)$/i.test(plik.name)) throw new Error('plik jest uszkodzony albo to nie jest EPUB/MOBI');
  else return {...przygotuj(new TextDecoder().decode(dane), plik.name), nazwa: slug(nazwa)};
  ks.tytul = ks.tytul || czysta;
  if (ks.strona.length) ks.strona[3] = '\x04' + ks.tytul;
  return {...ks, nazwa: slug(ks.tytul)};
}

const zlozPlik = (tytul, autor, linie) =>
  '#CZYTNIK|' + zwin(tytul).replace(/\|/g, '/') + '|' + zwin(autor).replace(/\|/g, '/') + '\n' + linie.join('\n') + '\n';
const bajty = t => new TextEncoder().encode(t).length;

// Książka większa niż 'limit' bajtów dzieli się na części, najchętniej między rozdziałami.
// Zwraca [{nazwa, tytul, tresc}].
function podziel(ks, limit) {
  const caly = zlozPlik(ks.tytul, ks.autor, [...ks.strona, ...ks.tekst]);
  const t = ks.tekst, zapas = bajty(ks.strona.join('\n') + ks.tytul + ks.autor) + 400, max = limit - zapas;
  if (bajty(caly) <= limit || max < 30000) return [{nazwa: ks.nazwa, tytul: ks.tytul, tresc: caly}];
  const suma = [0];
  for (const l of t) suma.push(suma[suma.length - 1] + bajty(l) + 1);
  const razem = suma[t.length];
  const rozdzialy = t.map((l, i) => l[0] === '\x01' ? i : -1).filter(i => i > 0);
  let n = Math.ceil(razem / max), ciecia;
  for (; ; n++) {
    ciecia = [0];
    for (let k = 1; k < n; k++) {
      const od = ciecia[k - 1], cel = razem * k / n, granica = suma[od] + max;
      let tu = -1;
      for (const i of rozdzialy) if (i > od && suma[i] <= granica && (tu < 0 || Math.abs(suma[i] - cel) < Math.abs(suma[tu] - cel))) tu = i;
      if (tu < 0 || Math.abs(suma[tu] - cel) > razem / n / 3) {
        // brak rozdziału w pobliżu: tniemy między akapitami (najlepiej na pustej linii w wierszu)
        const g = Math.min(cel, granica);
        tu = od + 1;
        while (tu + 1 < t.length && suma[tu + 1] <= g) tu++;
        for (let j = tu; j > tu - 30 && j > od + 1; j--) if (t[j - 1] === '' || t[j][0] === '\x06') { tu = j; break; }
      }
      ciecia.push(tu);
    }
    if (razem - suma[ciecia[n - 1]] <= max) break;
  }
  ciecia.push(t.length);
  const czesci = [], baza = ks.nazwa.slice(0, 21).replace(/_+$/, '');
  for (let k = 0; k < n; k++) {
    const kawalek = bezPustych(['', ...t.slice(ciecia[k], ciecia[k + 1])]);
    if (k > 0 && kawalek[0][0] !== '\x01') {
      let r = ciecia[k] - 1;
      while (r >= 0 && t[r][0] !== '\x01') r--;
      if (r >= 0) kawalek.unshift(t[r] + ' (ciąg dalszy)', '');
    }
    if (k < n - 1) kawalek.push('', 'KONIEC CZĘŚCI ' + (k + 1) + ' - dalej: część ' + (k + 2));
    const s = [...ks.strona], j = s.findIndex(l => l[0] === '\x04');
    if (j >= 0) s.splice(j + 2, 0, '\x05Część ' + (k + 1) + ' z ' + n);
    const tytul = ks.tytul + ', cz. ' + (k + 1) + ' z ' + n;
    czesci.push({nazwa: baza + '_' + (k + 1), tytul, tresc: zlozPlik(tytul, ks.autor, [...s, ...kawalek])});
  }
  return czesci;
}

function wyslij(url, dane, pasek) {
  return new Promise((ok, zle) => {
    const x = new XMLHttpRequest();
    x.open('POST', url);
    if (pasek) {
      pasek.hidden = false;
      pasek.value = 0;
      x.upload.onprogress = e => { if (e.lengthComputable) pasek.value = e.loaded / e.total; };
    }
    x.onload = () => x.status === 200 ? ok(x.responseText) : zle(new Error(x.responseText || 'Błąd ' + x.status));
    x.onerror = () => zle(new Error('Brak połączenia z czytnikiem'));
    x.send(dane);
  });
}

async function wczytaj() {
  try {
    const d = await (await fetch('/lista')).json();
    const lista = $('lista');
    lista.innerHTML = '';
    if (!d.ksiazki.length) lista.textContent = 'Brak książek - dodaj pierwszą poniżej.';
    for (const k of d.ksiazki) {
      const w = document.createElement('div');
      w.className = 'k';
      const opis = document.createElement('div');
      const t = document.createElement('b');
      t.textContent = k.tytul;
      const s = document.createElement('small');
      s.textContent = (k.autor ? k.autor + ' · ' : '') + kb(k.rozmiar);
      opis.append(t, document.createElement('br'), s);
      const usun = document.createElement('button');
      usun.className = 'usun';
      usun.textContent = 'Usuń';
      // bez confirm() i alert() - w okienku "Zaloguj się do sieci" na telefonie nie działają
      // (confirm od razu zwraca false), więc pytamy drugim kliknięciem
      const blad = document.createElement('small');
      blad.style.color = '#b33';
      opis.append(blad);
      usun.onclick = async () => {
        if (!usun.dataset.pewne) {
          usun.dataset.pewne = '1';
          usun.textContent = 'Na pewno?';
          setTimeout(() => { delete usun.dataset.pewne; usun.textContent = 'Usuń'; }, 4000);
          return;
        }
        usun.disabled = true;
        try {
          await wyslij('/usun', new URLSearchParams({plik: k.plik}));
          wczytaj();
        } catch (e) {
          blad.textContent = ' ' + e.message;
          usun.disabled = false;
        }
      };
      w.append(opis, usun);
      lista.append(w);
    }
    $('miejsce').textContent = 'Zajęte ' + kb(d.zajete) + ' z ' + kb(d.razem) + ', wolne ' + kb(d.razem - d.zajete) +
                               '. Wersja programu: ' + d.wersja + '.';
    $('ssid').value = d.siec;
    $('siecInfo').textContent = d.wlasna
      ? 'Teraz czytnik ma własną sieć „Czytnik”. Wpisz swoją domową sieć, żeby następnym razem łączył się z nią.'
      : 'Czytnik łączy się z tą siecią. Jeśli się nie uda, zrobi własną sieć „Czytnik” (hasło czytaj123).';
  } catch (e) {
    $('lista').textContent = 'Nie mogę pobrać listy: ' + e.message;
  }
}

async function pamiec() {
  const d = await (await fetch('/lista')).json();
  return {wolne: d.razem - d.zajete, razem: d.razem};
}
// LittleFS potrzebuje trochę wolnego miejsca na swoje dane, a nowy plik zapisuje się obok starego
const miejsce = w => Math.floor(w * 0.95) - 16384;

// linia wyniku, z odnośnikiem do pobrania gotowego pliku
function pokaz(tekst, czesc) {
  const w = document.createElement('div');
  w.textContent = tekst;
  if (czesc) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([czesc.tresc], {type: 'text/plain'}));
    a.download = czesc.nazwa + '.txt';
    a.textContent = 'pobierz TXT';
    w.append(' · ', a);
  }
  $('stan').append(w);
}

$('wgraj').onclick = async () => {
  const pliki = [...$('pliki').files];
  if (!pliki.length) { $('stan').textContent = 'Najpierw wybierz plik.'; return; }
  $('wgraj').disabled = true;
  $('stan').textContent = '';
  for (const p of pliki) {
    try {
      $('teraz').textContent = 'Przerabiam: ' + p.name + '…';
      // nazwa TXT z pliku, a nie z tytułu - bajki z jednego zbioru mają ten sam tytuł
      const ks = await przygotujPlik(p, {przypisy: $('przypisy').checked});
      // Części tak duże, żeby pierwsza zmieściła się w wolnym miejscu, ale nie mniejsze niż 250 KB
      // (przy prawie pełnej pamięci byłoby ich za dużo) ani większe niż cała pamięć.
      const m = await pamiec();
      const czesci = podziel(ks, Math.min(Math.max(miejsce(m.wolne), 250000), miejsce(m.razem)));
      for (const c of czesci) {
        const rozmiar = bajty(c.tresc), rozdzialow = c.tresc.split('\n\x01').length - 1;
        const opis = c.tytul + ' (' + kb(rozmiar) + (rozdzialow ? ', ' + odmiana(rozdzialow, 'rozdział', 'rozdziały', 'rozdziałów') : '') + ')';
        const wolne = miejsce((await pamiec()).wolne);
        if (rozmiar > wolne) {
          pokaz('⚠ Nie zmieściło się: ' + opis + ' - brakuje ' + kb(rozmiar - Math.max(wolne, 0)) +
                '. Pobierz plik i wgraj go, gdy usuniesz inną książkę', c);
          continue;
        }
        $('teraz').textContent = 'Wgrywam: ' + c.tytul + '…';
        const dane = new FormData();
        dane.append('plik', new Blob([c.tresc], {type: 'text/plain'}), c.nazwa + '.txt');
        try {
          await wyslij('/wgraj', dane, $('postep'));
          pokaz('✓ ' + opis, c);
        } catch (e) {
          pokaz('✗ ' + opis + ': ' + e.message, c);
        }
      }
    } catch (e) {
      pokaz('✗ ' + p.name + ': ' + e.message);
    }
  }
  $('teraz').textContent = '';
  $('postep').hidden = true;
  $('wgraj').disabled = false;
  $('pliki').value = '';
  wczytaj();
};

$('siec').onsubmit = async e => {
  e.preventDefault();
  try { $('siecStan').textContent = await wyslij('/wifi', new URLSearchParams(new FormData(e.target))); }
  catch (er) { $('siecStan').textContent = er.message; }
};

$('aktualizuj').onclick = async () => {
  const p = $('bin').files[0];
  if (!p || !p.name.endsWith('.bin')) { $('stanBin').textContent = 'Wybierz plik .bin'; return; }
  if (p.name.includes('merged')) { $('stanBin').textContent = 'To plik „merged” - wybierz czytnik.ino.bin'; return; }
  $('aktualizuj').disabled = true;
  $('stanBin').textContent = 'Wgrywam program… nie wyłączaj czytnika.';
  const dane = new FormData();
  dane.append('bin', p, p.name);
  try {
    await wyslij('/aktualizuj', dane, $('postepBin'));
    $('stanBin').textContent = 'Gotowe! Czytnik się uruchamia ponownie (WiFi się wyłączy).';
  } catch (e) {
    $('stanBin').textContent = e.message;
    $('aktualizuj').disabled = false;
  }
};

wczytaj();
</script>
</body>
</html>
)rawliteral";
