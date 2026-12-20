class Finding:
    """Kelas untuk menyimpan hasil temuan pola anomali log."""
    def __init__(self, pattern: str):
        self.pattern = pattern
        self.line_numbers = []
        self.comparisons = 0

    @property
    def frequency(self) -> int:
        return len(self.line_numbers)

    @property
    def first_line(self):
        return self.line_numbers if self.line_numbers else None


class LogAnalyzer:
    """Kelas utama untuk pemrosesan log server menggunakan KMP dan Merge Sort."""
    def __init__(self, patterns: list):
        self.patterns = patterns

    def build_lps(self, pattern: str):
        """Membangun tabel Longest Prefix Suffix (LPS) untuk KMP."""
        lps = [0] * len(pattern)
        length = 0
        i = 1
        comparisons = 0

        while i < len(pattern):
            comparisons += 1
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            elif length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

        return lps, comparisons

    def kmp_search_line(self, line: str, pattern: str, lps: list) -> tuple:
        """Memeriksa apakah pola ada di dalam baris log menggunakan KMP."""
        if not pattern:
            return False, 0

        j = 0
        comparisons = 0
        found = False

        for char in line:
            while j > 0:
                comparisons += 1
                if char == pattern[j]:
                    break
                j = lps[j - 1]

            if j == 0:
                comparisons += 1

            if char == pattern[j]:
                j += 1
            
            if j == len(pattern):
                found = True
                break  # Ketemu pada baris ini

        return found, comparisons

    def analyze(self, file_path: str) -> list:
        """Memindai berkas log dan mencatat temuan pola."""
        findings = [Finding(p) for p in self.patterns]
        lps_tables = {}
        
        # Pre-processing: buat tabel LPS untuk setiap pola
        for finding in findings:
            lps, comp = self.build_lps(finding.pattern)
            lps_tables[finding.pattern] = lps
            finding.comparisons += comp

        # Pemindaian berkas log baris demi baris
        with open(file_path, "r", encoding="utf-8") as f:
            line_number = 1
            for line in f:
                # Bersihkan karakter newline di akhir baris jika ada
                clean_line = line.rstrip("\r\n")
                
                for finding in findings:
                    lps = lps_tables[finding.pattern]
                    found, comp = self.kmp_search_line(clean_line, finding.pattern, lps)
                    finding.comparisons += comp
                    if found:
                        finding.line_numbers.append(line_number)
                
                line_number += 1

        # Pengurutan hasil dengan Merge Sort berdasarkan frekuensi
        return self.merge_sort(findings)

    def merge_sort(self, items: list) -> list:
        """Mengurutkan daftar Finding berdasarkan frekuensi secara menaik."""
        if len(items) <= 1:
            return items

        mid = len(items) // 2
        left = self.merge_sort(items[:mid])
        right = self.merge_sort(items[mid:])

        return self.merge(left, right)

    def merge(self, left: list, right: list) -> list:
        """Fungsi penggabungan sub-daftar terurut."""
        result = []
        i = j = 0

        while i < len(left) and j < len(right):
            if left[i].frequency <= right[j].frequency:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1

        result.extend(left[i:])
        result.extend(right[j:])
        return result


if __name__ == "__main__":
    # Pola target anomali siber Kasus E
    pola_target = [
        "POST /healthcheck",
        "X11; Linux x86_64; rv:130.0",
        "340.213.18.221:2816"
    ]

    file_dataset = "case5_server_access.txt"

    analyzer = LogAnalyzer(pola_target)
    laporan = analyzer.analyze(file_dataset)

    print("=== LAPORAN ANOMALI LOG SERVER (TERURUT DARI PALING LANGKA) ===")
    for idx, item in enumerate(laporan, 1):
        first_line_str = item.first_line if item.first_line is not None else "-"
        print(f"\n{idx}. Pola: \"{item.pattern}\"")
        print(f"   Indeks/Baris Pertama : {first_line_str}")
        print(f"   Frekuensi Kemunculan : {item.frequency}")
        print(f"   Jumlah Perbandingan : {item.comparisons} operasi")