"""Data graf jaringan jalan nyata (OpenStreetMap) dan profil gerai servis laptop (Google Maps + WhatsApp)."""
import json, math, os

_DIR = os.path.dirname(os.path.abspath(__file__))
KECEPATAN_KMH = {"s": 30.0, "t": 25.0, "u": 20.0}  # asumsi pemodelan: secondary, tertiary, unclassified
KORIDOR_PADAT = ("Jenderal Achmad Yani", "RE. Martadinata", "Surya Kencana", "Insinyur Haji Juanda")
_STUB = {14499142353}  # simpul buntu (stub) yang dibuang

def haversine_m(a, b):
    r = 6371000.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(x))

def _singkat(nama):
    return (nama.replace("Jalan Jenderal Achmad Yani", "Jl. Jenderal A. Yani")
                .replace("Jalan Insinyur Haji Juanda", "Jl. Ir. H. Juanda")
                .replace("Jalan Panglima Besar Sudirman", "Jl. Jend. Sudirman")
                .replace("Jalan ", "Jl. "))

def muat_graf():
    raw = json.load(open(os.path.join(_DIR, "data", "osm_graph_raw.json"), encoding="utf-8"))
    sp = raw["special"]
    osm_nodes = {n[0]: n for n in raw["nodes"] if n[0] not in _STUB}
    urut_khusus = [sp["UMMI"], sp["ISC"], sp["RNY"], sp["SVC"]]
    lain = sorted([i for i in osm_nodes if i not in urut_khusus], key=lambda i: (osm_nodes[i][2], osm_nodes[i][1]))
    kode = {osm: "N%02d" % (k + 1) for k, osm in enumerate(urut_khusus + lain)}
    nama_khusus = {
        sp["UMMI"]: "Kampus UMMI (Jl. R. Syamsudin, S.H.)",
        sp["ISC"]: "Shopping Center Jl. A. Yani No.92 (ISC COM, Multitech)",
        sp["RNY"]: "RNY Computer (Jl. A. Yani No.216/232)",
        sp["SVC"]: "Akses Service Komputer dan Laptop (Jl. Otto Iskandardinata)",
    }
    NODES = {}
    for osm, (_, lat, lon, ns) in osm_nodes.items():
        if osm in nama_khusus:
            nama = nama_khusus[osm]
        else:
            nm = [_singkat(x.strip()) for x in ns.split("/") if x.strip()]
            nm = list(dict.fromkeys(nm))[:2]
            nama = ("Simpang " + " - ".join(nm)) if len(nm) == 2 else (nm[0] if nm else "Simpang jalan tanpa nama (OSM)")
            if len(nm) == 1:
                nama = "Simpang " + nm[0]
        NODES[kode[osm]] = {"osm": osm, "nama": nama, "lat": lat, "lon": lon}
    EDGES = []
    for f, t, d, nm, hw, ow in raw["edges"]:
        if f in _STUB or t in _STUB:
            continue
        v = KECEPATAN_KMH[hw]
        koridor = any(k in nm for k in KORIDOR_PADAT)
        # jarak ruas dibulatkan ke meter pada sumber (OSM/OSRM); batas bawah = jarak garis lurus agar heuristik tetap konsisten
        hav = haversine_m((NODES[kode[f]]["lat"], NODES[kode[f]]["lon"]), (NODES[kode[t]]["lat"], NODES[kode[t]]["lon"]))
        EDGES.append({"f": kode[f], "t": kode[t], "jalan": _singkat(nm), "jarak_m": max(float(d), round(hav, 2)), "kec_kmh": v,
                      "satu_arah": bool(ow), "koridor_padat": koridor})
    return NODES, EDGES, {"UMMI": kode[sp["UMMI"]], "ISC_MULTITECH": kode[sp["ISC"]],
                          "RNY": kode[sp["RNY"]], "SVC": kode[sp["SVC"]]}

NODES, EDGES, SIMPUL = muat_graf()

def bangun_graf(faktor_hujan=1.0, faktor_padat=1.0, ruas_ditutup=()):
    """Adjacency list berarah dengan bobot waktu tempuh (menit) hasil aturan reasoning."""
    g = {n: [] for n in NODES}
    for e in EDGES:
        if any(k in e["jalan"] for k in ruas_ditutup):
            continue
        alfa = faktor_hujan * (faktor_padat if e["koridor_padat"] else 1.0)
        menit = e["jarak_m"] / 1000.0 / e["kec_kmh"] * 60.0 * alfa
        g[e["f"]].append({"to": e["t"], "jalan": e["jalan"], "jarak_m": e["jarak_m"], "menit": menit, "alfa": alfa})
    return g

V_MAKS_KMH = max(KECEPATAN_KMH.values())

# Profil gerai. Jam buka: Google Maps (16 Des 2026). Tarif/stok/layanan: balasan WhatsApp gerai (Des 2026).
# biaya_min dalam rupiah: batas bawah estimasi per kategori. terima_ic: Ya | Cek_saja | Tidak.
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
def _jam(semua=None, **kw):
    return semua
GERAI = {
    "ISC COM": {
        "simpul": SIMPUL["ISC_MULTITECH"], "stok": "Sebagian", "terima_ic": "Cek_saja", "servis_minggu": "Ya",
        "biaya_min": {"Software_OS": 100000, "Ganti_Komponen": 250000, "Hardware_Berat": 150000},
        "jam": {"Senin": (10, 15), "Selasa": (10, 15), "Rabu": (10, 15), "Kamis": (10, 15), "Jumat": (13, 16), "Sabtu": (10, 16), "Minggu": (10, 15)},
    },
    "Multitech Computer": {
        "simpul": SIMPUL["ISC_MULTITECH"], "stok": "Sebagian", "terima_ic": "Ya", "servis_minggu": "Konfirmasi",
        "biaya_min": {"Software_OS": 80000, "Ganti_Komponen": 100000, "Hardware_Berat": 50000},
        "jam": {h: (9, 20) for h in HARI},
    },
    "RNY Computer": {
        "simpul": SIMPUL["RNY"], "stok": "Biasanya_Ready", "terima_ic": "Tidak", "servis_minggu": "Terbatas",
        "biaya_min": {"Software_OS": 100000, "Ganti_Komponen": 150000, "Hardware_Berat": None},
        "jam": {**{h: (8.5, 19) for h in HARI[:6]}, "Minggu": (10, 17)},
    },
    "Service Komputer dan Laptop": {
        "simpul": SIMPUL["SVC"], "stok": "Sebagian", "terima_ic": "Cek_saja", "servis_minggu": "Ya",
        "biaya_min": {"Software_OS": 75000, "Ganti_Komponen": 125000, "Hardware_Berat": 50000},
        "jam": {**{h: (8, 17) for h in HARI[:6]}, "Minggu": (9, 17)},
    },
}
