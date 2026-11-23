# Wizualizacja stojacego paska z diodami 0805 w kanale obok plytki LGP (z bliska).
# Wymiary z hardware/case/czytnik_eink.scad. Uruchom: python pasek_z_bliska.py <plik.png>
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyArrowPatch

# --- obudowa (mm), x od zewnetrznej lewej scianki, z od przodu ---
wall, front_t, glass_t, glass_clr = 2.0, 1.2, 2.0, 0.2
pad, clr, fit, rim_t = 10.38, 0.3, 0.15, 1.2
led_ch = 3.58
x_lgp = wall + led_ch                    # lewa krawedz plytki 5.58
z_pan = front_t + glass_t + glass_clr    # 3.4
z_cav = z_pan + 1.4 + 0.8                # 5.6
px = wall + clr + pad                    # panel 12.68
wx = px + 2.7 - 0.4                      # okno 14.98
rim_in = wall + fit + rim_t

# --- pasek ---
lam_t, led_t, res_t, strip_h = 0.6, 0.8, 0.5, 3.0
x_led_face = x_lgp - 0.1
x_led_back = x_led_face - led_t
x_lam1 = x_led_back                      # dioda z lutem: led_t
x_lam0 = x_lam1 - lam_t
notch = strip_h - (z_pan - front_t) + 0.2  # wyciecie w listwie

C = dict(case="#4a4a4a", listwa="#6d6d6d", lgp="#bfe3f5", lgpe="#5aa9d6", lam="#d9c27a",
         cu="#c8783a", led="#f4f4ee", ledw="#fff27a", res="#222222", pad="#b9b9b9",
         panel="#2d3a4a", spacer="#e8a0b4", txt="#1b1b1b", light="#f5b800")

fig = plt.figure(figsize=(13, 11.2), dpi=150)
fig.suptitle("Pasek z diodami 0805 stojący w kanale — z bliska", fontsize=17, weight="bold", y=0.985)

# =============== 1. PRZEKROJ ===============
a = fig.add_axes([0.05, 0.47, 0.90, 0.47])
a.set_title("1. Przekrój poprzeczny przez lewą krawędź czytnika (przez środek diody)", fontsize=12.5, loc="left")
R = lambda x0, z0, w, h, c, **k: a.add_patch(Rectangle((x0, z0), w, h, fc=c, ec=k.pop("ec", "black"), lw=k.pop("lw", 0.6), **k))

# ramka przodu z oknem i scianka
R(0, 0, wx, front_t, C["case"])
R(0, 0, wall, 7.2, C["case"])
a.add_patch(Polygon([[wx, 0], [wx + 1.0, 0], [wx + 0.6, front_t], [wx, front_t]], fc="white", ec="none"))
# plytka LGP
R(x_lgp, front_t, 16 - x_lgp, glass_t, C["lgp"], ec=C["lgpe"], lw=1)
for i in range(9):  # kropki graweru od strony ekranu (tyl plytki)
    xx = 7.5 + i * 0.95
    a.add_patch(Rectangle((xx, front_t + glass_t - 0.08), 0.12, 0.08, fc=C["lgpe"], ec="none"))
# matryca
R(px, z_pan, 16 - px, 1.2, C["panel"])
# listwa z wycieciem
lx0, lx1 = wall + 0.1, wall + pad - clr
a.add_patch(Polygon([[lx0, z_pan + notch], [x_lgp + 0.05, z_pan + notch], [x_lgp + 0.05, z_pan], [lx1, z_pan],
                     [lx1, z_cav], [lx0, z_cav]], fc=C["listwa"], ec="black", lw=0.6))
# rant klapki
R(wall + fit, z_cav, rim_t, 1.6, C["case"])
a.text(wall + fit + rim_t + 0.2, z_cav + 1.25, "rant klapki", fontsize=8.5, va="center")
# zeberko drukowane razem z ramka (bez linii na styku z ramka i scianka)
rib_w = x_lam0 - 0.15 - wall
a.add_patch(Rectangle((wall - 0.02, front_t - 0.02), rib_w + 0.02, z_pan - front_t + 0.02, fc=C["case"], ec="none"))
a.plot([wall + rib_w, wall + rib_w, wall], [front_t, z_pan, z_pan], color="black", lw=0.6)
# laminat + miedz
R(x_lam0, front_t, lam_t, strip_h, C["lam"])
R(x_lam1 - 0.035, front_t, 0.035, strip_h, C["cu"], ec="none")
# rezystor (obok diody, za plaszczyzna przekroju) - kontur przerywany
a.add_patch(Rectangle((x_lam1, front_t + 0.7), res_t, 1.25, fc="none", ec="#444", ls="--", lw=0.8))
# dioda pionowo: dol 1,2..3,2 = dokladnie grubosc plytki
R(x_led_back, front_t, led_t, 2.0, C["led"])
R(x_led_face - 0.08, front_t + 0.35, 0.08, 1.3, C["ledw"], ec="none")
R(x_led_back, front_t, led_t * 0.35, 0.4, C["pad"], lw=0.3)
R(x_led_back, front_t + 1.6, led_t * 0.35, 0.4, C["pad"], lw=0.3)
# swiatlo
for dz, ang in [(1.0, 0), (0.6, -0.25), (1.4, 0.25)]:
    z0 = front_t + dz
    a.add_patch(FancyArrowPatch((x_led_face + 0.05, z0), (x_led_face + 2.6, z0 + ang * 2.6),
                                arrowstyle="-|>", mutation_scale=9, color=C["light"], lw=1.6))
a.annotate("", xy=(9.3, z_pan + 0.05), xytext=(8.7, front_t + 0.6),
           arrowprops=dict(arrowstyle="-|>", color=C["light"], lw=1.4))
a.text(9.6, front_t + 0.75, "kropka rozprasza światło\n→ na matrycę, z niej do oka", fontsize=8, color="#8a6a00")

# wymiary
def dim_z(x, z0, z1, txt, side=1):
    a.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a.text(x + 0.12 * side, (z0 + z1) / 2, txt, fontsize=8.5, va="center", ha="left" if side > 0 else "right")
def dim_x(z, x0, x1, txt):
    a.annotate("", xy=(x0, z), xytext=(x1, z), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a.text((x0 + x1) / 2, z - 0.12, txt, fontsize=8.5, ha="center", va="top")
dim_x(-0.35, wall, x_lgp, f"kanał {led_ch:.2f}")
dim_z(16.25, front_t, front_t + glass_t, "płytka\n2,0")
a.plot([x_lgp, 16.6], [front_t, front_t], color="#999", lw=0.4, ls=":")

# opisy
def lab(xy, xyt, t):
    a.annotate(t, xy=xy, xytext=xyt, fontsize=9.2, arrowprops=dict(arrowstyle="-", lw=0.6, color="#333"),
               va="center", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbb", lw=0.5))
lab((x_lam0 + 0.3, front_t + 2.7), (-2.6, 4.6), "pasek: laminat 0,6 × 3,0 mm (miedź od strony płytki)")
lab((x_led_back + 0.4, front_t + 1.0), (3.0, -1.35), "dioda 0805 pionowo: świeci prosto w krawędź płytki")
lab((x_lam1 + 0.25, front_t + 2.4), (6.4, 7.0), "rezystor 68 Ω obok diody (za przekrojem)")
lab((wall + 1.0, front_t + 1.2), (-2.6, 2.4), f"żeberko {rib_w:.2f} mm, drukowane\nrazem z ramką — dopycha\ndiody do płytki")
lab((x_lgp + 0.5, z_pan + notch - 0.2), (6.6, 4.9), f"wycięcie w listwie {notch:.1f} mm na górę paska")
lab((11, z_pan + 1.5), (13.4, 6.2), "listwa (osobny druk)")
lab((13.5, z_pan + 0.6), (12.9, 2.75), "matryca e-ink")
lab((12.5, front_t + 1.0), (12.2, -1.0), "płytka LGP")
lab((1.0, 0.6), (-2.6, -0.6), "ramka przodu / ścianka")
a.text(wx + 0.3, -0.25, "okno ekranu →", fontsize=8.5, va="top")
a.text(-2.7, 7.4, "↓ przód (strona ekranu)   ·   ↑ tył (klapka)", fontsize=9, color="#555")
a.set_xlim(-2.9, 17.2); a.set_ylim(-1.9, 7.8); a.set_aspect("equal"); a.axis("off")

# =============== 2. WIDOK PASKA ===============
b = fig.add_axes([0.05, 0.075, 0.90, 0.36])
b.set_title("2. Pasek widziany od strony płytki (płytka zdjęta) — 2 z 12 szczebli, co 13,4 mm", fontsize=12.5, loc="left")
B = lambda x0, z0, w, h, c, **k: b.add_patch(Rectangle((x0, z0), w, h, fc=c, ec=k.pop("ec", "none"), lw=k.pop("lw", 0.6), **k))
L, pitch = 21.5, 13.4
B(0, 0, L, strip_h, C["lam"], ec="black")
B(0, 0, L, 0.45, C["cu"])                  # "-"
B(0, 2.55, L, 0.45, C["cu"])               # "+"
for x0 in (2.5, 2.5 + pitch):
    # wyspa laczaca gorny pad diody z lewym padem rezystora
    b.add_patch(Polygon([[x0 - 0.15, 2.3], [x0 + 2.3, 2.3], [x0 + 2.3, 0.65], [x0 + 1.65, 0.65],
                         [x0 + 1.65, 1.45], [x0 - 0.15, 1.45]], fc=C["cu"], ec="none"))
    B(x0 + 3.2, 0.65, 0.7, 1.95, C["cu"])  # jezyk "+" do rezystora
    # dioda
    B(x0, 0, 1.25, 2.0, C["led"], ec="black")
    B(x0 + 0.18, 0.5, 0.89, 1.0, C["ledw"], ec="#c9b400", lw=0.4)
    B(x0, 0, 1.25, 0.4, C["pad"], ec="black", lw=0.4)
    B(x0, 1.6, 1.25, 0.4, C["pad"], ec="black", lw=0.4)
    b.plot([x0 + 0.35, x0 + 0.9], [0.62, 0.62], color="#2a7a2a", lw=1.6)  # znacznik katody
    # rezystor
    B(x0 + 1.75, 0.7, 2.0, 1.25, C["res"], ec="black")
    B(x0 + 1.75, 0.7, 0.42, 1.25, C["pad"], ec="black", lw=0.4)
    B(x0 + 3.33, 0.7, 0.42, 1.25, C["pad"], ec="black", lw=0.4)
    b.text(x0 + 2.75, 1.32, "680", color="white", fontsize=8, ha="center", va="center", family="monospace")
b.text(L + 0.3, 2.78, "„+” → TP4056 OUT+", fontsize=9.5, va="center", color="#9a4a10", weight="bold")
b.text(L + 0.3, 0.22, "„−” → AO3400 (D)", fontsize=9.5, va="center", color="#9a4a10", weight="bold")
b.plot([L, L + 0.25], [2.78, 2.78], color="#9a4a10"); b.plot([L, L + 0.25], [0.22, 0.22], color="#9a4a10")
# wymiary i opisy
b.annotate("", xy=(-0.4, 0), xytext=(-0.4, 3.0), arrowprops=dict(arrowstyle="<->", lw=0.8))
b.text(-0.55, 1.5, "3,0", fontsize=9, ha="right", va="center")
b.annotate("", xy=(2.5, 3.35), xytext=(2.5 + pitch, 3.35), arrowprops=dict(arrowstyle="<->", lw=0.8))
b.text(2.5 + pitch / 2, 3.45, "13,4 mm", fontsize=9, ha="center", va="bottom")
b.annotate("", xy=(-0.4, -0.35), xytext=(-0.4, 2.0), arrowprops=dict(arrowstyle="-", lw=0))
b.plot([-0.25, L + 0.2], [2.0 + 0.004, 2.0 + 0.004], ls=":", color=C["lgpe"], lw=1)
b.text(10.3, 2.08, "grubość płytki LGP (2,0) — dioda zajmuje dokładnie tyle", fontsize=8, color=C["lgpe"], va="bottom", ha="center")

def lb(xy, xyt, t):
    b.annotate(t, xy=xy, xytext=xyt, fontsize=9.2, arrowprops=dict(arrowstyle="-", lw=0.6, color="#333"),
               va="center", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbb", lw=0.5))
x0 = 2.5
lb((x0 + 0.6, 1.0), (0.3, -1.4), "dioda 0805 pionowo, katoda (−) na dole")
lb((x0 + 2.75, 0.9), (7.4, -1.4), "rezystor 0805 68 Ω poziomo")
lb((x0 + 2.0, 2.15), (3.0, 4.35), "wyspa miedzi: łączy diodę z rezystorem")
lb((x0 + 3.55, 2.3), (12.0, 4.35), "język „+” do rezystora")
lb((x0 + pitch + 0.6, 1.43), (17.4, -1.4), "nacięcia nożykiem ~0,2 mm\n(goły laminat)")
b.text(0, -2.55, "↓ przód czytnika (strona ekranu)", fontsize=9, color="#555")
b.set_xlim(-1.6, 27.5); b.set_ylim(-2.9, 4.9); b.set_aspect("equal"); b.axis("off")

# =============== legenda / uwagi ===============
fig.text(0.05, 0.02,
         "Kolejność: 1) natnij miedź (2 pasy wzdłuż + wyspy i języki), 2) przylutuj rezystory, 3) diody — katodą do dolnego pasa, "
         "dolna krawędź diody równo z krawędzią paska,\n"
         "4) sprawdź każdy szczebel zasilaczem 3–4 V, 5) wsuń pasek od tyłu między żeberko a płytkę, diodami do płytki.\n"
         "Wymiary w mm, z modelu czytnik_eink.scad; płytkę i laminat zmierz po zakupie.",
         fontsize=9.5, color="#333", va="bottom")
fig.savefig(sys.argv[1], facecolor="white")
print("ok", sys.argv[1])
