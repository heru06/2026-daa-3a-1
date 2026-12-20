from pathlib import Path
from time import perf_counter

class DictionaryManager:
    """Membaca kamus dan menyediakan algoritma pencarian."""
    def __init__(self, path):
        self.path = Path(path)
        self.words = []

    def load(self):
        unique_words = set()
        
        if not self.path.exists():
            raise FileNotFoundError(f"File kamus tidak ditemukan: {self.path}")
        with self.path.open(encoding="utf-8") as file:
            for line in file:
                word = line.strip().lower()
                if word:
                    unique_words.add(word)

        self.words = self.merge_sort(list(unique_words))
        return self.words

    def linear_search(self, target):
        target = target.lower()
        for word in self.words:
            if word == target:
                return True
        return False

    def binary_search(self, target):
        target = target.lower()
        left, right = 0, len(self.words) - 1
        while left <= right:
            mid = (left + right) // 2
            if self.words[mid] == target:
                return True
            if self.words[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        return False

    def benchmark(self, target, repetitions=1000):
        results = {}
        for name, method in (("Linear Search", self.linear_search),
                             ("Binary Search", self.binary_search)):
            start = perf_counter()
            for _ in range(repetitions):
                method(target)
            elapsed = perf_counter() - start
            results[name] = (elapsed * 1000, elapsed * 1000 / repetitions)
        return results

    @staticmethod
    def merge_sort(items, key=lambda value: value):
        if len(items) <= 1:
            return items[:]

        middle = len(items) // 2

        left = DictionaryManager.merge_sort(items[:middle], key)
        right = DictionaryManager.merge_sort(items[middle:], key)

        return DictionaryManager._merge(left, right, key)


    @staticmethod
    def _merge(left, right, key):
        merged = []
        i = j = 0

        while i < len(left) and j < len(right):
            if key(left[i]) <= key(right[j]):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1

        while i < len(left):
            merged.append(left[i])
            i += 1

        while j < len(right):
            merged.append(right[j])
            j += 1

        return merged