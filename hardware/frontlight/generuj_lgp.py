"""Generuje wzor kropek plytki swiatlowodowej (front light) do zlecenia w grawerowni.

Wynik (w tym katalogu): lgp_A/B/C.dxf, .pdf, .svg oraz zalacznik_lgp.zip.

Geometria z hardware/case/czytnik_eink.scad:
  plytka 121 x 170 mm, diody wzdluz LEWEJ krawedzi 170 mm (widok od przodu),
  plytka dosunieta do prawej scianki, obszar aktywny matrycy 97,92 x 163,2 mm.
Grawer na stronie od matrycy, wiec rysunki sa w widoku OD STRONY GRAWEROWANEJ
(lustrzane wzgledem widoku od przodu: diody sa na rysunku po PRAWEJ).

Uruchom: python generuj_lgp.py
"""
import math
import random
import zipfile
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parent

# --- plytka i obszar aktywny (widok od przodu, mm, od lewego dolnego rogu plytki) ---
PW, PH = 121.0, 170.0
# z modelu: wnetrze x 2..126,68; plytka dosunieta w prawo (x 5,58..126,58), wysrodkowana w pionie (ih 170,8)
AA_X0 = 15.38 - 5.58          # 9,8 mm od krawedzi z diodami
AA_W = 97.92
AA_Y0 = 5.8 - (2.0 + 0.4)     # 3,4 mm
AA_H = 163.2
MARGIN = 1.5                  # kropki troche poza obszar aktywny (tolerancja ulozenia)

DOT_D = 0.25                  # nominalna srednica kropki w pliku
DOT_A = math.pi * DOT_D ** 2 / 4

# warianty: pokrycie powierzchni kropkami przy diodach -> na drugim koncu
VARIANTS = {
    "A": (0.008, 0.040),   # rzadki
    "B": (0.015, 0.075),   # sredni
    "C": (0.025, 0.130),   # gesty
}


def coverage(u, fmin, fmax):
    """u = 0 przy diodach, 1 na przeciwnym koncu; im dalej, tym gesciej (mniej swiatla zostaje w plytce)."""
    return fmin + (fmax - fmin) * u ** 1.6


def dots_front_view(fmin, fmax, seed):
    rnd = random.Random(seed)
    x0, x1 = AA_X0 - MARGIN, AA_X0 + AA_W + MARGIN
    y0, y1 = AA_Y0 - MARGIN, AA_Y0 + AA_H + MARGIN
    dots = []
    x, col = x0, 0
    while x <= x1:
        u = (x - x0) / (x1 - x0)
        s = math.sqrt(DOT_A / coverage(u, fmin, fmax))      # lokalny rozstaw
        y = y0 + (s / 2 if col % 2 else 0) + rnd.uniform(0, 0.2 * s)
        while y <= y1:
            jx = rnd.uniform(-0.12, 0.12) * s                # lekki rozrzut przeciw mory z pikselami
            jy = rnd.uniform(-0.12, 0.12) * s
            px, py = min(max(x + jx, x0), x1), min(max(y + jy, y0), y1)
            dots.append((px, py))
            y += s
        x += s * math.sqrt(3) / 2                           # siatka heksagonalna
        col += 1
    return dots


def marker(name):
    """Znacznik wariantu: 1/2/3 kropki 1 mm w rogu daleko od diod, pod ramka obudowy."""
    n = "ABC".index(name) + 1
    return [(PW - 4.0, PH - 4.0 - 2.5 * i) for i in range(n)]


def mirror(pts):
    return [(PW - x, y) for x, y in pts]


# ---------------------------------------------------------------- DXF (R12, mm)
def write_dxf(path, dots, marks):
    L = []
    a = L.append
    a("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n0\nENDSEC\n")
    a("0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n2\n")
    a("0\nLAYER\n2\nCIECIE\n70\n0\n62\n1\n6\nCONTINUOUS\n")
    a("0\nLAYER\n2\nGRAWER\n70\n0\n62\n5\n6\nCONTINUOUS\n")
    a("0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n")
    corners = [(0, 0), (PW, 0), (PW, PH), (0, PH)]
    for i in range(4):
        (xa, ya), (xb, yb) = corners[i], corners[(i + 1) % 4]
        a(f"0\nLINE\n8\nCIECIE\n62\n1\n10\n{xa:.3f}\n20\n{ya:.3f}\n30\n0\n11\n{xb:.3f}\n21\n{yb:.3f}\n31\n0\n")
    for x, y in dots:
        a(f"0\nCIRCLE\n8\nGRAWER\n62\n5\n10\n{x:.3f}\n20\n{y:.3f}\n30\n0\n40\n{DOT_D / 2:.3f}\n")
    for x, y in marks:
        a(f"0\nCIRCLE\n8\nGRAWER\n62\n5\n10\n{x:.3f}\n20\n{y:.3f}\n30\n0\n40\n0.500\n")
    a("0\nENDSEC\n0\nEOF\n")
    path.write_text("".join(L), encoding="ascii", newline="\r\n")


# ---------------------------------------------------------------- SVG (mm)
def write_svg(path, dots, marks):
    r = DOT_D / 2
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">',
           f'<rect x="0" y="0" width="{PW}" height="{PH}" fill="none" stroke="#ff0000" stroke-width="0.05"/>',
           '<g fill="#000000">']
    out += [f'<circle cx="{x:.3f}" cy="{PH - y:.3f}" r="{r}"/>' for x, y in dots]
    out += [f'<circle cx="{x:.3f}" cy="{PH - y:.3f}" r="0.5"/>' for x, y in marks]
    out.append("</g></svg>")
    path.write_text("\n".join(out), encoding="utf-8")


# ---------------------------------------------------------------- PDF (1:1, bez bibliotek)
MM = 72 / 25.4
K = 0.5523


def pdf_circle(cx, cy, r):
    k = K * r
    return (f"{cx + r:.2f} {cy:.2f} m "
            f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c "
            f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c "
            f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c "
            f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c f\n")


def write_pdf(path, dots, marks, name, fmin, fmax):
    mx, my_bot, my_top = 15.0, 15.0, 40.0          # marginesy strony w mm
    pw, ph = (PW + 2 * mx) * MM, (PH + my_bot + my_top) * MM
    ox, oy = mx * MM, my_bot * MM
    c = []
    c.append(f"0 0 0 rg\n")
    for x, y in dots:
        c.append(pdf_circle(ox + x * MM, oy + y * MM, DOT_D / 2 * MM))
    for x, y in marks:
        c.append(pdf_circle(ox + x * MM, oy + y * MM, 0.5 * MM))
    c.append(f"1 0 0 RG 0.15 w {ox:.2f} {oy:.2f} {PW * MM:.2f} {PH * MM:.2f} re S\n")
    lines = [
        f"Plytka swiatlowodowa LGP - wariant {name}  |  PMMA bezbarwna, 121 x 170 mm, SKALA 1:1",
        "Czerwony = ciecie (obrys)   Czarny = grawer (kropki, nominalnie 0,25 mm, plytko)",
        "WIDOK OD STRONY GRAWEROWANEJ - grawerowac dokladnie jak na rysunku (bez odbicia).",
        f"Diody od prawej krawedzi 170 mm (gestosc rosnie w lewo: {fmin*100:.1f}% -> {fmax*100:.1f}% pokrycia).",
    ]
    c.append("BT /F1 8 Tf 0 0 0 rg\n")
    ty = oy + PH * MM + 30 * MM
    for i, t in enumerate(lines):
        c.append(f"1 0 0 1 {ox:.2f} {ty - i * 11:.2f} Tm ({t}) Tj\n")
    c.append("ET\n")
    # strzalka "LED" przy prawej krawedzi
    c.append(f"BT /F1 9 Tf 1 0 0 1 {ox + PW * MM + 4:.2f} {oy + PH * MM / 2:.2f} Tm (LED) Tj ET\n")
    stream = zlib.compress("".join(c).encode("ascii"), 9)

    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw:.2f} {ph:.2f}] "
        f"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>".encode(),
        f"<< /Length {len(stream)} /Filter /FlateDecode >>\nstream\n".encode() + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    data = bytearray(b"%PDF-1.4\n")
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(data))
        data += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(data)
    data += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    data += "".join(f"{o:010d} 00000 n \n" for o in offs).encode()
    data += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(bytes(data))


README = """PLYTKI SWIATLOWODOWE (front light czytnika e-book) - opis do zlecenia

Material: PMMA bezbarwna, najlepiej LANA (grawer wychodzi matowo-bialy), 121 x 170 mm.
Ilosc: po 1 szt. kazdego wariantu (A, B, C) + ewentualnie 1-2 zapasowe bez graweru.

Pliki (kazdy wariant w DXF i PDF, ta sama zawartosc, skala 1:1, jednostki mm):
  lgp_A  - rzadki    (pokrycie kropkami ok. 0,8% -> 4%)
  lgp_B  - sredni    (ok. 1,5% -> 7,5%)
  lgp_C  - gesty     (ok. 2,5% -> 13%)

DXF: warstwa CIECIE (czerwona) = obrys do wyciecia,
     warstwa GRAWER (niebieska) = kropki do grawerowania.
PDF: czerwona linia = ciecie, czarne kropki = grawer.

Kropki: nominalnie fi 0,25 mm, plytkie (wystarczy zmatowienie powierzchni,
glebokosc rzedu setnych mm). Jesli laser nie zrobi 0,25 mm, prosze zrobic
najmniejsza mozliwa kropke - rozmieszczenie kropek ma byc zachowane.
Mozna grawerowac jako raster (1 przejscie) lub pojedyncze impulsy w srodkach kol.

WAZNE:
- Rysunek jest w widoku OD STRONY GRAWEROWANEJ - grawerowac dokladnie jak na
  rysunku, bez odbicia lustrzanego.
- Wzor nie jest symetryczny: rzadkie kropki sa przy PRAWEJ krawedzi 170 mm
  (tam beda diody). Ta krawedz powinna byc jak najgladsza (polerowana, jesli mozliwe).
- Znacznik wariantu: 1/2/3 kropki fi 1 mm w lewym gornym rogu (A/B/C).
- Folia ochronna: zostawic na stronie bez graweru.
"""


def main():
    zpath = OUT / "zalacznik_lgp.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for i, (name, (fmin, fmax)) in enumerate(VARIANTS.items()):
            dots = mirror(dots_front_view(fmin, fmax, seed=100 + i))
            marks = mirror(marker(name))
            for ext, fn in (("dxf", write_dxf), ("svg", write_svg)):
                fn(OUT / f"lgp_{name}.{ext}", dots, marks)
            write_pdf(OUT / f"lgp_{name}.pdf", dots, marks, name, fmin, fmax)
            for ext in ("dxf", "pdf"):
                z.write(OUT / f"lgp_{name}.{ext}", f"lgp_{name}.{ext}")
            print(f"wariant {name}: {len(dots)} kropek")
        z.writestr("OPIS.txt", README.replace("\n", "\r\n"))
    print(f"{zpath.name}: {zpath.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
