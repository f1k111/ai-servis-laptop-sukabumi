"""Pengujian reasoning: ekspektasi diturunkan MANUAL dari data gerai (graph_data.GERAI) sebelum program dijalankan."""
import json
from knowledge_base import ForwardChainingEngine

DASAR = dict(butuh_cepat=False, cuaca="Cerah", lalu_lintas="Normal", ruas_ditutup=[])
KASUS = [  # (kode, deskripsi, fakta, kandidat_harapan, tujuan_harapan, status_harapan)
 ("K1", "Mati total, Senin 10.00, anggaran 300 rb", dict(gejala="mati_total", hari="Senin", jam=10.0, anggaran=300000), {"Multitech Computer"}, ["N02"], "ADA_REKOMENDASI"),
 ("K2", "Mati total, anggaran 40 rb (di bawah biaya minimum)", dict(gejala="mati_total", hari="Senin", jam=10.0, anggaran=40000), set(), [], "TIDAK_ADA_GERAI"),
 ("K3", "Mati total, Senin 19.48 (lewat jam tutup dengan margin)", dict(gejala="mati_total", hari="Senin", jam=19.8, anggaran=300000), set(), [], "TIDAK_ADA_GERAI"),
 ("K4", "Instal ulang, Minggu 10.30, anggaran 200 rb", dict(gejala="instal_ulang", hari="Minggu", jam=10.5, anggaran=200000), {"ISC COM", "Multitech Computer", "Service Komputer dan Laptop"}, ["N02", "N04"], "ADA_REKOMENDASI"),
 ("K5", "Keyboard rusak mendesak, Jumat 14.00, anggaran 400 rb", dict(gejala="keyboard_rusak", hari="Jumat", jam=14.0, anggaran=400000, butuh_cepat=True), {"RNY Computer"}, ["N03"], "ADA_REKOMENDASI"),
 ("K6", "SSD tidak terbaca, Jumat 10.00, anggaran 130 rb", dict(gejala="ssd_tidak_terbaca", hari="Jumat", jam=10.0, anggaran=130000), {"Multitech Computer", "Service Komputer dan Laptop"}, ["N02", "N04"], "ADA_REKOMENDASI"),
 ("K7", "Blue screen, Sabtu 15.48, anggaran 90 rb", dict(gejala="blue_screen", hari="Sabtu", jam=15.8, anggaran=90000), {"Multitech Computer", "Service Komputer dan Laptop"}, ["N02", "N04"], "ADA_REKOMENDASI"),
 ("K8", "Layar blank mendesak, Rabu 12.00, anggaran 100 rb", dict(gejala="layar_blank", hari="Rabu", jam=12.0, anggaran=100000, butuh_cepat=True), {"Multitech Computer"}, ["N02"], "ADA_REKOMENDASI"),
 ("K9", "Keyboard rusak mendesak, Minggu 11.00, anggaran 400 rb", dict(gejala="keyboard_rusak", hari="Minggu", jam=11.0, anggaran=400000, butuh_cepat=True), set(), [], "TIDAK_ADA_GERAI"),
 ("K10", "Mati total, Senin 08.00 (Multitech belum buka, hanya gerai pengecekan awal yang buka)", dict(gejala="mati_total", hari="Senin", jam=8.0, anggaran=300000), {"Service Komputer dan Laptop"}, ["N04"], "ADA_REKOMENDASI"),
]

def jalankan():
    mesin = ForwardChainingEngine(); hasil = []; gagal = 0
    for kode, desk, f, kand, tuj, st in KASUS:
        r = mesin.infer({**DASAR, **f})
        ok = set(r.get("kandidat", [])) == kand and r["tujuan"] == tuj and r["status"] == st
        gagal += (not ok)
        hasil.append({"kode": kode, "deskripsi": desk, "kategori": r.get("kategori_servis"), "aturan": r["aturan_terpicu"],
                      "kandidat": sorted(r.get("kandidat", [])), "tujuan": r["tujuan"], "status": r["status"],
                      "harapan_kandidat": sorted(kand), "harapan_tujuan": tuj, "harapan_status": st, "lulus": ok,
                      "dicoret": r.get("dicoret", {}), "catatan": r.get("catatan", [])})
        print(f"{kode} {'LULUS' if ok else 'GAGAL'} | {desk} | aturan: {','.join(r['aturan_terpicu'])} | kandidat: {sorted(r.get('kandidat', []))} | {r['status']}")
    json.dump(hasil, open("data/hasil_reasoning.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nTotal {len(KASUS)} kasus, gagal {gagal}")
    return gagal

if __name__ == "__main__":
    raise SystemExit(jalankan())
