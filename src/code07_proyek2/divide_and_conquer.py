import csv
import heapq
import sys
import time
import tracemalloc
from collections import defaultdict, deque
from pathlib import Path

sys.setrecursionlimit(10000)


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


def load_nodes(filepath):
    nodes = {}
    with open(filepath, mode="r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            nid = int(row["node_id"])
            nodes[nid] = {
                "node_id": nid,
                "zone_id": int(row["zone_id"]),
                "x": float(row["x"]),
                "y": float(row["y"]),
                "demand": int(row["demand"]),
            }
    return nodes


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


def ambil_subgraf(all_nodes, full_adj, jumlah_simpul, asal=0):
    if jumlah_simpul >= len(all_nodes):
        return list(all_nodes.values()), full_adj, max(all_nodes.keys())

    urutan = [asal]
    seen = {asal}
    q = deque([asal])
    while q and len(urutan) < jumlah_simpul:
        u = q.popleft()
        for v, _ in full_adj[u]:
            if v not in seen and v in all_nodes:
                seen.add(v)
                urutan.append(v)
                q.append(v)
                if len(urutan) >= jumlah_simpul:
                    break

    sub_nodes = [all_nodes[nid] for nid in urutan]
    sub_adj = defaultdict(list)
    for u in seen:
        for v, w in full_adj[u]:
            if v in seen:
                sub_adj[u].append((v, w))
    return sub_nodes, sub_adj, urutan[-1]


def cari_rute_dnc(nodes, adj, asal, tujuan):
    max_depth = 0
    sorted_nodes = sorted(nodes, key=lambda n: n["x"])

    def dijkstra_lokal(sub_ids, start, end):
        if start == end:
            return [start], 0
        dist = {nid: float("inf") for nid in sub_ids}
        prev = {}
        dist[start] = 0
        pq = [(0, start)]
        while pq:
            d, u = heapq.heappop(pq)
            if u == end:
                break
            if d > dist[u]:
                continue
            for v, w in adj[u]:
                if v in sub_ids and d + w < dist[v]:
                    dist[v] = d + w
                    prev[v] = u
                    heapq.heappush(pq, (dist[v], v))
        if dist[end] == float("inf"):
            return [], float("inf")
        path = []
        curr = end
        while curr is not None:
            path.append(curr)
            curr = prev.get(curr)
        path.reverse()
        return path, dist[end]

    def solve(sub_nodes, start, end, depth):
        nonlocal max_depth
        if depth > max_depth:
            max_depth = depth

        sub_ids = {n["node_id"] for n in sub_nodes}
        if len(sub_nodes) <= 2 or start == end:
            return dijkstra_lokal(sub_ids, start, end)

        mid = len(sub_nodes) // 2
        kiri = sub_nodes[:mid]
        kanan = sub_nodes[mid:]
        kiri_ids = {n["node_id"] for n in kiri}
        kanan_ids = {n["node_id"] for n in kanan}

        if start in kiri_ids and end in kiri_ids:
            return solve(kiri, start, end, depth + 1)
        if start in kanan_ids and end in kanan_ids:
            return solve(kanan, start, end, depth + 1)

        if start in kanan_ids:
            kiri, kanan = kanan, kiri
            kiri_ids, kanan_ids = kanan_ids, kiri_ids

        best_edge = None
        best_w = float("inf")
        for u in kiri_ids:
            for v, w in adj[u]:
                if v in kanan_ids and w < best_w:
                    best_w = w
                    best_edge = (u, v, w)

        if best_edge is None:
            return [], float("inf")

        u_batas, v_batas, w_batas = best_edge
        p1, c1 = solve(kiri, start, u_batas, depth + 1)
        p2, c2 = solve(kanan, v_batas, end, depth + 1)
        if c1 == float("inf") or c2 == float("inf"):
            return [], float("inf")

        return p1 + p2, c1 + w_batas + c2

    rute, total_cost = solve(sorted_nodes, asal, tujuan, 1)
    return rute, total_cost, max_depth


if __name__ == "__main__":
    nodes_path = cari_file_dataset("disaster_routing_nodes_L5_5000.csv")
    edges_path = cari_file_dataset("disaster_routing_edges_L5_50000.csv", alt_ext=".txt")

    all_nodes = load_nodes(nodes_path)
    full_adj = load_edges(edges_path)
    sub_nodes, sub_adj, target = ambil_subgraf(all_nodes, full_adj, 50, asal=0)

    tracemalloc.start()
    t0 = time.perf_counter()
    rute, total_cost, kedalaman = cari_rute_dnc(sub_nodes, sub_adj, 0, target)
    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("=== TUGAS 1 - CARA A: DIVIDE AND CONQUER ===")
    print(f"Target Node       : {target}")
    print(f"Total Cost        : {total_cost}")
    print(f"Rute              : {rute}")
    print(f"Waktu Eksekusi    : {(t1 - t0) * 1000:.4f} ms")
    print(f"Pemakaian Memori  : {peak / (1024 * 1024):.4f} MB")
    print(f"Kedalaman Rekursi : {kedalaman}")
