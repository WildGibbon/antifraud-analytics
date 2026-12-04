class SegmentTree:
    def __init__(self, arr, binary_operation, neutral_element):
        self._arr = list(arr)
        self._neutral_element = neutral_element
        self._tree = [neutral_element for _ in range(len(arr)*4)]
        self._op = binary_operation

        self._build(0, 0, len(arr) - 1)

    def query(self, l, r):
        return self._query(0, 0, len(self._arr) - 1, l, r)

    def update(self, pos, value):
        self._update(0, 0, len(self._arr) - 1, pos, value)

    def _build(self, v, tl, tr):
        if tr == tl:
            self._tree[v] = self._arr[tl]
        else:
            tm = (tl + tr) // 2
            l = v * 2 + 1
            r = v * 2 + 2

            self._build(l, tl, tm)
            self._build(r, tm + 1, tr)

            self._tree[v] = self._op(self._tree[l], self._tree[r])

    def _query(self, v, tl, tr, l, r):
        if tl > r or tr < l:
            return self._neutral_element
        if l <= tl <= tr <= r:
            return self._tree[v]

        tm = (tl + tr) // 2
        l_child = v * 2 + 1
        r_child = v * 2 + 2

        return self._op(
            self._query(l_child, tl, tm, l, r),
            self._query(r_child, tm + 1, tr, l, r)
        )

    def _update(self, v, tl, tr, pos, value):
        if tl == tr:
            self._tree[v] = value
            self._arr[pos] = value
        else:
            tm = (tl + tr) // 2
            l = v * 2 + 1
            r = v * 2 + 2

            if pos <= tm:
                self._update(l, tl, tm, pos, value)

            if pos > tm:
                self._update(r, tm + 1, tr, pos, value)

            self._tree[v] = self._op(self._tree[l], self._tree[r])

if __name__ == "__main__":
    tree = SegmentTree([1, 2, 3, 4], lambda x, y: x + y, 0)
    print(tree.query(1, 2))
    tree.update(2, 9)
    print(tree.query(1, 2))
    print(tree.query(0, 3))

