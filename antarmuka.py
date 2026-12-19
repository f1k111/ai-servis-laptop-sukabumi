"""Antarmuka web sederhana (stdlib) -- jalankan: python antarmuka.py lalu buka http://127.0.0.1:8000"""
import html, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from graph_data import NODES, EDGES, SIMPUL, GERAI
from main import proses

GEJALA = ["mati_total", "ic_power_terbakar", "layar_blank", "ssd_tidak_terbaca", "baterai_bengkak", "keyboard_rusak", "blue_screen", "lambat_virus", "instal_ulang"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
RUAS = ["", "Jl. Ir. H. Juanda", "Jl. Jenderal A. Yani", "Jl. RE. Martadinata", "Jl. Surya Kencana", "Jl. Zainal Zakse"]

def opsi(daftar, pilih): return "".join(f'<option{" selected" if x == pilih else ""}>{html.escape(x)}</option>' for x in daftar)

def peta(jalur):
    xs = [n["lon"] for n in NODES.values()]; ys = [n["lat"] for n in NODES.values()]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    W, H = 560, 330
    px = lambda lon: 20 + (lon - x0) / (x1 - x0) * (W - 40)
    py = lambda lat: H - 20 - (lat - y0) / (y1 - y0) * (H - 40)
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="background:#f7f9fc;border:1px solid #cfd8e6">']
    for e in EDGES:
        a, b = NODES[e["f"]], NODES[e["t"]]
        s.append(f'<line x1="{px(a["lon"]):.1f}" y1="{py(a["lat"]):.1f}" x2="{px(b["lon"]):.1f}" y2="{py(b["lat"]):.1f}" stroke="#b8c2d3" stroke-width="1.5"/>')
    for u, v in zip(jalur, jalur[1:]):
        a, b = NODES[u], NODES[v]
        s.append(f'<line x1="{px(a["lon"]):.1f}" y1="{py(a["lat"]):.1f}" x2="{px(b["lon"]):.1f}" y2="{py(b["lat"]):.1f}" stroke="#d6336c" stroke-width="4"/>')
    lab = {SIMPUL["UMMI"]: ("UMMI", "#1c7ed6"), SIMPUL["ISC_MULTITECH"]: ("ISC COM / Multitech", "#2b8a3e"), SIMPUL["RNY"]: ("RNY", "#2b8a3e"), SIMPUL["SVC"]: ("Service Komputer", "#2b8a3e")}
    for k, n in NODES.items():
        c = lab.get(k, ("", "#868e96"))
        s.append(f'<circle cx="{px(n["lon"]):.1f}" cy="{py(n["lat"]):.1f}" r="{7 if k in lab else 3}" fill="{c[1]}"/>')
        if c[0]: s.append(f'<text x="{px(n["lon"])+9:.1f}" y="{py(n["lat"])-6:.1f}" font-size="12" font-family="Arial">{c[0]}</text>')
    return "".join(s) + "</svg>"

def halaman(q):
    g = lambda k, d: q.get(k, [d])[0]
    f = dict(gejala=g("gejala", "mati_total"), hari=g("hari", "Senin"), jam=float(g("jam", "10.0")), anggaran=int(g("anggaran", "300000")),
             butuh_cepat=g("cepat", "0") == "1", cuaca=g("cuaca", "Cerah"), lalu_lintas=g("lalin", "Normal"), ruas_ditutup=[x for x in [g("tutup", "")] if x])
    o = proses(f, ulang=200)
    baris = "".join(f"<tr><td>{r['algoritma']}</td><td>{' &rarr; '.join(r['jalur'])}</td><td>{r['jarak_m']:.0f}</td><td>{r['menit']:.2f}</td><td>{r['diekspansi']}</td><td>{r['waktu_ms']:.3f}</td></tr>" for r in o["hasil"])
    coret = "".join(f"<li>{html.escape(k)}: {html.escape(v)}</li>" for k, v in o["dicoret"].items())
    rute = o["hasil"][-1]["jalur"] if o["hasil"] else []
    status = ("Rekomendasi: " + ", ".join(o["kandidat"])) if o["status"] == "ADA_REKOMENDASI" else "Tidak ada gerai yang sesuai kondisi"
    return f"""<!doctype html><meta charset=utf-8><title>Rekomendasi Servis Laptop Darurat</title>
<style>body{{font-family:Arial;margin:18px;color:#1b2430}}h1{{font-size:20px;margin:0 0 4px}}.g{{display:grid;grid-template-columns:300px 1fr;gap:18px}}
label{{display:block;font-size:12px;margin-top:7px}}select,input{{width:100%;padding:4px}}button{{margin-top:10px;padding:7px 14px;background:#1c7ed6;color:#fff;border:0}}
table{{border-collapse:collapse;font-size:12px;width:100%}}td,th{{border:1px solid #cfd8e6;padding:3px 6px}}th{{background:#e7eefa}}.k{{background:#e6f4ea;padding:8px;margin:6px 0;font-size:13px}}</style>
<h1>Rekomendasi dan Rute Servis Laptop Darurat &ndash; Kota Sukabumi</h1><div style="font-size:12px;margin-bottom:8px">Forward chaining + BFS / UCS / A* &middot; titik awal: Kampus UMMI</div>
<div class=g><form><b>Kondisi laptop dan pengguna</b>
<label>Gejala<select name=gejala>{opsi(GEJALA, f['gejala'])}</select></label><label>Hari<select name=hari>{opsi(HARI, f['hari'])}</select></label>
<label>Jam (desimal, 10.5 = 10.30)<input name=jam value="{f['jam']}"></label><label>Anggaran (Rp)<input name=anggaran value="{f['anggaran']}"></label>
<label>Butuh cepat<select name=cepat><option value=0>Tidak</option><option value=1{' selected' if f['butuh_cepat'] else ''}>Ya</option></select></label>
<label>Cuaca<select name=cuaca>{opsi(['Cerah','Hujan_Deras'], f['cuaca'])}</select></label><label>Lalu lintas<select name=lalin>{opsi(['Normal','Jam_Sibuk'], f['lalu_lintas'])}</select></label>
<label>Ruas ditutup<select name=tutup>{opsi(RUAS, g('tutup',''))}</select></label><button>Cari rekomendasi</button></form>
<div><div class=k><b>{html.escape(status)}</b><br>Kategori servis: {o['kategori']} &middot; Aturan terpicu: {', '.join(o['aturan'])}</div>
{('<div style="font-size:12px">Gerai dicoret:<ul>'+coret+'</ul></div>') if coret else ''}
{peta(rute)}<table><tr><th>Algoritma</th><th>Rute</th><th>Jarak (m)</th><th>Waktu (mnt)</th><th>Simpul diekspansi</th><th>Waktu eksekusi (ms)</th></tr>{baris}</table></div></div>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        try: body = halaman(q)
        except Exception as ex: body = f"<pre>Galat: {html.escape(str(ex))}</pre>"
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body.encode())
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8000), H).serve_forever()
