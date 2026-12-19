import json, inspect, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from graph_data import NODES, EDGES, SIMPUL
import search_algorithms, knowledge_base
OUT = "../../04_LAPORAN/gambar/"
plt.rcParams["font.family"] = "DejaVu Sans"

def kotak(ax, x, y, w, h, t, fc="#e7eefa", ec="#3b5b92", fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.3))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, wrap=True)
def panah(ax, a, b, t=None):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, lw=1.3, color="#444"))
    if t: ax.text((a[0] + b[0]) / 2 + 0.05, (a[1] + b[1]) / 2, t, fontsize=8, color="#444")

# Gambar 1: tahapan pengerjaan
fig, ax = plt.subplots(figsize=(7.2, 6.4)); ax.set_xlim(0, 6); ax.set_ylim(0, 9.4); ax.axis("off")
T = ["1. Identifikasi masalah\ndan studi literatur", "2. Pengumpulan data\n(Google Maps, OSM/OSRM, WhatsApp gerai)", "3. Formulasi masalah pencarian,\nrepresentasi graf, basis pengetahuan",
     "4. Implementasi forward chaining,\nBFS, UCS, dan A* (Python)", "5. Pengujian reasoning dan searching,\npengukuran kinerja", "6. Analisis hasil dan penarikan kesimpulan"]
for i, t in enumerate(T):
    y = 8.2 - i * 1.55
    kotak(ax, 0.6, y, 4.8, 0.95, t, fc="#e7eefa" if i % 2 == 0 else "#e6f4ea", ec="#3b5b92" if i % 2 == 0 else "#2b8a3e", fs=10)
    if i < 5: panah(ax, (3, y), (3, y - 0.6))
fig.savefig(OUT + "gambar1.png", dpi=200, bbox_inches="tight"); plt.close()

# Gambar 2: graf
fig, ax = plt.subplots(figsize=(7.6, 6.6))
for e in EDGES:
    a, b = NODES[e["f"]], NODES[e["t"]]
    if e["satu_arah"]:
        ax.add_patch(FancyArrowPatch((a["lon"], a["lat"]), (b["lon"], b["lat"]), arrowstyle="-|>", mutation_scale=8, lw=0.9, color="#7a8aa6", shrinkA=3, shrinkB=3))
    else:
        ax.plot([a["lon"], b["lon"]], [a["lat"], b["lat"]], color="#a9b4c8", lw=1.1)
sp = {SIMPUL["UMMI"]: ("#1c7ed6", "UMMI"), SIMPUL["ISC_MULTITECH"]: ("#2b8a3e", ""), SIMPUL["RNY"]: ("#2b8a3e", ""), SIMPUL["SVC"]: ("#2b8a3e", "")}
for k, n in NODES.items():
    c = sp.get(k, ("#868e96", ""))[0]
    ax.scatter(n["lon"], n["lat"], s=90 if k in sp else 45, color=c, zorder=3, edgecolor="white", lw=0.6)
    ax.annotate(k.replace("N", ""), (n["lon"], n["lat"]), fontsize=6.5, ha="center", va="center", color="white" if k in sp else "white", zorder=4)
ket = {SIMPUL["UMMI"]: "N01 Kampus UMMI", SIMPUL["ISC_MULTITECH"]: "N02 ISC COM dan Multitech", SIMPUL["RNY"]: "N03 RNY Computer", SIMPUL["SVC"]: "N04 Service Komputer\ndan Laptop"}
for k, t in ket.items():
    n = NODES[k]; ax.annotate(t, (n["lon"], n["lat"]), xytext=(6, 9), textcoords="offset points", fontsize=8, fontweight="bold", color="#1b4d2b" if k != "N01" else "#0b4a85")
ax.ticklabel_format(useOffset=False); ax.tick_params(labelsize=7); ax.set_xlabel("Bujur"); ax.set_ylabel("Lintang"); ax.set_aspect(1); ax.grid(alpha=0.2)
ax.plot([], [], color="#a9b4c8", label="Ruas dua arah"); ax.plot([], [], color="#7a8aa6", marker=">", ms=4, label="Ruas satu arah")
ax.legend(loc="lower left", fontsize=8); fig.savefig(OUT + "gambar2.png", dpi=200, bbox_inches="tight"); plt.close()

# Gambar 3: alur integrasi
fig, ax = plt.subplots(figsize=(7.4, 6.2)); ax.set_xlim(0, 7.4); ax.set_ylim(0, 6.6); ax.axis("off")
kotak(ax, 0.2, 5.4, 7.0, 0.9, "MASUKAN PENGGUNA\ngejala laptop, hari, jam, anggaran, butuh cepat, cuaca, lalu lintas, ruas ditutup", fc="#fff4e6", ec="#e8590c", fs=9)
kotak(ax, 0.2, 3.5, 3.3, 1.45, "REASONING (forward chaining)\nR01-R03: kategori servis\nR04-R06: syarat wajib\nR07-R10: bobot dan penutupan ruas", fc="#e7eefa", fs=8.5)
kotak(ax, 3.9, 3.5, 3.3, 1.45, "Penyaringan gerai\nR11-R17: jam buka, anggaran,\nIC, stok, servis Minggu\nR18-R20: tujuan atau tidak ada gerai", fc="#e7eefa", fs=8.5)
kotak(ax, 0.2, 1.65, 3.3, 1.2, "Graf berbobot (OSM)\nbobot = waktu tempuh x faktor\nruas ditutup dihapus", fc="#e6f4ea", ec="#2b8a3e", fs=8.5)
kotak(ax, 3.9, 1.65, 3.3, 1.2, "SEARCHING dari N01 (UMMI)\nBFS, UCS, A* menuju\nsimpul gerai kandidat", fc="#e6f4ea", ec="#2b8a3e", fs=8.5)
kotak(ax, 0.2, 0.1, 7.0, 0.95, "KELUARAN: gerai rekomendasi, rute, jarak, waktu tempuh,\nsimpul diekspansi, waktu eksekusi", fc="#fff4e6", ec="#e8590c", fs=9)
panah(ax, (1.85, 5.4), (1.85, 4.95)); panah(ax, (3.5, 4.22), (3.9, 4.22)); panah(ax, (5.55, 3.5), (5.55, 2.85), "tujuan")
panah(ax, (1.85, 3.5), (1.85, 2.85), "bobot"); panah(ax, (3.5, 2.25), (3.9, 2.25)); panah(ax, (5.55, 1.65), (5.55, 1.05))
fig.savefig(OUT + "gambar3.png", dpi=200, bbox_inches="tight"); plt.close()

# Gambar 7: perbandingan kinerja
H = json.load(open("data/hasil_searching.json"))
sk = list(H); import numpy as np
alg = ["BFS", "UCS", "A*"]; col = {"BFS": "#868e96", "UCS": "#1c7ed6", "A*": "#d6336c"}
fig, axs = plt.subplots(1, 2, figsize=(8.2, 3.6))
for j, (kunci, jud, sat) in enumerate((("diekspansi", "Simpul diekspansi", "simpul"), ("waktu_ms", "Waktu eksekusi rata-rata", "ms"))):
    for i, a in enumerate(alg):
        v = [next(r[kunci] for r in H[s]["hasil"] if r["algoritma"] == a) for s in sk]
        b = axs[j].bar(np.arange(len(sk)) + (i - 1) * 0.26, v, 0.26, label=a, color=col[a])
        axs[j].bar_label(b, fmt="%g", fontsize=6.5, padding=1)
    axs[j].set_xticks(range(len(sk))); axs[j].set_xticklabels(sk); axs[j].set_title(jud, fontsize=10); axs[j].set_ylabel(sat); axs[j].spines[["top", "right"]].set_visible(False)
axs[0].legend(fontsize=8); fig.tight_layout(); fig.savefig(OUT + "gambar7.png", dpi=200); plt.close()

# Gambar 4 dan 5: potongan kode
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import ImageFormatter
def kode(fn, nama, baris):
    src = inspect.getsource(fn)
    open(OUT + nama + ".txt", "w").write(src)
    with open(OUT + nama + ".png", "wb") as f:
        f.write(highlight(src, PythonLexer(), ImageFormatter(font_size=17, line_numbers=True, style="friendly", image_pad=14, line_number_bg="#f0f0f0")))
kode(search_algorithms.astar, "gambar4", 0)
