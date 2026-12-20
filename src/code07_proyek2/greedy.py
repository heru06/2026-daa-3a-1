import csv
import heapq
import time
import tracemalloc
from collections import defaultdict, deque
from pathlib import Path


def cari_file_dataset(filename, alt_ext=None):
    base_dir = Path(__file__).resolve().parent
    kandidat = [
        base_dir / "dataset" / filename,
        base_dir / filename,
    ]
    if alt_ext:
        alt_name = Path(filename).with_suffix(alt_ext).name
        kandidat.extend([
            base_dir / "dataset" / alt_name,
            base_dir / alt_name,
        ])
    for path in kandidat:
        if path.exists():
            return path
    raise FileNotFoundError(
        f"File '{filename}' tidak ditemukan. Sudah dicari di: {[str(p) for p in kandidat]}"
    )


def load_edges(filepath):
    adj = defaultdict(list)
    with open(filepath, mode="r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            u = int(row["u"])
            v = int(row["v"])
            cost = int(row["cost"])
            adj[u].append((v, cost))
            adj[v].append((u, cost))
    return adj


def ambil_subgraf_edges(full_adj, jumlah_simpul, asal=0):
    if jumlah_simpul >= len(full_adj):
        return full_adj, max(full_adj.keys())

    urutan = [asal]
    seen = {asal}
    q = deque([asal])
    while q and len(urutan) < jumlah_simpul:
        u = q.popleft()
        for v, _ in full_adj[u]:
            if v not in seen:
                seen.add(v)
                urutan.append(v)
                q.append(v)
                if len(urutan) >= jumlah_simpul:
                    break

    sub_adj = defaultdict(list)
    for u in seen:
        for v, w in full_adj[u]:
            if v in seen:
                sub_adj[u].append((v, w))
    return sub_adj, urutan[-1]


def cari_rute_greedy_dijkstra(adj, asal, tujuan):
    dist = {asal: 0}
    prev = {}
    pq = [(0, asal)]
    visited = set()

    while pq:
        biaya_u, u = heapq.heappop(pq)
        if u == tujuan:
            break
        if u in visited:
            continue
        visited.add(u)

        for v, cost in adj[u]:
            if v in visited:
                continue
            biaya_baru = biaya_u + cost
            if biaya_baru < dist.get(v, float("inf")):
                dist[v] = biaya_baru
                prev[v] = u
                heapq.heappush(pq, (biaya_baru, v))

    if tujuan not in dist:
        return [], float("inf"), 0

    rute = []
    curr = tujuan
    while curr is not None:
        rute.append(curr)
        curr = prev.get(curr)
    rute.reverse()
    return rute, dist[tujuan], 0  # Iteratif: kedalaman rekursi = 0


if __name__ == "__main__":
    edges_path = cari_file_dataset("disaster_routing_edges_L5_50000.csv", alt_ext=".txt")

    full_adj = load_edges(edges_path)
    sub_adj, target = ambil_subgraf_edges(full_adj, 50, asal=0)

    tracemalloc.start()
    t0 = time.perf_counter()
    rute, total_cost, kedalaman = cari_rute_greedy_dijkstra(sub_adj, 0, target)
    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("=== TUGAS 1 - CARA B: GREEDY (DIJKSTRA) ===")
    print(f"Target Node       : {target}")
    print(f"Total Cost        : {total_cost}")
    print(f"Rute              : {rute}")
    print(f"Waktu Eksekusi    : {(t1 - t0) * 1000:.4f} ms")
    print(f"Pemakaian Memori  : {peak / (1024 * 1024):.4f} MB")
    print(f"Kedalaman Rekursi : {kedalaman}")
