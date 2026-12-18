class MinHeap:
    def __init__(self, key=lambda x: x):
        self._data = []
        self._key = key

    def __len__(self) -> int:
        return len(self._data)

    def peek(self):
        return self._data[0]

    def push(self, item) -> None:
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        if len(self._data) == 1:
            return self._data.pop()

        top = self._data[0]
        self._data[0] = self._data.pop()
        self._sift_down(0)
        return top

    def _sift_up(self, i: int) -> None:
        while i > 0:
            parent = (i - 1) // 2
            if self._key(self._data[i]) < self._key(self._data[parent]):
                self._data[i], self._data[parent] = self._data[parent], self._data[i]
                i = parent
            else:
                break

    def _sift_down(self, i: int) -> None:
        n = len(self._data)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            smallest = i

            if left < n and self._key(self._data[left]) < self._key(self._data[smallest]):
                smallest = left
            if right < n and self._key(self._data[right]) < self._key(self._data[smallest]):
                smallest = right

            if smallest == i:
                break

            self._data[i], self._data[smallest] = self._data[smallest], self._data[i]
            i = smallest
