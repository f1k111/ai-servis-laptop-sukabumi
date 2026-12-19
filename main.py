"""Program utama: forward chaining menentukan tujuan dan bobot graf, lalu BFS, UCS, A* mencari rute dari Kampus UMMI."""
import json, sys
from graph_data import NODES, SIMPUL, bangun_graf, GERAI
from knowledge_base import ForwardChainingEngine
from search_algorithms import bfs, ucs, astar, jalankan

SKENARIO = {
    "S1": ("Laptop mati total, Senin 10.00, cerah, lalu lintas normal, anggaran Rp300.000",
           dict(gejala="mati_total", hari="Senin", jam=10.0, anggaran=300000, butuh_cepat=False, cuaca="Cerah", lalu_lintas="Normal", ruas_ditutup=[])),
    "S2": ("Instal ulang, Selasa 14.00, jam sibuk, anggaran Rp90.000",
           dict(gejala="instal_ulang", hari="Selasa", jam=14.0, anggaran=90000, butuh_cepat=False, cuaca="Cerah", lalu_lintas="Jam_Sibuk", ruas_ditutup=[])),
    "S3": ("Keyboard rusak mendesak, Sabtu 11.00, hujan deras dan jam sibuk, anggaran Rp400.000",
           dict(gejala="keyboard_rusak", hari="Sabtu", jam=11.0, anggaran=400000, butuh_cepat=True, cuaca="Hujan_Deras", lalu_lintas="Jam_Sibuk", ruas_ditutup=[])),
    "S4": ("Instal ulang, Rabu 10.30, cerah, Jl. Ir. H. Juanda ditutup, anggaran Rp150.000",
           dict(gejala="instal_ulang", hari="Rabu", jam=10.5, anggaran=150000, butuh_cepat=False, cuaca="Cerah", lalu_lintas="Normal", ruas_ditutup=["Ir. H. Juanda"])),
}

def proses(fakta, ulang=500):
    mesin = ForwardChainingEngine()
    inf = mesin.infer(fakta)
    out = {"fakta": fakta, "kandidat": inf.get("kandidat", []), "dicoret": inf.get("dicoret", {}), "tujuan": inf["tujuan"],
           "status": inf["status"], "aturan": inf["aturan_terpicu"], "kategori": inf.get("kategori_servis"),
           "faktor_hujan": inf["faktor_hujan"], "faktor_padat": inf["faktor_padat"], "ruas_hapus": list(inf["ruas_hapus"]),
           "catatan": inf.get("catatan", []), "cadangan": bool(inf.get("mode_cadangan")), "hasil": []}
    if inf["tujuan"]:
        graf = bangun_graf(inf["faktor_hujan"], inf["faktor_padat"], inf["ruas_hapus"])
        for alg in (bfs, ucs, astar):
            r = jalankan(alg, graf, SIMPUL["UMMI"], inf["tujuan"], ulang)
            out["hasil"].append(r)
    return out

def cetak(kode, judul, o):
    print("=" * 96); print(f"{kode}: {judul}"); print("=" * 96)
    print("Kategori servis :", o["kategori"], "| faktor hujan", o["faktor_hujan"], "| faktor padat", o["faktor_padat"], "| ruas ditutup", o["ruas_hapus"])
    print("Aturan terpicu  :", ", ".join(o["aturan"]))
    for g, a in o["dicoret"].items(): print(f"  dicoret {g}: {a}")
    print("Gerai kandidat  :", o["kandidat"], "| tujuan simpul:", o["tujuan"], "| status:", o["status"], "(cadangan)" if o["cadangan"] else "")
    for r in o["hasil"]:
        print(f"  {r['algoritma']:<4} {' > '.join(r['jalur'])} | {r['jarak_m']:.0f} m | {r['menit']:.2f} mnt | diekspansi {r['diekspansi']} | frontier {r['frontier_maks']} | {r['waktu_ms']:.4f} ms")

if __name__ == "__main__":
    semua = {}
    for k, (judul, fakta) in SKENARIO.items():
        o = proses(fakta); cetak(k, judul, o); semua[k] = o
    json.dump(semua, open("data/hasil_searching.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
