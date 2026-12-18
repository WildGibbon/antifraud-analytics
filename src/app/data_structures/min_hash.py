from collections import defaultdict

from datasketch import MinHash as DataSketchMinHash


class MinHash:
    def __init__(self, num_perm: int = 128, width: int = 2, seed: int = 42):
        self._num_perm = num_perm
        self._width = width
        self._seed = seed
        self._sigs: dict[str, tuple[int, ...]] = {}
        self._index: dict[tuple[int, tuple[int, ...]], set[str]] = defaultdict(set)

    def _signature(self, items: set[str]) -> tuple[int, ...]:
        mh = DataSketchMinHash(num_perm=self._num_perm, seed=self._seed)
        for item in sorted(items):
            mh.update(str(item).encode("utf-8"))
        return tuple(int(x) for x in mh.hashvalues)

    def _bands(self, sig: tuple[int, ...]) -> list[tuple[int, ...]]:
        return [sig[i : i + self._width] for i in range(0, len(sig), self._width)]

    def add(self, key: str, items: set[str]) -> None:
        if not items:
            return
        sig = self._signature(items)
        self._sigs[key] = sig

        for band_number, part in enumerate(self._bands(sig)):
            self._index[(band_number, part)].add(key)

    def similarity(self, key1: str, key2: str) -> float:
        s1 = self._sigs.get(key1)
        s2 = self._sigs.get(key2)
        if not s1 or not s2:
            return 0.0
        return sum(x == y for x, y in zip(s1, s2)) / len(s1)

    def find_similar(self, key: str, limit: int = 5) -> list[tuple[str, float]]:
        sig = self._sigs.get(key)
        if not sig:
            return []

        candidates = set()
        for band_number, part in enumerate(self._bands(sig)):
            candidates.update(self._index[(band_number, part)])
        candidates.discard(key)

        res = [(other, round(self.similarity(key, other), 3)) for other in candidates]
        res = [(other, sim) for other, sim in res if sim > 0]
        res.sort(key=lambda x: x[1], reverse=True)

        return res[:limit]