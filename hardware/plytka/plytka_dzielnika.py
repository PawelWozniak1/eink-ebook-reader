# Plytka z dzielnikami baterii + tranzystor podswietlenia (BC337-40), 11 x 8 oczek (raster 2,54 mm).
# Widok OD STRONY ELEMENTOW, ulozony tak jak w czytniku (widok od przodu):
#   lewa krawedz -> do lewej scianki (przelot przewodow paska LED),
#   gora -> w strone TP4056, prawy dol -> w strone ESP32 (GPIO1/GPIO2, GND).
# Gniazdo na klapce ma w srodku 30,8 x 20,8 mm (div_size 30 x 20 + luz 0,4 w czytnik_eink.scad).
# Uruchom: python plytka_dzielnika.py [plik.png]
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch

COLS, ROWS = 11, 8
P = 2.54
def xy(c, r):  # oczko (kolumna 1..11 od lewej, rzad 1..8 od gory) -> wspolrzedne rysunku
    return (c - 0.5) * P, (ROWS - r + 0.5) * P

CU, BR = "#d9a066", "#9a9a9a"
fig = plt.figure(figsize=(17, 10))
gs = fig.add_gridspec(2, 2, width_ratios=[1.55, 1], height_ratios=[1.25, 1], wspace=0.08, hspace=0.18)
ax = fig.add_subplot(gs[:, 0])
ax.add_patch(Rectangle((0, 0), COLS * P, ROWS * P, fc="#2e7d32", ec="k", lw=1.5))
for c in range(1, COLS + 1):
    for r in range(1, ROWS + 1):
        x, y = xy(c, r)
        ax.add_patch(Circle((x, y), 0.85, fc=CU, ec="#8a5a2b", lw=0.5))
        ax.add_patch(Circle((x, y), 0.45, fc="#1b4d1e"))
for c in range(1, COLS + 1):
    ax.text(xy(c, 1)[0], ROWS * P + 0.9, str(c), ha="center", fontsize=9, color="#444")
for r in range(1, ROWS + 1):
    ax.text(-0.9, xy(1, r)[1], "ABCDEFGH"[r - 1], ha="center", va="center", fontsize=9, color="#444")

def bridge(*pts, col=BR, lw=7):  # mostek z cyny / drucik od spodu
    xs, ys = zip(*[xy(*p) for p in pts])
    ax.plot(xs, ys, color=col, lw=lw, solid_capstyle="round", alpha=0.9, zorder=2)

def resistor(a, b, label, col="#e8d3a8"):
    (x1, y1), (x2, y2) = xy(*a), xy(*b)
    ax.plot([x1, x2], [y1, y2], color="#555", lw=2, zorder=3)
    vert = abs(x1 - x2) < 0.1
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    w, h = (2.3, 5.4) if vert else (5.4, 2.3)
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.9",
                                fc=col, ec="k", lw=1, zorder=4))
    for i, k in enumerate(("#8b4513", "#000", "#ffd700")):  # brazowy czarny zolty = 100k
        o = -1.4 + i * 0.9
        if vert: ax.add_patch(Rectangle((cx - 1.15, cy + o), 2.3, 0.35, fc=k, zorder=5))
        else: ax.add_patch(Rectangle((cx + o, cy - 1.15), 0.35, 2.3, fc=k, zorder=5))
    ax.text(cx + (1.6 if vert else 0), cy + (0 if vert else 1.6), label, fontsize=10, weight="bold",
            ha="left" if vert else "center", va="center", color="white", zorder=6)

def wire(p, text, col, dx, dy, ha="left"):
    x, y = xy(*p)
    ax.plot([x, x + dx], [y, y + dy], color=col, lw=3.5, zorder=7, solid_capstyle="round")
    ax.plot(x, y, "o", ms=8, color=col, mec="k", zorder=8)
    ax.text(x + dx + (0.6 if ha == "left" else -0.6), y + dy, text, fontsize=9.5, weight="bold", ha=ha, va="center",
            color=col if col != "#111" else "k", zorder=9,
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))

# --- mostki (szare = cyna albo goly drucik od spodu plytki) ---
bridge((1, 1), (8, 1))                       # szyna VBAT, rzad A, kolumny 1..8 (kolumna 9 PUSTA!)
bridge((1, 8), (11, 8))                      # szyna GND, rzad H, cala szerokosc
bridge((8, 4), (8, 5)); bridge((8, 4), (7, 4)); bridge((7, 4), (7, 3))   # srodek dzielnika baterii -> C i GPIO1
bridge((7, 6), (7, 8))                       # kondensator do GND
bridge((10, 4), (10, 5)); bridge((10, 5), (11, 5))                       # srodek dzielnika ladowarki -> GPIO2
bridge((10, 1), (11, 1))                     # 5V z ladowarki
bridge((1, 6), (2, 6))                       # czarny z paska -> C
bridge((4, 6), (4, 8))                       # E -> GND
bridge((3, 6), (3, 5)); bridge((3, 5), (5, 5))                           # baza -> 470R i R5
bridge((3, 3), (3, 4))                       # GPIO13 -> rezystor 470R

# --- elementy ---
resistor((8, 1), (8, 4), "R1"); resistor((8, 5), (8, 8), "R2")
resistor((10, 1), (10, 4), "R3"); resistor((10, 5), (10, 8), "R4")
resistor((5, 5), (5, 8), "R5")
# kondensator 100 nF (7,4)-(7,6)
(x1, y1), (x2, y2) = xy(7, 4), xy(7, 6)
ax.plot([x1, x2], [y1, y2], color="#555", lw=2, zorder=3)
ax.add_patch(Rectangle((x1 - 1.1, (y1 + y2) / 2 - 1.3), 2.2, 2.6, fc="#e0a030", ec="k", zorder=4))
ax.text(x1, (y1 + y2) / 2, "C", fontsize=10, weight="bold", ha="center", va="center", color="k", zorder=6)
# 0805 470R na oczkach (3,4)-(3,5)
x, y4 = xy(3, 4); _, y5 = xy(3, 5)
ax.add_patch(Rectangle((x - 0.65, y5 + 0.25), 1.3, y4 - y5 - 0.5, fc="#222", ec="w", lw=0.8, zorder=6))
ax.text(x - 1.0, (y4 + y5) / 2, "470R\n0805", fontsize=8, weight="bold", ha="right", va="center", color="white", zorder=6)
# BC337: nozki C (2,6), B (3,6), E (4,6); polozony plaska strona do plytki, korpusem w strone rzedu H
xc, yq = xy(2, 6); xe, _ = xy(4, 6)
ax.add_patch(FancyBboxPatch((xc - 0.9, yq - 4.6), xe - xc + 1.8, 3.6, boxstyle="round,pad=0,rounding_size=1.6",
                            fc="#222", ec="k", alpha=0.75, zorder=5))
for c, n in ((2, "C"), (3, "B"), (4, "E")):
    xx, yy = xy(c, 6)
    ax.plot([xx, xx], [yy, yq - 1.0], color="#bbb", lw=2, zorder=5)
    ax.add_patch(Circle((xx, yy), 0.5, fc="#ffd54f", ec="k", zorder=6))
    ax.text(xx, yy + 1.35, n, ha="center", fontsize=10, weight="bold", color="white", zorder=7)
ax.text((xc + xe) / 2, yq - 2.8, "BC337", ha="center", fontsize=8.5, color="white", weight="bold", zorder=7)

# --- przewody ---
wire((1, 1), "+ z paska LED (czerwony)", "#d01010", -1.6, 3.2, "right")
wire((1, 6), "− z paska LED (czarny)", "#111", -1.6, -1.2, "right")
wire((6, 1), "VBAT ← TP4056 OUT+", "#d01010", 0, 3.4, "left")
wire((11, 1), "5V ← TP4056 IN+", "#ff8f00", 1.6, 3.2, "left")
wire((7, 3), "→ GPIO1", "#6a1b9a", 0, 0.0, "left")
wire((11, 5), "→ GPIO2", "#6a1b9a", 1.6, 0, "left")
wire((3, 3), "→ GPIO13", "#1565c0", 0, 0.0, "left")
wire((11, 8), "→ GND ESP", "#111", 1.6, -1.2, "left")
x9, y9 = xy(9, 1)
ax.annotate("kolumna 9 pusta:\nnie łącz szyny VBAT z 5V!", (x9, y9), (x9 - 3, y9 + 5.6), fontsize=8.5, color="#b00", weight="bold",
            ha="center", arrowprops=dict(arrowstyle="->", color="#b00"))
ax.text(COLS * P / 2, -2.0, "szare paski = mostki z cyny albo goły drucik OD SPODU (tu prześwietlone)", ha="center", fontsize=9, color="#555")
ax.text(-4.5, ROWS * P / 2, "← lewa ścianka\n(przelot paska LED)", rotation=90, ha="center", va="center", fontsize=9, color="#555")
ax.set_xlim(-14, COLS * P + 13); ax.set_ylim(-3.2, ROWS * P + 6.5); ax.set_aspect("equal"); ax.axis("off")
ax.set_title(f"Płytka 11 × 8 oczek ({COLS * P:.1f} × {ROWS * P:.1f} mm), widok od strony elementów\n"
             "(tak jak leży w czytniku, patrząc od przodu)", fontsize=11)

# --- schemat ---
ax = fig.add_subplot(gs[0, 1]); ax.axis("off")
ax.set_title("Schemat", fontsize=11)
txt = """ TP4056 OUT+ ──┬── VBAT ──┬──────────────── + pasek LED
               │          │
              R1 100k    R3 100k ── 5V ── TP4056 IN+
               │          │
     GPIO1 ────┤          ├──── GPIO2
               │          │
         C ────┤         R4 100k
      100n     R2 100k    │
         │     │          │
 GND ────┴─────┴──────────┴──────┐
                                 │
 − pasek LED ────── C            │
                     BC337   E ──┘
 GPIO13 ── 470R ─── B
                    │
             R5 100k ── GND"""
ax.text(0.0, 1.0, txt, family="monospace", fontsize=9.5, va="top", transform=ax.transAxes)
ax.text(0.0, 0.08, "R1–R4, R5: 100 kΩ THT, leżą płasko (paski: brązowy, czarny, żółty)\n"
        "470R: rezystor 0805 (nadruk 471; może być 330–1k), na dwóch sąsiednich oczkach\n"
        "C: 100 nF (nadruk 104)    BC337-40: nóżki C-B-E (płaska strona przodem, nóżki w dół)", fontsize=9, va="top", transform=ax.transAxes)

# --- ciecie ---
ax = fig.add_subplot(gs[1, 1]); ax.axis("off")
ax.set_title("Przycięcie płytki 17 × 10 oczek", fontsize=11)
for c in range(17):
    for r in range(10):
        keep = c < 11 and r < 8
        ax.add_patch(Circle((c * 1.0, -r * 1.0), 0.32, fc=CU if keep else "#ccc", ec="none"))
ax.plot([10.5, 10.5], [0.6, -9.6], "r--", lw=2); ax.plot([-0.6, 16.6], [-7.5, -7.5], "r--", lw=2)
ax.text(13.7, -3.5, "odpad", ha="center", fontsize=10, color="#777"); ax.text(5, -8.6, "odpad", ha="center", fontsize=10, color="#777")
ax.text(5, 1.2, "zostaw 11 × 8 oczek", ha="center", fontsize=10, weight="bold")
ax.text(8, -10.8, "Tnij środkiem następnego rzędu oczek (nożyk po linijce z obu stron i przełam),\n"
        "potem zeszlifuj brzegi do max 30,5 × 20,5 mm.", ha="center", fontsize=9)
ax.set_xlim(-1, 17); ax.set_ylim(-11.6, 2); ax.set_aspect("equal")

fig.suptitle("Płytka: dzielniki baterii + tranzystor podświetlenia BC337", fontsize=14, weight="bold")
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "plytka_dzielnika.png", dpi=120, bbox_inches="tight")
