# Pasek z diodami, wersja "proste naciecia":
#   - 2 dlugie proste naciecia na calej dlugosci (A nad pasem "-", B pod pasem "+"),
#   - przy kazdej diodzie 2 krotkie naciecia pionowe miedzy A i B,
#   - katoda laczy sie z pasem "-" kropla cyny przez naciecie A (mostek),
#   - rezystor 0805 100 R stoi pionowo w poprzek naciecia B (dol na wyspie, gora na pasie "+").
# Diody 3,6 x 2,7 x 0,8 mm (okienko 1,8 x 1,5) leza wzdluz paska, pady po bokach.
# Wymiary z hardware/case/czytnik_eink.scad. Uruchom: python pasek_gotowy.py
#   -> pasek_gotowy.png, pasek_wymiary.pdf (do ogladania na ekranie), pasek_szablon_1do1.pdf
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, Ellipse

# --- z czytnik_eink.scad ---
N = 18                     # led_n
L = 160.2                  # dlugosc paska = ih - 2*stop_l - 0,6
H = 4.1                    # strip_h
GROOVE = 0.8               # groove_d: tyle paska siedzi ponizej dna kanalu
DROP = 0.2                 # led_drop: dol diody ponizej dna kanalu
PLATE = 2.0                # grubosc plytki LGP
# --- dioda, rezystor, naciecia ---
LED_L, LED_H, PAD = 3.6, 2.7, 0.7   # dlugosc wzdluz paska, wysokosc, pad na kazdym koncu
EMIT_L, EMIT_H = 1.8, 1.5           # swiecace okienko
LED_Y = round(GROOVE - DROP, 2)     # dol diody od dolnej krawedzi paska (0,6)
A, B = 0.5, 3.5                     # dlugie naciecia: nad pasem "-" i pod pasem "+"
R_W, R_L, R_PAD = 1.25, 2.0, 0.45   # rezystor 0805 stojacy: szerokosc (wzdluz paska), dlugosc (w pionie), pad
R_X0 = LED_L / 2 + 0.5              # lewa krawedz rezystora od srodka diody (2,3)
R_Y0 = 2.1                          # dol rezystora od dolu paska: dolny pad na wyspie, gorny na pasie "+"
CUT2 = 4.1                          # drugie naciecie pionowe od srodka diody (za rezystorem)
BR_X = -(LED_L / 2 + 0.45)          # mostek z cyny: srodek, od srodka diody (na lewo od diody)
C0 = 4.0                            # srodek 1. diody od lewego konca
PITCH = 8.853                       # rozstaw diod
centers = [C0 + i * PITCH for i in range(N)]
CU, CUT, SOLDER = "#c8783a", "#e00000", "#c0c0c0"
assert R_Y0 > A + 0.3 and R_Y0 + R_PAD < B - 0.15 and R_Y0 + R_L - R_PAD >= B + 0.1 and R_Y0 + R_L <= H + 1e-9
assert R_X0 + R_W + 0.3 < CUT2 and centers[-1] + CUT2 < L - 0.5 and centers[0] + BR_X - 0.4 > 0
f1 = lambda x: f"{x:.1f}".replace(".", ",")


def cuts(c_list, x_from=0.0, x_to=L):
    s = [(x_from, A, x_to, A), (x_from, B, x_to, B)]
    for c in c_list:
        s += [(c, A, c, B), (c + CUT2, A, c + CUT2, B)]
    return s


def parts(ax, c, x0=0.0, y0=0.0, lw=0.4, txt=False):
    x = x0 + c
    ax.add_patch(Ellipse((x + BR_X, y0 + A), 0.7, 0.9, fc=SOLDER, ec="#777", lw=lw * 0.7, zorder=5))  # kropla cyny
    ax.add_patch(Rectangle((x - LED_L / 2, y0 + LED_Y), LED_L, LED_H, fc="#f4f4ee", ec="black", lw=lw, zorder=4))
    for px in (x - LED_L / 2, x + LED_L / 2 - PAD):
        ax.add_patch(Rectangle((px, y0 + LED_Y), PAD, LED_H, fc="#b9b9b9", ec="black", lw=lw * 0.7, zorder=4))
    ax.add_patch(Rectangle((x - EMIT_L / 2, y0 + LED_Y + (LED_H - EMIT_H) / 2), EMIT_L, EMIT_H,
                           fc="#fff27a", ec="#c9b400", lw=lw * 0.7, zorder=4))
    ax.add_patch(Rectangle((x + R_X0, y0 + R_Y0), R_W, R_L, fc="#222", ec="black", lw=lw, zorder=4))
    for py in (R_Y0, R_Y0 + R_L - R_PAD):
        ax.add_patch(Rectangle((x + R_X0, y0 + py), R_W, R_PAD, fc="#b9b9b9", ec="black", lw=lw * 0.7, zorder=4))
    if txt:
        ax.text(x + R_X0 + R_W / 2, y0 + R_Y0 + R_L / 2, "101", color="white", fontsize=8, ha="center", va="center",
                rotation=90, family="monospace", zorder=6)
        ax.text(x - LED_L / 2 + PAD / 2, y0 + LED_Y + LED_H + 0.1, "K", ha="center", va="bottom", fontsize=14,
                weight="bold", color="#1b8a1b", zorder=8)


def strip(ax, c_list, x_from=0.0, x_to=L, lw_cut=0.6, lw=0.3, txt=False):
    ax.add_patch(Rectangle((x_from, 0), x_to - x_from, H, fc=CU, ec="black", lw=0.6))
    for x0, y0, x1, y1 in cuts(c_list, x_from, x_to):
        if x_from <= x0 <= x_to:
            ax.plot([x0, x1], [y0, y1], color=CUT, lw=lw_cut, zorder=6, alpha=0.9)  # na wierzchu: widac tez pod czesciami
    for c in c_list:
        if x_from - 1 <= c <= x_to + 1:
            parts(ax, c, lw=lw, txt=txt)


def dz(ax, x, z0, z1, t, fs=9):
    ax.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text(x + 0.12, (z0 + z1) / 2, t, fontsize=fs, va="center")


def dx(ax, x0, x1, y, t, fs=9):
    ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text((x0 + x1) / 2, y - 0.08, t, ha="center", va="top", fontsize=fs)


def lab(ax, xy, xyt, t, fs=10):
    ax.annotate(t, xy=xy, xytext=xyt, fontsize=fs, va="center", arrowprops=dict(arrowstyle="-", lw=0.7, color="#333"),
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#bbb", lw=0.5), zorder=7)


def page_overview(fig):
    fig.suptitle("Pasek z diodami — wersja z prostymi nacięciami", fontsize=17, weight="bold", y=0.97)
    a = fig.add_axes([0.04, 0.62, 0.92, 0.26])
    a.set_title(f"1. Cały pasek {f1(L)} × {f1(H)} mm, {N} diod (widok od strony miedzi, wymiary w mm)", loc="left", fontsize=12)
    strip(a, centers)
    a.text(-1, H - 0.3, "„+”", ha="right", fontsize=10, weight="bold", color="#9a4a10")
    a.text(-1, 0.0, "„−”", ha="right", fontsize=10, weight="bold", color="#9a4a10")
    dx(a, 0, L, -0.8, f"{f1(L)}")
    dx(a, 0, centers[0], H + 1.3, f"{f1(C0)}")
    a.text(0, -2.6, "← z tej strony lutujesz przewody: czerwony do pasa „+” (góra), czarny do pasa „−” (dół)", fontsize=9, va="top")
    a.set_xlim(-12, L + 2); a.set_ylim(-4, H + 3); a.set_aspect("equal"); a.axis("off")

    b = fig.add_axes([0.04, 0.08, 0.92, 0.48])
    b.set_title("2. Lewy koniec z bliska: 3 pierwsze diody", loc="left", fontsize=12)
    strip(b, centers, 0, 27.5, lw_cut=1.6, lw=0.6)
    dz(b, 28.0, 0, A, f1(A)); dz(b, 28.0, 0, B, f1(B)); dz(b, 29.6, 0, H, f1(H))
    for i in range(3):
        for x in (centers[i], centers[i] + CUT2):
            b.plot([x] * 2, [-0.25, -0.6], color="black", lw=0.6)
            b.text(x, -0.7, f1(x), ha="center", va="top", fontsize=9)
    b.text(0, -1.6, "Liczby pod paskiem: położenie nacięć pionowych od lewego końca. Pełna tabela na stronie 3.", fontsize=9)
    b.set_xlim(-1, 31.5); b.set_ylim(-2.2, H + 1); b.set_aspect("equal"); b.axis("off")


def page_rung(fig):
    fig.suptitle("Jeden szczebel z bliska (wymiary od środka diody i od dolnej krawędzi paska, mm)", fontsize=15,
                 weight="bold", y=0.97)
    b = fig.add_axes([0.03, 0.18, 0.94, 0.72])
    c = 5.5
    w0, w1 = 0.0, c + PITCH - 0.5
    b.add_patch(Rectangle((w0, 0), w1 - w0, H, fc=CU, ec="black", lw=0.8))
    b.add_patch(Rectangle((w0, GROOVE), w1 - w0, PLATE, fc="#7fb3ff", alpha=0.13, ec="none"))
    for x0, y0, x1, y1 in cuts([c - PITCH, c], w0, w1):
        if w0 <= x0 <= w1:
            b.plot([x0, x1], [y0, y1], color=CUT, lw=2.5, zorder=6, alpha=0.85)
    parts(b, c, lw=0.9, txt=True)
    lab(b, (w1 - 0.6, H - 0.25), (w1 - 2.6, H + 1.3), "pas „+”")
    lab(b, (w1 - 0.6, 0.22), (w1 - 3.8, -1.9), f"pas „−” (dolne {f1(GROOVE)} mm siedzi w rowku kanału)")
    lab(b, (c + BR_X, A), (-2.6, -1.9), "kropla cyny: łączy segment katody\nz pasem „−” przez nacięcie")
    lab(b, (c - 2.8, 2.6), (-2.6, H + 1.3), "segment katody")
    lab(b, (c + 3.85, 1.0), (c + 0.6, -2.7), "wyspa: anoda + dół rezystora")
    lab(b, (c, 3.15), (c - 2.6, H + 0.75), "nacięcie 1: pod środkiem diody")
    lab(b, (c + R_X0 + R_W / 2, R_Y0 + R_L - 0.2), (c + 0.2, H + 1.9), "rezystor 100 Ω stoi pionowo:\ndół na wyspie, góra na pasie „+”")
    lab(b, (c, LED_Y + LED_H / 2), (-2.6, 2.0), "okienko świecące\n(w stronę płytki)")
    lab(b, (0.8, GROOVE + PLATE - 0.15), (-2.6, 3.4), "wysokość płytki LGP")
    dz(b, w1 + 0.35, 0, A, f1(A)); dz(b, w1 + 0.35, B, H, f1(H - B))
    dz(b, w1 + 1.8, 0, LED_Y, f1(LED_Y)); dz(b, w1 + 1.8, LED_Y, LED_Y + LED_H, f"dioda {f1(LED_H)}")
    dz(b, w1 + 3.5, 0, R_Y0, f1(R_Y0)); dz(b, w1 + 3.5, R_Y0, R_Y0 + R_L, f"rezystor {f1(R_L)}")
    dz(b, w1 + 5.6, 0, H, f1(H))
    yb = -0.35
    dx(b, c - LED_L / 2, c, yb, f1(LED_L / 2)); dx(b, c, c + R_X0, yb, f1(R_X0))
    dx(b, c + R_X0, c + R_X0 + R_W, yb, f1(R_W)); dx(b, c + R_X0 + R_W, c + CUT2, yb, f1(CUT2 - R_X0 - R_W))
    dx(b, c, c + CUT2, yb - 0.75, f"drugie nacięcie {f1(CUT2)} za środkiem diody")
    b.set_xlim(-3, w1 + 7); b.set_ylim(-3, H + 2.6); b.set_aspect("equal"); b.axis("off")
    fig.text(0.04, 0.05,
             "Prąd: pas „+” → rezystor → wyspa → dioda (anoda → katoda) → segment katody → kropla cyny → pas „−”.\n"
             "Pierwsze nacięcie pionowe jest dokładnie pod środkiem diody (między jej padami), drugie 4,1 mm dalej, za rezystorem.\n"
             "Katoda (K) w lewo. Dół diody 0,6 mm od dolnej krawędzi paska, czyli tuż nad nacięciem A.", fontsize=10.5, color="#222")


def page_table(fig):
    fig.suptitle("Tabela: wszystko liczone od LEWEGO końca paska (mm)", fontsize=15, weight="bold", y=0.96)
    ax = fig.add_axes([0.05, 0.05, 0.9, 0.85]); ax.axis("off")
    head = ["dioda", "nacięcie 1\n(środek diody)", "nacięcie 2", "dioda\nod – do", "rezystor\nod – do", "kropla cyny\n(na lewo od diody)"]
    rows = [[str(i + 1), f1(c), f1(c + CUT2), f"{f1(c - LED_L / 2)} – {f1(c + LED_L / 2)}",
             f"{f1(c + R_X0)} – {f1(c + R_X0 + R_W)}", f1(c + BR_X)] for i, c in enumerate(centers)]
    t = ax.table(cellText=rows, colLabels=head, loc="upper center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 1.55)
    for (r, _), cell in t.get_celld().items():
        if r == 0:
            cell.set_facecolor("#eee"); cell.set_height(cell.get_height() * 1.7); cell.set_text_props(weight="bold")
    ax.text(0, -0.02, f"Nacięcia poziome na CAŁEJ długości: A = {f1(A)} mm i B = {f1(B)} mm od dolnej krawędzi.\n"
            f"Nacięcia pionowe tylko między A i B (od {f1(A)} do {f1(B)} mm). Wysokości części: dioda od {f1(LED_Y)} do "
            f"{f1(LED_Y + LED_H)} mm, rezystor od {f1(R_Y0)} do {f1(R_Y0 + R_L)} mm.",
            transform=ax.transAxes, fontsize=10.5, va="top")


fig = plt.figure(figsize=(13, 10.5), dpi=150); page_overview(fig); fig.savefig("pasek_gotowy.png", facecolor="white"); plt.close(fig)

with PdfPages("pasek_wymiary.pdf") as pdf:
    for fn in (page_overview, page_rung, page_table):
        fig = plt.figure(figsize=(16.5, 11.7)); fn(fig); pdf.savefig(fig, facecolor="white"); plt.close(fig)

# szablon 1:1, A4 poziomo (gdyby jednak dalo sie wydrukowac)
MM = 1 / 25.4
f2 = plt.figure(figsize=(297 * MM, 210 * MM))
ax = f2.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.set_aspect("equal"); ax.axis("off")
ax.text(15, 195, f"Szablon paska 1:1 ({N} diod, rezystory 100 Ω, proste nacięcia) — drukuj w skali 100%", fontsize=12, weight="bold")
ax.plot([15, 115], [180, 180], color="black", lw=1.2)
for t in range(0, 101, 10):
    ax.plot([15 + t] * 2, [180, 182.5 if t % 50 else 184], color="black", lw=0.8)
ax.text(120, 180, "← ta kreska musi mieć dokładnie 100 mm", fontsize=9, va="center")
for row, (y, with_parts) in enumerate([(140, False), (100, True)]):
    ax.add_patch(Rectangle((15, y), L, H, fc="none", ec="black", lw=0.4))
    for x0, y0, x1, y1 in cuts(centers):
        ax.plot([15 + x0, 15 + x1], [y + y0, y + y1], color=CUT, lw=0.3)
    if with_parts:
        for c in centers:
            parts(ax, c, x0=15, y0=y, lw=0.15)
    ax.text(15, y + H + 3, ["Nacięcia (czerwone).", "To samo z częściami."][row], fontsize=8)
f2.savefig("pasek_szablon_1do1.pdf")
print(f"ok: {N} diod co {PITCH} mm, pierwsza {C0} mm, ostatnie naciecie {centers[-1] + CUT2:.2f} mm (pasek {L})")
