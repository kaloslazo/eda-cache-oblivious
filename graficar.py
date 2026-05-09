import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import os

with open("results.json") as f:
    data = json.load(f)

r      = data["resultados"]
ns     = [x["N"]        for x in r]
bst    = [x["bst_ns"]   for x in r]
veb    = [x["veb_ns"]   for x in r]
speed  = [x["speedup"]  for x in r]
log32  = [x["log32N"]   for x in r]
hs     = [x["h"]        for x in r]
B      = data["B"]
L2     = data["L2_bytes"]
Q      = data["Q"]
T      = data["T"]
hw     = data["hardware"]

ns_m   = [n / 1e6 for n in ns]   # millones para el eje x

os.makedirs("graficos", exist_ok=True)

AZUL   = "#2563EB"
ROJO   = "#DC2626"
VERDE  = "#16A34A"
GRIS   = "#6B7280"
FONDO  = "#F9FAFB"
NEGRO  = "#111827"

plt.rcParams.update({
    "font.family":  "monospace",
    "font.size":    11,
    "axes.facecolor": FONDO,
    "figure.facecolor": "white",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":    True,
    "grid.alpha":   0.4,
    "grid.linestyle": "--"
})


# ─── 1. tiempo bst vs veb ────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(ns_m, bst, marker="o", color=ROJO,  linewidth=2.5, markersize=7, label="BST con punteros")
ax.plot(ns_m, veb, marker="s", color=AZUL,  linewidth=2.5, markersize=7, label="Static Tree (vEB)")
ax.axvline(x=2, color=GRIS, linestyle=":", linewidth=1.5, label="punto de cruce ~2M")
ax.set_xlabel("N (millones de elementos)")
ax.set_ylabel("tiempo promedio (ns / query)")
ax.set_title("BST vs Cache-Oblivious Static Tree — tiempo por query")
ax.legend()
ax.set_xticks(ns_m)
ax.set_xticklabels([f"{x:.1f}M" for x in ns_m], rotation=30)
plt.tight_layout()
plt.savefig("graficos/01_tiempo_bst_vs_veb.png", dpi=150)
plt.close()


# ─── 2. speedup vs n ─────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(ns_m, speed, marker="D", color=VERDE, linewidth=2.5, markersize=8, label="speedup observado")
ax.axhline(y=1.0,  color=GRIS, linestyle="--", linewidth=1.5, label="speedup = 1 (igual rendimiento)")
ax.fill_between(ns_m, 1, speed,
                where=[s > 1 for s in speed], alpha=0.15, color=VERDE, label="zona vEB gana")
ax.fill_between(ns_m, speed, 1,
                where=[s < 1 for s in speed], alpha=0.15, color=ROJO,  label="zona BST gana")
ax.axvline(x=2, color=GRIS, linestyle=":", linewidth=1.5, label="punto de cruce")
ax.set_xlabel("N (millones de elementos)")
ax.set_ylabel("speedup  (BST_ns / vEB_ns)")
ax.set_title("Speedup del Static Tree sobre BST")
ax.legend(fontsize=9)
ax.set_xticks(ns_m)
ax.set_xticklabels([f"{x:.1f}M" for x in ns_m], rotation=30)
plt.tight_layout()
plt.savefig("graficos/02_speedup.png", dpi=150)
plt.close()


# ─── 3. log-log crecimiento ──────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
ax.loglog(ns, bst, marker="o", color=ROJO, linewidth=2.5, markersize=7, label="BST")
ax.loglog(ns, veb, marker="s", color=AZUL, linewidth=2.5, markersize=7, label="vEB")
ax.set_xlabel("N (log scale)")
ax.set_ylabel("ns / query (log scale)")
ax.set_title("Crecimiento del tiempo — escala log-log")
ax.legend()
ax.set_xticks(ns)
ax.set_xticklabels([f"{n//1000000}M" if n >= 1000000 else f"{n//1000}K" for n in ns], rotation=30)
plt.tight_layout()
plt.savefig("graficos/03_loglog.png", dpi=150)
plt.close()


# ─── 4. barras agrupadas bst vs veb ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 5))
x      = np.arange(len(ns))
ancho  = 0.35
bars1  = ax.bar(x - ancho/2, bst, ancho, color=ROJO, alpha=0.85, label="BST")
bars2  = ax.bar(x + ancho/2, veb, ancho, color=AZUL, alpha=0.85, label="vEB")
for bar in bars1:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}", ha="center", va="bottom", fontsize=8, color=ROJO)
for bar in bars2:
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f"{bar.get_height():.0f}", ha="center", va="bottom", fontsize=8, color=AZUL)
ax.set_xticks(x)
ax.set_xticklabels([f"{n//1000000}M" if n >= 1000000 else f"{n//1000}K" for n in ns])
ax.set_ylabel("ns / query")
ax.set_title("Comparacion directa por N")
ax.legend()
plt.tight_layout()
plt.savefig("graficos/04_barras.png", dpi=150)
plt.close()


# ─── 5. crecimiento relativo normalizado ─────────────────────────────────────
bst_norm = [b / bst[0] for b in bst]
veb_norm = [v / veb[0] for v in veb]
fig, ax  = plt.subplots(figsize=(10, 5))
ax.plot(ns_m, bst_norm, marker="o", color=ROJO, linewidth=2.5, markersize=7, label="BST (normalizado)")
ax.plot(ns_m, veb_norm, marker="s", color=AZUL, linewidth=2.5, markersize=7, label="vEB (normalizado)")
ax.set_xlabel("N (millones)")
ax.set_ylabel("tiempo relativo  (1.0 = N=500K)")
ax.set_title("Crecimiento relativo — ambos normalizados a N=500K")
ax.legend()
ax.set_xticks(ns_m)
ax.set_xticklabels([f"{x:.1f}M" for x in ns_m], rotation=30)
plt.tight_layout()
plt.savefig("graficos/05_crecimiento_relativo.png", dpi=150)
plt.close()


# ─── 6. speedup vs log32(n) teorico ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(log32, speed, marker="D", color=VERDE, linewidth=2.5, markersize=8, label="speedup observado")
ax.axhline(y=1.0, color=GRIS, linestyle="--", linewidth=1.5)
for i, (lx, sp, n) in enumerate(zip(log32, speed, ns)):
    label = f"{n//1000000}M" if n >= 1000000 else f"{n//1000}K"
    ax.annotate(label, (lx, sp), textcoords="offset points",
                xytext=(6, 4), fontsize=8, color=GRIS)
ax.set_xlabel("log_32(N)  = h / 5")
ax.set_ylabel("speedup observado")
ax.set_title("Speedup vs complejidad teorica de cache misses")
ax.legend()
plt.tight_layout()
plt.savefig("graficos/06_speedup_vs_teoria.png", dpi=150)
plt.close()


# ─── 7. tabla como imagen ────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 4))
ax.axis("off")

headers = ["N", "h", "bst (ns/q)", "veb (ns/q)", "speedup", "log₃₂(N)", "hits ok"]
rows    = []
for x in r:
    n_str = f"{x['N']//1000000}M" if x['N'] >= 1000000 else f"{x['N']//1000}K"
    rows.append([
        n_str,
        str(x["h"]),
        f"{x['bst_ns']:.2f}",
        f"{x['veb_ns']:.2f}",
        f"{x['speedup']:.2f}x",
        f"{x['log32N']:.2f}",
        "si" if x["ok"] else "ERROR"
    ])

table = ax.table(
    cellText=rows,
    colLabels=headers,
    cellLoc="center",
    loc="center"
)
table.auto_set_font_size(False)
table.set_fontsize(10)
table.scale(1.2, 1.8)

for (row, col), cell in table.get_celld().items():
    if row == 0:
        cell.set_facecolor(NEGRO)
        cell.set_text_props(color="white", fontweight="bold")
    elif row % 2 == 0:
        cell.set_facecolor("#E5E7EB")
    else:
        cell.set_facecolor("white")
    if col == 4 and row > 0:
        val = float(rows[row-1][4].replace("x",""))
        cell.set_facecolor("#DCFCE7" if val >= 1.5 else "#FEE2E2" if val < 1 else "#FEF9C3")

ax.set_title(f"Resultados — {hw}  |  Q={Q:,}  T={T}", fontsize=12, pad=20)
plt.tight_layout()
plt.savefig("graficos/07_tabla.png", dpi=150, bbox_inches="tight")
plt.close()


# ─── 8. resumen en una sola figura (dashboard) ───────────────────────────────
fig = plt.figure(figsize=(16, 10))
fig.suptitle(f"Cache-Oblivious Static Tree vs BST — {hw}", fontsize=14, fontweight="bold")

gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

ax1 = fig.add_subplot(gs[0, 0:2])
ax1.plot(ns_m, bst, marker="o", color=ROJO,  linewidth=2, markersize=6, label="BST")
ax1.plot(ns_m, veb, marker="s", color=AZUL,  linewidth=2, markersize=6, label="vEB")
ax1.axvline(x=2, color=GRIS, linestyle=":", linewidth=1.2)
ax1.set_title("Tiempo por query (ns)")
ax1.set_xlabel("N"); ax1.set_ylabel("ns/q"); ax1.legend(fontsize=9)
ax1.set_xticks(ns_m)
ax1.set_xticklabels([f"{x:.0f}M" if x >= 1 else f"{x*1000:.0f}K" for x in ns_m], fontsize=8)

ax2 = fig.add_subplot(gs[0, 2])
ax2.plot(ns_m, speed, marker="D", color=VERDE, linewidth=2, markersize=6)
ax2.axhline(y=1.0, color=GRIS, linestyle="--", linewidth=1.2)
ax2.fill_between(ns_m, 1, speed, where=[s>1 for s in speed], alpha=0.2, color=VERDE)
ax2.fill_between(ns_m, speed, 1, where=[s<1 for s in speed], alpha=0.2, color=ROJO)
ax2.set_title("Speedup")
ax2.set_xlabel("N"); ax2.set_ylabel("BST/vEB")
ax2.set_xticks(ns_m)
ax2.set_xticklabels([f"{x:.0f}M" if x >= 1 else f"{x*1000:.0f}K" for x in ns_m], fontsize=7, rotation=30)

ax3 = fig.add_subplot(gs[1, 0])
ax3.loglog(ns, bst, marker="o", color=ROJO, linewidth=2, markersize=5, label="BST")
ax3.loglog(ns, veb, marker="s", color=AZUL, linewidth=2, markersize=5, label="vEB")
ax3.set_title("Log-log")
ax3.set_xlabel("N"); ax3.set_ylabel("ns/q"); ax3.legend(fontsize=8)

ax4 = fig.add_subplot(gs[1, 1])
x     = np.arange(len(ns))
ancho = 0.35
ax4.bar(x - ancho/2, bst, ancho, color=ROJO, alpha=0.8, label="BST")
ax4.bar(x + ancho/2, veb, ancho, color=AZUL, alpha=0.8, label="vEB")
ax4.set_title("Barras comparativas")
ax4.set_xticks(x)
ax4.set_xticklabels([f"{n//1000000}M" if n>=1000000 else f"{n//1000}K" for n in ns], fontsize=7)
ax4.set_ylabel("ns/q"); ax4.legend(fontsize=8)

ax5 = fig.add_subplot(gs[1, 2])
ax5.plot(ns_m, bst_norm, marker="o", color=ROJO, linewidth=2, markersize=5, label="BST")
ax5.plot(ns_m, veb_norm, marker="s", color=AZUL, linewidth=2, markersize=5, label="vEB")
ax5.set_title("Crecimiento relativo")
ax5.set_xlabel("N"); ax5.set_ylabel("factor (base=N=500K)"); ax5.legend(fontsize=8)
ax5.set_xticks(ns_m)
ax5.set_xticklabels([f"{x:.0f}M" if x >= 1 else f"{x*1000:.0f}K" for x in ns_m], fontsize=7, rotation=30)

plt.savefig("graficos/08_dashboard.png", dpi=150, bbox_inches="tight")
plt.close()

print("graficos generados en graficos/")
print("  01_tiempo_bst_vs_veb.png")
print("  02_speedup.png")
print("  03_loglog.png")
print("  04_barras.png")
print("  05_crecimiento_relativo.png")
print("  06_speedup_vs_teoria.png")
print("  07_tabla.png")
print("  08_dashboard.png")