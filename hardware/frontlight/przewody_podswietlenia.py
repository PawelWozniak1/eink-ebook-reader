# Jak poprowadzic 2 przewody od paska z diodami do plytki z dzielnikami.
# Wymiary z hardware/case/czytnik_eink.scad (widok od przodu = wspolrzedne x, y modelu).
# Uruchom: python przewody_podswietlenia.py  ->  przewody_podswietlenia.png
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# --- z modelu (openscad echo, 27.11) ---
W, H, T = 128.68, 174.8, 16.2
wall, rim_in, rib_w, strip_clr, pcb_t, led_t = 2.0, 3.35, 1.13, 0.15, 1.1, 1.1
front_t, groove_d, strip_h, z_pan, z_mid, z_cav, z_lid = 1.2, 0.8, 4.2, 3.4, 4.8, 5.6, 15.0
pad, clr, stop_l, ih, led_ch = 10.38, 0.3, 5, 170.8, 3.58
slot_x, slot_w, slot_h, wire_y = rim_in + 0.1, 1.8, 4, 80.29
lgp = (wall + led_ch, wall + 0.1 + 0.3, 121, 170)
parts = {  # nazwa: (x, y, w, h, kolor)
    "ESP32-S3": (50.365, 3.75, 27.95, 63.54, "#333"),
    "płytka z\ndzielnikami": (3.85, 70.29, 30, 20, "darkgreen"),
    "sterownik\ne-papieru": (94.48, 54.825, 30.35, 65.15, "royalblue"),
    "TP4056": (96.18, 153.55, 27.85, 17.4, "steelblue"),
    "Pololu": (108.33, 139.08, 16.5, 11.47, "seagreen"),
    "akumulator": (30.94, 102.59, 49.5, 63.36, "#999"),
    "joystick": (4.65, 129.47, 25.29, 41.48, "green"),
}
x_lam = wall + rib_w + strip_clr          # pasek: plecy laminatu
s0 = wall + stop_l + 0.3                  # lewy (dolny) koniec paska w obudowie
C0, PITCH, N = 4.0, 8.853, 18
centers = [C0 + i * PITCH for i in range(N)]
slot0, slot1 = wire_y - slot_h / 2 - s0, wire_y + slot_h / 2 - s0   # przelot we wspolrzednych paska
RED, BLK = "#d01010", "#111"

fig = plt.figure(figsize=(16, 9))
gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.35], height_ratios=[1, 1], wspace=0.12, hspace=0.25)

# ---------------- 1. widok od przodu ----------------
ax = fig.add_subplot(gs[:, 0])
ax.add_patch(Rectangle((0, 0), W, H, fc="#f4f4f4", ec="k", lw=1.5))
ax.add_patch(Rectangle(lgp[:2], *lgp[2:], fc="#cfe8ff", ec="#7ab", lw=0.8, alpha=0.6))
ax.add_patch(Rectangle((wall + 0.1, wall + 0.1), pad - clr - 0.1, ih - 0.2, fc="#888", ec="none", alpha=0.25))
ax.text(7, 30, "listwa", rotation=90, ha="center", va="center", fontsize=8, color="#555")
for n, (x, y, w, h, c) in parts.items():
    big = n.startswith("płytka")
    ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="k" if big else c, lw=1.5 if big else 0.5, alpha=0.75 if big else 0.25))
    ax.text(x + w / 2 + (4 if big else 0), y + h / 2, n, ha="center", va="center", fontsize=8 if big else 7.5,
            color="white" if big else "#333", weight="bold" if big else None)
ax.add_patch(Rectangle((x_lam, s0), pcb_t + led_t, 160.2, fc="gold", ec="#a80", lw=0.6))
for c in centers:
    ax.add_patch(Rectangle((x_lam + pcb_t, s0 + c - 1.8), led_t, 3.6, fc="white", ec="#a80", lw=0.4))
ax.add_patch(Rectangle((slot_x, wire_y - 2), slot_w, slot_h, fc="#ff0", ec="r", lw=1.5, zorder=5))
ax.annotate("pasek z diodami\n(18 szt., w kanale\nprzy lewej ściance)", (4, 40), (16, 48), fontsize=8,
            arrowprops=dict(arrowstyle="->"))
ax.annotate("PRZELOT w listwie\n(na wysokości płytki\nz dzielnikami)", (5, 80.3), (36, 96), fontsize=8.5, color="r",
            weight="bold", arrowprops=dict(arrowstyle="->", color="r"))
ax.plot([5, 9, 14], [81.6, 86.5, 86.5], color=RED, lw=2.2, zorder=6)
ax.plot([5, 9, 14], [79.0, 74.0, 74.0], color=BLK, lw=2.2, zorder=6)
ax.text(14.5, 86.5, "VBAT", fontsize=7, va="center", color="white", weight="bold", zorder=7)
ax.text(14.5, 74, "GND", fontsize=7, va="center", color="white", weight="bold", zorder=7)
ax.plot([96, 60, 34, 12], [160, 150, 100, 88], color="#777", lw=1, ls="--")
ax.text(55, 141, "już jest: OUT+ z TP4056\n→ góra R1 (dzielnik baterii)", fontsize=7, color="#555", rotation=0)
ax.text(W / 2, H + 3, "GÓRA", ha="center", fontsize=9, weight="bold")
ax.text(W / 2, -6, "DÓŁ", ha="center", fontsize=9, weight="bold")
ax.set_xlim(-3, W + 3); ax.set_ylim(-9, H + 7); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("1. Widok od przodu (ekranem do Ciebie, elektronika prześwietlona)", fontsize=10)

# ---------------- 2. pasek z bliska ----------------
ax = fig.add_subplot(gs[0, 1])
x0, x1 = 61.5, 81.5
A, B = 0.5, 3.5
ax.add_patch(Rectangle((x0, 0), x1 - x0, strip_h, fc="#c8783a", ec="k"))
for y in (A, B):
    ax.plot([x0, x1], [y, y], color="#e00", lw=1.2)
for c in centers:
    for cx in (c, c + 4.1):
        if x0 < cx < x1:
            ax.plot([cx, cx], [A, B], color="#e00", lw=1.2)
    if x0 < c < x1:
        ax.add_patch(Rectangle((c - 1.8, 0.6), 3.6, 2.7, fc="#f8f8f0", ec="k"))
        ax.add_patch(Rectangle((c - 0.9, 0.6 + 0.6), 1.8, 1.5, fc="#ffe680", ec="none"))
        ax.add_patch(Rectangle((c + 2.3, 2.1), 1.25, 2.0, fc="#222", ec="k"))
        ax.add_patch(Rectangle((c - 2.6, 0.25), 0.7, 0.5, fc="#c0c0c0", ec="#666", lw=0.5))
        ax.text(c, 1.95, f"dioda {centers.index(c) + 1}", ha="center", fontsize=8)
ax.add_patch(Rectangle((slot0, -0.6), slot1 - slot0, strip_h + 3.6, fc="none", ec="r", ls="--", lw=1.3))
ax.text((slot0 + slot1) / 2, strip_h + 3.3, f"pod przelotem: {slot0:.0f}–{slot1:.0f} mm\nod dolnego końca paska",
        ha="center", fontsize=8, color="r")
# czarny: lut na segmencie katody diody 9, izolacja zaczyna sie zaraz nad nim
bx, rx = 71.6, 74.2
ax.plot(bx, 2.0, "o", ms=9, color="#c0c0c0", mec="k", zorder=6)
ax.plot([bx, bx], [2.0, 2.9], color="#888", lw=2.5, zorder=5)
ax.plot([bx, bx], [2.9, strip_h + 2.6], color=BLK, lw=5, zorder=5)
ax.plot(rx, 3.85, "o", ms=9, color="#c0c0c0", mec="k", zorder=6)
ax.plot([rx, rx], [3.85, strip_h + 2.6], color=RED, lw=5, zorder=5)
ax.annotate("CZARNY: lut na kawałku\nmiedzi przy katodzie diody 9\n(to już jest „−”, przez kroplę cyny)",
            (bx, 2.0), (x0 + 0.3, strip_h + 1.6), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.annotate("izolacja zaczyna się\nPRZED pasem „+”\n(goły drut tu = zwarcie)", (bx, 3.8), (x0 + 0.3, -2.4),
            fontsize=8, color="#b00", arrowprops=dict(arrowstyle="->", color="#b00"))
ax.annotate("CZERWONY: lut na\ngórnym pasie „+”", (rx, 3.85), (x1 - 4.5, strip_h + 1.6), fontsize=8, color=RED,
            arrowprops=dict(arrowstyle="->", color=RED))
ax.text(x1 + 0.3, (B + strip_h) / 2, "pas „+”", va="center", fontsize=8)
ax.text(x1 + 0.3, A / 2, "pas „−”", va="center", fontsize=8)
ax.text(x1 + 0.3, 2, "środkowy\npas", va="center", fontsize=8)
ax.annotate("", (x0 - 1, strip_h + 2.6), (x0 - 1, 0), arrowprops=dict(arrowstyle="->"))
ax.text(x0 - 1.4, strip_h / 2 + 1, "do tyłu czytnika\n(tędy wychodzą przewody)", rotation=90, ha="right", va="center", fontsize=7.5)
ax.set_xlim(x0 - 4, x1 + 4); ax.set_ylim(-3, strip_h + 4.5); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("2. Pasek od strony diod, okolice diod 8 i 9 (licząc od dolnego końca czytnika)", fontsize=10)

# ---------------- 3. przekroj ----------------
ax = fig.add_subplot(gs[1, 1])
gray, lw = "#bbb", 0.6
def R(x, z, w, h, **k):
    ax.add_patch(Rectangle((x, z), w, h, **({"fc": gray, "ec": "k", "lw": lw} | k)))
R(0, 0, wall, T)                                         # scianka
win_x = 12.68 + 2.7 - 0.4                                # okno w ramce: px + aa_left - win_margin
R(wall, 0, win_x - wall, front_t - groove_d)             # ramka pod rowkiem (tylko do okna)
R(wall, 0, rib_w, z_pan)                                 # zeberko
R(wall + led_ch, front_t - groove_d, win_x - wall - led_ch, groove_d)  # ramka pod brzegiem plytki
ax.annotate("OKNO w ramce: tu z przodu jest już tylko płytka LGP,\nona jest szybą (nic przed nią nie ma)", (30, 0.1), (24, -4.2), fontsize=8,
            color="#06c", weight="bold", arrowprops=dict(arrowstyle="->", color="#06c"))
ax.annotate("ramka (brzeg obudowy)\nzasłania pasek z diodami", (8, 0.3), (-7, -4.2), fontsize=8, arrowprops=dict(arrowstyle="->"))
R(wall + led_ch, front_t, 40, 2.0, fc="#cfe8ff")         # plytka LGP
R(12.68, z_pan, 30, 1.2, fc="#666")                      # matryca
R(x_lam, front_t - groove_d, pcb_t, strip_h, fc="gold")  # pasek
ax.add_patch(Rectangle((x_lam + pcb_t, front_t - 0.2), led_t, 2.7, fc="none", ec="k", ls=":", lw=0.8))
# listwa z wycieciem na pasek i przelotem
R(wall + 0.1, z_pan + 1.4, slot_x - wall - 0.1, z_cav - z_pan - 1.4, fc="#999")
R(slot_x + slot_w, z_pan + 1.4, wall + pad - clr - slot_x - slot_w, z_cav - z_pan - 1.4, fc="#999")
R(wall + led_ch + 0.1, z_pan, pad - clr - led_ch - 0.1, 1.4, fc="#999")
R(12.68, z_mid, 30, z_cav - z_mid, fc="tan")             # plytka podporowa
R(wall, z_lid, 40, T - z_lid)                            # klapka
R(wall + 0.15, z_cav + 1, 1.2, z_lid - z_cav - 1)        # rant klapki
R(3.85, z_lid - 1.6, 30, 1.6, fc="darkgreen")            # plytka z dzielnikami
R(10, z_lid - 3, 2.5, 1.4, fc="#c96"); R(20, z_lid - 3, 2.5, 1.4, fc="#c96")
xr, xb = slot_x + 1.25, slot_x + 0.55
ax.plot([xb, xb, 8, 10.5], [3.0, z_cav + 2, z_lid - 4.5, z_lid - 1.6], color=BLK, lw=2.5)
ax.plot([xr, xr, 14, 21], [4.3, z_cav + 1.5, z_lid - 5.5, z_lid - 1.6], color=RED, lw=2.5)
lab = [(1.0, 9, "ścianka", 90), (wall + 0.55, 2.2, "żeberko", 90), (20, 2.2, "płytka LGP", 0), (22, 4.0, "matryca", 0),
       (8.3, 4.7, "listwa", 0), (22, z_lid - 0.8, "płytka z dzielnikami (na klapce)", 0), (25, T - 0.6, "klapka", 0)]
for x, z, t, r in lab:
    ax.text(x, z, t, ha="center", va="center", fontsize=7.5, rotation=r, color="white" if "dzielnik" in t else "k")
ax.annotate("pasek", (x_lam + 0.5, 1.5), (-5, 1), fontsize=8, arrowprops=dict(arrowstyle="->"))
ax.annotate("przelot w listwie", (slot_x + 0.9, 5.1), (16, 8), fontsize=8, color="r", arrowprops=dict(arrowstyle="->", color="r"))
ax.text(24, 8.5, "przewody luźno w komorze,\nok. 3–4 cm każdy", fontsize=8)
ax.text(43, -1.5, "↓ PRZÓD (tu patrzysz)", fontsize=8, weight="bold"); ax.text(42, T - 0.8, "TYŁ", fontsize=8, weight="bold")
ax.set_xlim(-8, 52); ax.set_ylim(-5.5, T + 0.8); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("3. Przekrój przez lewy bok na wysokości przelotu (widok od dołu czytnika)", fontsize=10)

fig.suptitle("Przewody podświetlenia: z paska prosto do tyłu przez przelot w listwie, na płytkę z dzielnikami", fontsize=13, weight="bold")
import sys; fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "przewody_podswietlenia.png", dpi=130, bbox_inches="tight")
print("slot (wsp. paska):", round(slot0, 2), round(slot1, 2), "dioda 9 srodek:", round(centers[8], 2))
