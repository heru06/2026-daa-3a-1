import csv
import sys
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path

sys.setrecursionlimit(10000)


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


def pilih_barang_backtracking(items, W, max_time_sec=5.0):
    N = len(items)
    nilai_terbaik = 0
    muatan_terbaik = []
    max_depth = 0
    waktu_mulai = time.perf_counter()
    timeout = False

    suffix_val = [0] * (N + 1)
    for i in range(N - 1, -1, -1):
        suffix_val[i] = suffix_val[i + 1] + items[i]["urgency_value"]

    item_ids_in_set = {it["item_id"] for it in items}
    forbidden_map = defaultdict(set)
    for it in items:
        if it["forbidden_partner_id"] != 0:
            forbidden_map[it["item_id"]].add(it["forbidden_partner_id"])
            forbidden_map[it["forbidden_partner_id"]].add(it["item_id"])

    def cek_mandatory(selected_ids):
        for it in items:
            if it["item_id"] in selected_ids:
                mand = it["mandatory_partner_id"]
                if mand != 0 and mand in item_ids_in_set and mand not in selected_ids:
                    return False
        return True

    def telusuri(idx, berat_skr, nilai_skr, selected_ids, depth):
        nonlocal nilai_terbaik, muatan_terbaik, max_depth, timeout
        if depth > max_depth:
            max_depth = depth

        if time.perf_counter() - waktu_mulai > max_time_sec:
            timeout = True
            return

        if nilai_skr + suffix_val[idx] <= nilai_terbaik:
            return

        if idx == N:
            if cek_mandatory(selected_ids) and nilai_skr > nilai_terbaik:
                nilai_terbaik = nilai_skr
                muatan_terbaik = sorted(list(selected_ids))
            return

        barang = items[idx]
        bid = barang["item_id"]

        # Cabang 1: Masukkan barang jika berat <= W dan tidak melanggar forbidden
        if berat_skr + barang["weight_kg"] <= W:
            if not (forbidden_map[bid] & selected_ids):
                selected_ids.add(bid)
                telusuri(
                    idx + 1,
                    berat_skr + barang["weight_kg"],
                    nilai_skr + barang["urgency_value"],
                    selected_ids,
                    depth + 1,
                )
                selected_ids.remove(bid)

        if timeout:
            return

        # Cabang 2: Lewati barang
        telusuri(idx + 1, berat_skr, nilai_skr, selected_ids, depth + 1)

    telusuri(0, 0, 0, set(), 1)
    return nilai_terbaik, muatan_terbaik, max_depth, timeout


if __name__ == "__main__":
    items_path = cari_file_dataset("disaster_allocation_items_S5_2000.csv")
    items = load_items(items_path, limit=15)
    kapasitas_W = 150

    tracemalloc.start()
    t0 = time.perf_counter()
    urgency_maks, barang_terpilih, kedalaman, timeout = pilih_barang_backtracking(items, kapasitas_W)
    t1 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print("=== TUGAS 2 - CARA B: BACKTRACKING ===")
    print(f"Kapasitas Truk (W): {kapasitas_W} kg")
    print(f"Urgency Maksimal  : {urgency_maks}")
    print(f"Barang Terpilih   : {barang_terpilih}")
    print(f"Waktu Eksekusi    : {(t1 - t0) * 1000:.4f} ms")
    print(f"Pemakaian Memori  : {peak / (1024 * 1024):.4f} MB")
    print(f"Kedalaman Rekursi : {kedalaman} (Timeout: {timeout})")
