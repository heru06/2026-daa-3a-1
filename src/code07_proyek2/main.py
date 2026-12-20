import time
import tracemalloc
from pathlib import Path

from divide_and_conquer import (
    load_nodes,
    load_edges,
    ambil_subgraf,
    cari_rute_dnc,
)
from greedy import cari_rute_greedy_dijkstra
from dynamic_programming import load_items, pilih_barang_dp
from backtracking import pilih_barang_backtracking


def cari_path_dataset():
    base_dir = Path(__file__).resolve().parent
    folder_dataset = base_dir / "dataset"
    if not folder_dataset.exists():
        folder_dataset = base_dir

    nodes_path = folder_dataset / "disaster_routing_nodes_L5_5000.csv"
    items_path = folder_dataset / "disaster_allocation_items_S5_2000.csv"

    edges_csv = folder_dataset / "disaster_routing_edges_L5_50000.csv"
    edges_txt = folder_dataset / "disaster_routing_edges_L5_50000.txt"
    edges_path = edges_csv if edges_csv.exists() else edges_txt

    for p in (nodes_path, edges_path, items_path):
        if not p.exists():
            raise FileNotFoundError(
                f"File dataset tidak ditemukan: {p}\n"
                f"Pastikan dataset ada di folder: {folder_dataset}"
            )

    return nodes_path, edges_path, items_path


def ukur_performa(func, *args):
    tracemalloc.start()
    t0 = time.perf_counter()
    hasil = func(*args)
    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    waktu_ms = (t1 - t0) * 1000.0
    memori_mb = peak / (1024 * 1024)
    return waktu_ms, memori_mb, hasil


def main():
    nodes_path, edges_path, items_path = cari_path_dataset()

    # Pengaturan skala uji (silakan ubah untuk skala Sedang / Besar / Ekstrem)
    JUMLAH_SIMPUL = 50
    JUMLAH_BARANG = 15
    KAPASITAS_TRUK_W = 150

    print(f"Membaca dataset dari: {nodes_path.parent}")
    all_nodes = load_nodes(nodes_path)
    full_adj = load_edges(edges_path)
    sub_nodes, sub_adj, target_node = ambil_subgraf(all_nodes, full_adj, JUMLAH_SIMPUL, asal=0)
    items = load_items(items_path, limit=JUMLAH_BARANG)

    print(f"\n=== HASIL PENGUJIAN ({JUMLAH_SIMPUL} Simpul -> Target {target_node}, {JUMLAH_BARANG} Barang, W={KAPASITAS_TRUK_W} kg) ===")

    w1, m1, (rute1, cost1, depth1) = ukur_performa(cari_rute_dnc, sub_nodes, sub_adj, 0, target_node)
    print(f"\n[1] Divide and Conquer (Rute)")
    print(f"    Total Cost        : {cost1}")
    print(f"    Rute              : {rute1}")
    print(f"    Waktu Eksekusi    : {w1:.4f} ms")
    print(f"    Pemakaian Memori  : {m1:.4f} MB")
    print(f"    Kedalaman Rekursi : {depth1}")

    w2, m2, (rute2, cost2, depth2) = ukur_performa(cari_rute_greedy_dijkstra, sub_adj, 0, target_node)
    print(f"\n[2] Greedy / Dijkstra (Rute)")
    print(f"    Total Cost        : {cost2}")
    print(f"    Rute              : {rute2}")
    print(f"    Waktu Eksekusi    : {w2:.4f} ms")
    print(f"    Pemakaian Memori  : {m2:.4f} MB")
    print(f"    Kedalaman Rekursi : {depth2}")

    w3, m3, (urg3, pilih3, depth3) = ukur_performa(pilih_barang_dp, items, KAPASITAS_TRUK_W)
    print(f"\n[3] Dynamic Programming (Muatan)")
    print(f"    Urgency Maksimal  : {urg3}")
    print(f"    Barang Terpilih   : {pilih3}")
    print(f"    Waktu Eksekusi    : {w3:.4f} ms")
    print(f"    Pemakaian Memori  : {m3:.4f} MB")
    print(f"    Kedalaman Rekursi : {depth3}")

    w4, m4, (urg4, pilih4, depth4, to4) = ukur_performa(pilih_barang_backtracking, items, KAPASITAS_TRUK_W)
    print(f"\n[4] Backtracking (Muatan)")
    print(f"    Urgency Maksimal  : {urg4}")
    print(f"    Barang Terpilih   : {pilih4}")
    print(f"    Waktu Eksekusi    : {w4:.4f} ms")
    print(f"    Pemakaian Memori  : {m4:.4f} MB")
    print(f"    Kedalaman Rekursi : {depth4} (Timeout: {to4})")


if __name__ == "__main__":
    main()
