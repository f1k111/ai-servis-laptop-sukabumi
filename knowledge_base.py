"""Basis pengetahuan dan mesin inferensi forward chaining (ditulis sendiri, tanpa library sistem pakar)."""
from graph_data import GERAI, HARI

MARGIN_TIBA_JAM = 0.5          # asumsi: pengguna tiba paling lambat 30 menit setelah keputusan
FAKTOR_HUJAN = 1.3             # asumsi pemodelan: kecepatan turun pada semua ruas saat hujan deras
FAKTOR_PADAT = 1.6             # asumsi pemodelan: waktu tempuh naik pada koridor padat saat jam sibuk

GEJALA_HARDWARE = {"mati_total", "ic_power_terbakar", "layar_blank"}
GEJALA_KOMPONEN = {"ssd_tidak_terbaca", "baterai_bengkak", "keyboard_rusak"}
GEJALA_SOFTWARE = {"blue_screen", "lambat_virus", "instal_ulang"}


def _buka(g, hari, jam):
    b, t = GERAI[g]["jam"][hari]
    return b <= jam and jam + MARGIN_TIBA_JAM <= t


class Aturan:
    def __init__(self, kode, jika, maka, sumber, cond, act):
        self.kode, self.jika, self.maka, self.sumber, self.cond, self.act = kode, jika, maka, sumber, cond, act


def _buat_aturan():
    A = []
    def add(*a): A.append(Aturan(*a))
    add("R01", "gejala = mati_total / ic_power_terbakar / layar_blank", "kategori_servis = Hardware_Berat",
        "Pengelompokan oleh penyusun berdasarkan layanan gerai (WhatsApp); pendekatan diagnosis laptop berbasis aturan (Marsandi et al., 2024)",
        lambda m: m.get("gejala") in GEJALA_HARDWARE and "kategori_servis" not in m,
        lambda m: m.update(kategori_servis="Hardware_Berat"))
    add("R02", "gejala = ssd_tidak_terbaca / baterai_bengkak / keyboard_rusak", "kategori_servis = Ganti_Komponen",
        "Pengelompokan oleh penyusun berdasarkan layanan gerai (WhatsApp); pendekatan diagnosis laptop berbasis aturan (Marsandi et al., 2024)",
        lambda m: m.get("gejala") in GEJALA_KOMPONEN and "kategori_servis" not in m,
        lambda m: m.update(kategori_servis="Ganti_Komponen"))
    add("R03", "gejala = blue_screen / lambat_virus / instal_ulang", "kategori_servis = Software_OS",
        "Pengelompokan oleh penyusun berdasarkan layanan gerai (WhatsApp); pendekatan diagnosis laptop berbasis aturan (Marsandi et al., 2024)",
        lambda m: m.get("gejala") in GEJALA_SOFTWARE and "kategori_servis" not in m,
        lambda m: m.update(kategori_servis="Software_OS"))
    add("R04", "kategori_servis = Hardware_Berat", "wajib_terima_ic = Ya",
        "WhatsApp gerai: hanya Multitech yang menyatakan menerima perbaikan IC/motherboard",
        lambda m: m.get("kategori_servis") == "Hardware_Berat" and "wajib_terima_ic" not in m,
        lambda m: m.update(wajib_terima_ic=True))
    add("R05", "kategori_servis = Ganti_Komponen DAN butuh_cepat = Ya", "wajib_stok_siap = Ya",
        "WhatsApp gerai: stok suku cadang berbeda antargerai; hanya RNY menyatakan biasanya ready",
        lambda m: m.get("kategori_servis") == "Ganti_Komponen" and m.get("butuh_cepat") is True and "wajib_stok_siap" not in m,
        lambda m: m.update(wajib_stok_siap=True))
    add("R06", "hari = Minggu", "wajib_servis_minggu = Ya",
        "WhatsApp gerai RNY: servis hari Minggu tidak sepenuhnya diterima",
        lambda m: m.get("hari") == "Minggu" and "wajib_servis_minggu" not in m,
        lambda m: m.update(wajib_servis_minggu=True))
    add("R07", "lalu_lintas = Jam_Sibuk", "faktor_padat = 1,6 pada koridor padat",
        "Nilai faktor adalah asumsi pemodelan; gagasan faktor kondisi jalan mengacu pada Wang et al. (2022) dan Zhao et al. (2024)",
        lambda m: m.get("lalu_lintas") == "Jam_Sibuk" and "faktor_padat" not in m,
        lambda m: m.update(faktor_padat=FAKTOR_PADAT))
    add("R08", "cuaca = Hujan_Deras", "faktor_hujan = 1,3 pada semua ruas",
        "Nilai faktor adalah asumsi pemodelan; gagasan faktor kondisi jalan mengacu pada Wang et al. (2022) dan Zhao et al. (2024)",
        lambda m: m.get("cuaca") == "Hujan_Deras" and "faktor_hujan" not in m,
        lambda m: m.update(faktor_hujan=FAKTOR_HUJAN))
    add("R09", "cuaca = Cerah DAN lalu_lintas = Normal", "faktor_hujan = 1,0 dan faktor_padat = 1,0",
        "Kondisi dasar graf (waktu tempuh normal)",
        lambda m: m.get("cuaca") == "Cerah" and m.get("lalu_lintas") == "Normal" and "faktor_padat" not in m and "faktor_hujan" not in m,
        lambda m: m.update(faktor_hujan=1.0, faktor_padat=1.0))
    add("R10", "ruas_ditutup tidak kosong", "ruas yang ditutup dihapus dari graf",
        "Contoh aturan penutupan ruas pada template; kondisi diberikan pengguna",
        lambda m: bool(m.get("ruas_ditutup")) and "ruas_hapus" not in m,
        lambda m: m.update(ruas_hapus=tuple(m["ruas_ditutup"])))
    add("R11", "kategori_servis terisi", "kandidat_gerai = semua gerai yang tarif kategorinya tersedia",
        "Google Maps dan WhatsApp gerai (data gerai)",
        lambda m: "kategori_servis" in m and "kandidat" not in m,
        lambda m: m.update(kandidat=[g for g in GERAI], dicoret={}))
    def _coret(m, g, alasan):
        m["kandidat"].remove(g); m["dicoret"][g] = alasan
    def r12(m):
        for g in list(m["kandidat"]):
            if not _buka(g, m["hari"], m["jam"]):
                _coret(m, g, "tutup pada saat tiba (%s, %.2f)" % (m["hari"], m["jam"]))
        m["f_buka"] = True
    add("R12", "jam + 30 menit di luar jam buka gerai pada hari tersebut", "gerai dicoret dari kandidat",
        "Google Maps (jam buka, 16 Des 2026); margin tiba 30 menit adalah asumsi",
        lambda m: "kandidat" in m and "f_buka" not in m, r12)
    def r13(m):
        k = m["kategori_servis"]
        for g in list(m["kandidat"]):
            b = GERAI[g]["biaya_min"][k]
            if b is None:
                _coret(m, g, "tidak melayani kategori ini")
            elif b > m["anggaran"]:
                _coret(m, g, "biaya minimum Rp%s melebihi anggaran" % format(b, ",").replace(",", "."))
        m["f_anggaran"] = True
    add("R13", "biaya minimum kategori pada gerai > anggaran (atau gerai tidak melayani kategori)", "gerai dicoret dari kandidat",
        "WhatsApp gerai (estimasi biaya jasa, batas bawah)",
        lambda m: "kandidat" in m and "f_anggaran" not in m, r13)
    def r14(m):
        for g in list(m["kandidat"]):
            if GERAI[g]["terima_ic"] != "Ya":
                _coret(m, g, "tidak menyatakan menerima perbaikan IC/motherboard")
        m["f_ic"] = True
    add("R14", "wajib_terima_ic = Ya DAN gerai tidak menerima perbaikan IC", "gerai dicoret dari kandidat",
        "WhatsApp gerai (Multitech menerima; RNY tidak menerima; ISC COM dan Service Komputer hanya menyebut pengecekan)",
        lambda m: "kandidat" in m and m.get("wajib_terima_ic") and "f_ic" not in m, r14)
    def r15(m):
        for g in list(m["kandidat"]):
            if GERAI[g]["stok"] != "Biasanya_Ready":
                _coret(m, g, "stok suku cadang hanya sebagian")
        m["f_stok"] = True
    add("R15", "wajib_stok_siap = Ya DAN stok gerai bukan Biasanya_Ready", "gerai dicoret dari kandidat",
        "WhatsApp gerai (stok suku cadang)",
        lambda m: "kandidat" in m and m.get("wajib_stok_siap") and "f_stok" not in m, r15)
    def r16(m):
        for g in list(m["kandidat"]):
            if GERAI[g]["servis_minggu"] == "Terbatas":
                _coret(m, g, "servis hari Minggu terbatas")
        m["f_minggu"] = True
    add("R16", "wajib_servis_minggu = Ya DAN servis Minggu gerai = Terbatas", "gerai dicoret dari kandidat",
        "WhatsApp gerai RNY", lambda m: "kandidat" in m and m.get("wajib_servis_minggu") and "f_minggu" not in m, r16)
    def r17(m):
        # cadangan: kasus Hardware_Berat tanpa gerai yang menerima IC -> gerai yang hanya melayani pengecekan awal
        k = m["kategori_servis"]; m["f_cadangan"] = True
        if m.get("kandidat"): return
        cad = []
        for g, p in GERAI.items():
            if p["terima_ic"] == "Cek_saja" and _buka(g, m["hari"], m["jam"]) and (p["biaya_min"][k] or 10**12) <= m["anggaran"]:
                cad.append(g)
        if cad:
            m["kandidat"] = cad; m["mode_cadangan"] = True
    add("R17", "kategori_servis = Hardware_Berat DAN kandidat kosong", "kandidat = gerai yang melayani pengecekan awal (buka dan sesuai anggaran)",
        "Penyusun (rekomendasi diagnosis awal); WhatsApp gerai (ISC COM dan Service Komputer menyebut cek hardware)",
        lambda m: m.get("kategori_servis") == "Hardware_Berat" and "f_ic" in m and "f_buka" in m and "f_anggaran" in m and "f_cadangan" not in m and not m["kandidat"], r17)
    def r18(m):
        m["tujuan"] = sorted({GERAI[g]["simpul"] for g in m["kandidat"]}); m["status"] = "ADA_REKOMENDASI"
    add("R18", "kandidat tidak kosong", "tujuan pencarian = simpul gerai kandidat",
        "Penyusun (integrasi reasoning dan searching)",
        lambda m: m.get("f_buka") and m.get("f_anggaran") and "tujuan" not in m and "status" not in m and m.get("kandidat") and
                  all(k in m for k in (["f_ic"] if m.get("wajib_terima_ic") else []) + (["f_stok"] if m.get("wajib_stok_siap") else []) + (["f_minggu"] if m.get("wajib_servis_minggu") else []))
                  , r18)
    def r19(m):
        m["tujuan"] = []; m["status"] = "TIDAK_ADA_GERAI"
    add("R19", "kandidat kosong setelah seluruh aturan penyaring dan cadangan", "status = TIDAK_ADA_GERAI (disarankan menunda ke jam/hari berikutnya)",
        "Penyusun (penanganan kasus tanpa solusi)",
        lambda m: m.get("f_buka") and m.get("f_anggaran") and "status" not in m and not m.get("kandidat") and
                  all(k in m for k in (["f_ic"] if m.get("wajib_terima_ic") else []) + (["f_stok"] if m.get("wajib_stok_siap") else []) + (["f_minggu"] if m.get("wajib_servis_minggu") else []))
                  and ("f_cadangan" in m or m.get("kategori_servis") != "Hardware_Berat"), r19)
    def r20(m):
        m["catatan"] = [g for g in m["kandidat"] if GERAI[g]["servis_minggu"] == "Konfirmasi"]
    add("R20", "hari = Minggu DAN gerai kandidat berstatus servis Minggu 'Konfirmasi'", "catatan: hubungi gerai lebih dulu",
        "WhatsApp gerai Multitech (jam operasional Minggu perlu konfirmasi)",
        lambda m: m.get("hari") == "Minggu" and "tujuan" in m and "catatan" not in m and any(GERAI[g]["servis_minggu"] == "Konfirmasi" for g in m["kandidat"]), r20)
    return A


class ForwardChainingEngine:
    """Siklus: periksa semua aturan sesuai urutan; picu yang syaratnya terpenuhi; ulangi sampai tidak ada fakta baru."""
    def __init__(self):
        self.aturan = _buat_aturan()

    def infer(self, fakta):
        m = dict(fakta)
        picu = []
        berubah = True
        while berubah:
            berubah = False
            for a in self.aturan:
                if a.kode not in picu and a.cond(m):
                    a.act(m)
                    picu.append(a.kode)
                    berubah = True
        m.setdefault("faktor_hujan", 1.0)
        m.setdefault("faktor_padat", 1.0)
        m.setdefault("ruas_hapus", ())
        m.setdefault("tujuan", [])
        m.setdefault("status", "TIDAK_ADA_GERAI")
        m["aturan_terpicu"] = picu
        return m
