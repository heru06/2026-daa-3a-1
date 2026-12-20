import csv
import time
import tracemalloc
from pathlib import Path


def cari_file_dataset(filename):
    base_dir = Path(__file__).resolve().parent
    kandidat = [
        base_dir / "dataset" / filename,
        base_dir / filename,
    ]
    for path in kandidat:
        if path.exists():
            return path
    raise FileNotFoundError(
        f"File '{filename}' tidak ditemukan. Sudah dicari di: {[str(p) for p in kandidat]}"
    )


def load_items(filepath, limit=None):
    items = []
    with open(filepath, mode="r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            items.append({
                "item_id": int(row["item_id"]),
                "category": row["category"],
                "weight_kg": int(row["weight_kg"]),
                "urgency_value": int(row["urgency_value"]),
                "service_time_min": int(row["service_time_min"]),
                "mandatory_partner_id": int(row["mandatory_partner_id"]),
                "forbidden_partner_id": int(row["forbidden_partner_id"]),
            })
            if limit and len(items) >= limit:
                break
    return items


def pilih_barang_dp(items, W):
    N = len(items)
    dp = [[0] * (W + 1) for _ in range(N + 1)]

    for i in range(1, N + 1):
        w_i = items[i - 1]["weight_kg"]
        v_i = items[i - 1]["urgency_value"]
        row_prev = dp[i - 1]
        row_curr = dp[i]
        for c in range(1, W + 1):
            if w_i > c:
                row_curr[c] = row_prev[c]
            else:
                ambil = row_prev[c - w_i] + v_i
                row_curr[c] = ambil if ambil > row_prev[c] else row_prev[c]

    terpilih = []
    sisa = W
    for i in range(N, 0, -1):
        if dp[i][sisa] != dp[i - 1][sisa]:
            terpilih.append(items[i - 1]["item_id"])
            sisa -= items[i - 1]["weight_kg"]

    terpilih.reverse()
    return dp[N][W], terpilih, 0  # Iteratif: kedalaman rekursi = 0


if __name__ == "__main__":
    items_path = cari_file_dataset("disaster_allocation_items_S5_2000.csv")
    items = load_items(items_path, limit=15)
    kapasitas_W = 150

    tracemalloc.start()
    t0 = time.perf_counter()
    urgency_maks, barang_terpilih, kedalaman = pilih_barang_dp(items, kapasitas_W)
    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("=== TUGAS 2 - CARA A: DYNAMIC PROGRAMMING ===")
    print(f"Kapasitas Truk (W): {kapasitas_W} kg")
    print(f"Urgency Maksimal  : {urgency_maks}")
    print(f"Barang Terpilih   : {barang_terpilih}")
    print(f"Waktu Eksekusi    : {(t1 - t0) * 1000:.4f} ms")
    print(f"Pemakaian Memori  : {peak / (1024 * 1024):.4f} MB")
    print(f"Kedalaman Rekursi : {kedalaman}")
