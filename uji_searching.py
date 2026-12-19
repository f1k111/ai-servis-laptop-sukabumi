"""Pengujian searching: keoptimalan UCS = A*, konsistensi heuristik, dan kelayakan (admissibility)."""
import itertools
import graph_data as g
from search_algorithms import bfs, ucs, astar, heuristik_menit

def uji():
    gagal = 0
    kombinasi = [(1, 1, ()), (1.3, 1.6, ()), (1.0, 1.6, ("Ir. H. Juanda",)), (1.3, 1.0, ("Jenderal A. Yani",))]
    n = 0
    for fh, fp, tutup in kombinasi:
        G = g.bangun_graf(fh, fp, tutup)
        tujuan_set = [[g.SIMPUL[k]] for k in ("ISC_MULTITECH", "RNY", "SVC")] + [[g.SIMPUL["ISC_MULTITECH"], g.SIMPUL["SVC"]]]
        for awal in g.NODES:
            for t in tujuan_set:
                u, a, b = ucs(G, awal, t), astar(G, awal, t), bfs(G, awal, t)
                n += 1
                if (u is None) != (a is None) or (u is None) != (b is None): gagal += 1; print("reachability beda", awal, t); continue
                if u is None: continue
                if abs(u["menit"] - a["menit"]) > 1e-9: gagal += 1; print("UCS != A*", awal, t, u["menit"], a["menit"])
                if b["menit"] + 1e-9 < u["menit"]: gagal += 1; print("BFS lebih murah dari UCS?", awal, t)
    print(f"Optimalitas: {n} pasangan (awal,tujuan,kondisi) diuji, gagal {gagal}")
    # admissibility & konsistensi: h(n) <= biaya optimal sebenarnya (UCS) dan h(u) <= c(u,v) + h(v)
    adm = kons = 0; total = 0
    for fh, fp, tutup in kombinasi:
        G = g.bangun_graf(fh, fp, tutup)
        for t in ([g.SIMPUL[k]] for k in ("ISC_MULTITECH", "RNY", "SVC")):
            for n_ in g.NODES:
                r = ucs(G, n_, t); total += 1
                if r is not None and heuristik_menit(n_, t) > r["menit"] + 1e-9: adm += 1
            for u in G:
                for e in G[u]:
                    if heuristik_menit(u, t) > e["menit"] + heuristik_menit(e["to"], t) + 1e-9: kons += 1
    print(f"Admissibility: pelanggaran {adm} dari {total} pengecekan; Konsistensi: pelanggaran {kons}")
    return gagal + adm + kons

if __name__ == "__main__":
    raise SystemExit(uji())
