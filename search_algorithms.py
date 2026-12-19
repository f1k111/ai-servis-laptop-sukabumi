"""Algoritma searching ditulis sendiri: BFS, UCS, A*. Graf berarah; bobot = waktu tempuh (menit)."""
import heapq, time
from collections import deque
from graph_data import NODES, V_MAKS_KMH, haversine_m


def heuristik_menit(n, tujuan):
    """h(n) = jarak garis lurus Haversine ke tujuan terdekat / kecepatan maksimum model (30 km/jam), dalam menit."""
    p = (NODES[n]["lat"], NODES[n]["lon"])
    d = min(haversine_m(p, (NODES[g]["lat"], NODES[g]["lon"])) for g in tujuan)
    return d / 1000.0 / V_MAKS_KMH * 60.0


def _hasil(nama, jalur, graf, diekspansi, dibangkitkan, frontier_maks):
    jarak = menit = 0.0
    jalan = []
    for a, b in zip(jalur, jalur[1:]):
        e = next(x for x in graf[a] if x["to"] == b)
        jarak += e["jarak_m"]; menit += e["menit"]; jalan.append(e["jalan"])
    return {"algoritma": nama, "jalur": jalur, "jalan": jalan, "jarak_m": round(jarak, 1), "menit": round(menit, 3),
            "diekspansi": diekspansi, "dibangkitkan": dibangkitkan, "frontier_maks": frontier_maks}


def bfs(graf, awal, tujuan):
    tujuan = set(tujuan)
    frontier = deque([awal]); induk = {awal: None}
    diekspansi = 0; dibangkitkan = 1; fmaks = 1
    while frontier:
        fmaks = max(fmaks, len(frontier))
        u = frontier.popleft(); diekspansi += 1
        if u in tujuan:
            return _hasil("BFS", _rekonstruksi(induk, u), graf, diekspansi, dibangkitkan, fmaks)
        for e in graf[u]:
            if e["to"] not in induk:
                induk[e["to"]] = u; dibangkitkan += 1; frontier.append(e["to"])
    return None


def ucs(graf, awal, tujuan):
    tujuan = set(tujuan)
    pq = [(0.0, awal)]; g = {awal: 0.0}; induk = {awal: None}
    diekspansi = 0; dibangkitkan = 1; fmaks = 1; selesai = set()
    while pq:
        fmaks = max(fmaks, len(pq))
        c, u = heapq.heappop(pq)
        if u in selesai: continue
        selesai.add(u); diekspansi += 1
        if u in tujuan:
            return _hasil("UCS", _rekonstruksi(induk, u), graf, diekspansi, dibangkitkan, fmaks)
        for e in graf[u]:
            nc = c + e["menit"]
            if nc < g.get(e["to"], float("inf")):
                g[e["to"]] = nc; induk[e["to"]] = u; dibangkitkan += 1
                heapq.heappush(pq, (nc, e["to"]))
    return None


def astar(graf, awal, tujuan):
    tujuan = set(tujuan)
    pq = [(heuristik_menit(awal, tujuan), 0.0, awal)]; g = {awal: 0.0}; induk = {awal: None}
    diekspansi = 0; dibangkitkan = 1; fmaks = 1; selesai = set()
    while pq:
        fmaks = max(fmaks, len(pq))
        f, c, u = heapq.heappop(pq)
        if u in selesai: continue
        selesai.add(u); diekspansi += 1
        if u in tujuan:
            return _hasil("A*", _rekonstruksi(induk, u), graf, diekspansi, dibangkitkan, fmaks)
        for e in graf[u]:
            nc = c + e["menit"]
            if nc < g.get(e["to"], float("inf")):
                g[e["to"]] = nc; induk[e["to"]] = u; dibangkitkan += 1
                heapq.heappush(pq, (nc + heuristik_menit(e["to"], tujuan), nc, e["to"]))
    return None


def _rekonstruksi(induk, u):
    j = []
    while u is not None:
        j.append(u); u = induk[u]
    return j[::-1]


def jalankan(algoritma, graf, awal, tujuan, ulang=500):
    """Jalankan algoritma, ukur waktu rata-rata (ms) dari `ulang` kali eksekusi."""
    hasil = algoritma(graf, awal, tujuan)
    if hasil is None:
        return {"algoritma": algoritma.__name__.upper(), "jalur": [], "jalan": [], "tidak_ada_rute": True}
    t0 = time.perf_counter()
    for _ in range(ulang):
        algoritma(graf, awal, tujuan)
    hasil["waktu_ms"] = round((time.perf_counter() - t0) / ulang * 1000.0, 4)
    return hasil
