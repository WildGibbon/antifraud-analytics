from collections import defaultdict
import random


class MinHash:
    def __init__(self, num_hashes: int = 128, width: int = 2, prime: int = 1_000_003):
        self._k = num_hashes
        self._width = width
        self._prime = prime

        rng = random.Random(42)
        seen = set()
        self._funcs: list[tuple[int, int]] = []
        while len(self._funcs) < self._k:
            a = rng.randint(1, self._prime - 1)
            b = rng.randint(0, self._prime - 1)
            if (a, b) not in seen:
                seen.add((a, b))
                self._funcs.append((a, b))

        self._item_to_id: dict[str, int] = {}
        self._sigs: dict[str, tuple[int, ...]] = {}
        self._index: dict[tuple[int, tuple[int, ...]], set[str]] = defaultdict(set)

    def _get_id(self, item: str) -> int:
        if item not in self._item_to_id:
            self._item_to_id[item] = len(self._item_to_id)
        return self._item_to_id[item]

    def add(self, key: str, items: set[str]) -> None:
        if not items:
            return
        ids = [self._get_id(x) for x in items]
        sig = tuple(min((a * x + b) % self._prime for x in ids) for a, b in self._funcs)
        self._sigs[key] = sig

        for band_number, i in enumerate(range(0, self._k, self._width)):
            part = sig[i : i + self._width]
            self._index[(band_number, part)].add(key)

    def similarity(self, key1: str, key2: str) -> float:
        s1 = self._sigs.get(key1)
        s2 = self._sigs.get(key2)
        if not s1 or not s2:
            return 0.0
        return sum(x == y for x, y in zip(s1, s2)) / self._k

    def find_similar(self, key: str, limit: int = 5) -> list[tuple[str, float]]:
        sig = self._sigs.get(key)
        if not sig:
            return []

        candidates = set()
        for band_number, i in enumerate(range(0, self._k, self._width)):
            part = sig[i : i + self._width]
            candidates.update(self._index[(band_number, part)])
        candidates.discard(key)

        res = [(other, round(self.similarity(key, other), 3)) for other in candidates]
        res = [(other, sim) for other, sim in res if sim > 0]
        res.sort(key=lambda x: x[1], reverse=True)

        return res[:limit]