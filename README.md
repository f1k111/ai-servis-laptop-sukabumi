# AI Rekomendasi Servis Laptop di Sukabumi

Tugas mata kuliah **Kecerdasan Buatan** (Semester 5).
Sistem ini merekomendasikan gerai servis laptop di Kota Sukabumi sesuai kondisi laptop dan pengguna, lalu mencari rute tercepat dari **Kampus UMMI** ke gerai tersebut.

Sistem terdiri dari dua bagian AI yang ditulis sendiri, tanpa library sistem pakar atau library pencarian:

1. **Reasoning (forward chaining)** menentukan gerai tujuan dan faktor kondisi jalan.
2. **Searching (BFS, UCS, A\*)** mencari rute pada graf jalan nyata dari OpenStreetMap.

## Cara menjalankan

Persyaratan: **Python 3.8 atau lebih baru**. Program utama dan antarmuka web hanya memakai library bawaan Python, jadi tidak perlu `pip install`.

```bash
git clone https://github.com/f1k111/ai-servis-laptop-sukabumi.git
cd ai-servis-laptop-sukabumi
python antarmuka.py
```

Buka **http://127.0.0.1:8000** di browser. Tekan `Ctrl+C` di terminal untuk menghentikan server.
Port bisa diganti dengan `python antarmuka.py 8080`.

### Perintah lain

| Perintah | Fungsi |
|---|---|
| `python antarmuka.py` | Menjalankan antarmuka web |
| `python main.py` | Menjalankan 4 skenario (S1–S4) di terminal dan menulis `data/hasil_searching.json` |
| `python uji_reasoning.py` | Menguji forward chaining terhadap ekspektasi yang diturunkan manual |
| `python uji_searching.py` | Menguji keoptimalan UCS dan A\*, serta konsistensi dan admissibility heuristik |
| `python buat_gambar.py` | Membuat gambar diagram untuk laporan (butuh `pip install matplotlib pygments`) |

## Cara pakai antarmuka web

Isi form **Kondisi laptop dan pengguna**:

- **Gejala laptop**: mati total, IC power terbakar, layar blank, SSD tidak terbaca, baterai bengkak, keyboard rusak, blue screen, lambat/virus, atau instal ulang.
- **Hari dan jam** kedatangan, dipakai untuk memeriksa jam buka gerai.
- **Anggaran** dalam rupiah.
- **Butuh cepat**, **cuaca**, **lalu lintas**, dan **ruas jalan yang ditutup**.

Setelah menekan **Cari rekomendasi**, halaman menampilkan:

- aturan yang terpicu dan gerai yang dicoret beserta alasannya,
- gerai tujuan,
- rute BFS, UCS, dan A\* (jalur, jarak, waktu tempuh, jumlah simpul diekspansi),
- peta graf dengan jalur rekomendasi berwarna merah muda.

## Cara kerja

### 1. Forward chaining ([knowledge_base.py](knowledge_base.py))

Mesin inferensi mengulang aturan `JIKA ... MAKA ...` sampai tidak ada fakta baru.

- **R01–R03** mengelompokkan gejala menjadi kategori: `Hardware_Berat`, `Ganti_Komponen`, atau `Software_OS`.
- Aturan berikutnya mencoret gerai yang tidak menerima kategori itu, sedang tutup pada hari dan jam tersebut (dengan margin tiba 30 menit), atau biayanya melebihi anggaran.
- Aturan kondisi mengatur faktor hujan (kecepatan turun, ×1,3) dan faktor jam sibuk (waktu tempuh naik, ×1,6), serta ruas jalan yang ditutup.
- Kalau tidak ada gerai yang cocok, statusnya `TIDAK_ADA_GERAI`.

### 2. Searching ([search_algorithms.py](search_algorithms.py))

Graf berarah dengan bobot berupa waktu tempuh dalam menit. Data jalannya dari OpenStreetMap ([data/osm_graph_raw.json](data/osm_graph_raw.json)).

| Algoritma | Sifat |
|---|---|
| **BFS** | Jumlah ruas paling sedikit, tidak memperhitungkan bobot |
| **UCS** | Waktu tempuh paling kecil, optimal |
| **A\*** | Optimal seperti UCS, memakai heuristik jarak garis lurus (Haversine) dibagi kecepatan maksimum model |

Pengujian di `uji_searching.py` memeriksa bahwa UCS dan A\* menghasilkan biaya yang sama dan heuristiknya konsisten.

## Struktur proyek

```
.
├── antarmuka.py          # Web server sederhana (http.server) dan peta SVG
├── main.py               # Penghubung reasoning ke searching, plus skenario S1-S4
├── knowledge_base.py     # Aturan dan mesin forward chaining
├── search_algorithms.py  # BFS, UCS, A*
├── graph_data.py         # Graf jalan (OSM) dan profil gerai servis
├── uji_reasoning.py      # Pengujian reasoning
├── uji_searching.py      # Pengujian searching
├── buat_gambar.py        # Pembuat gambar untuk laporan
└── data/
    ├── osm_graph_raw.json     # Graf jalan mentah dari OpenStreetMap
    ├── hasil_searching.json   # Keluaran main.py
    └── hasil_reasoning.json   # Keluaran uji_reasoning.py
```

## Skenario contoh (`python main.py`)

| Kode | Skenario |
|---|---|
| S1 | Laptop mati total, Senin 10.00, cerah, lalu lintas normal, anggaran Rp300.000 |
| S2 | Instal ulang, Selasa 14.00, jam sibuk, anggaran Rp90.000 |
| S3 | Keyboard rusak mendesak, Sabtu 11.00, hujan deras dan jam sibuk, anggaran Rp400.000 |
| S4 | Instal ulang, Rabu 10.30, cerah, Jl. Ir. H. Juanda ditutup, anggaran Rp150.000 |

## Catatan dan asumsi

- Kecepatan per jenis jalan, faktor hujan, faktor jam sibuk, dan margin tiba 30 menit adalah **asumsi pemodelan**, bukan hasil pengukuran.
- Jam buka dan layanan gerai berasal dari Google Maps dan WhatsApp gerai pada saat pengambilan data. Kondisi sebenarnya bisa berubah.
- Pengelompokan gejala ke kategori servis disusun oleh penyusun, dengan acuan pendekatan diagnosis laptop berbasis aturan (Marsandi et al., 2024).

## Penyusun

Taufiq Komara, Universitas Muhammadiyah Sukabumi (UMMI).
