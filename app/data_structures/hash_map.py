class HashMap:
    def __init__(self):
        self._capacity = 2
        self._map = [[] for i in range(self._capacity)]
        self._size = 0

    def _resize(self, new_capacity: int):
        new_map = [[] for _ in range(new_capacity)]

        for bucket in self._map:
            for key, value in bucket:
                index = hash(key) % new_capacity
                new_map[index].append((key, value))

        self._map = new_map
        self._capacity = new_capacity

    def remove(self, key):
        index = hash(key) % self._capacity
        bucket = self._map[index]

        for i, (saved_key, saved_value) in enumerate(bucket):
            if saved_key == key:
                bucket.pop(i)
                self._size -= 1
                return

        raise Exception("Not found item")

    def __getitem__(self, item):
        index = hash(item) % self._capacity
        bucket = self._map[index]

        for i in range(len(bucket)):
            saved_key, saved_value = bucket[i]

            if saved_key == item:
                return saved_value

        raise Exception("Not found item")

    def __setitem__(self, key, value):
        index = hash(key) % self._capacity
        bucket = self._map[index]

        for i in range(len(bucket)):
            saved_key, saved_value = bucket[i]

            if saved_key == key:
                bucket[i] = (key, value)
                return

        self._map[index].append((key, value))
        self._size += 1

        if self._size / self._capacity > 0.75:
            self._resize(self._capacity * 2)

    def __len__(self):
        return self._size


if __name__ == "__main__":
    hashmap = HashMap()

    for i in range(100):
        hashmap[str(i)] = "gay"

    hashmap["101"] = "pidor"
    print(hashmap["101"])
    hashmap.remove("101")
    hashmap["101"] = "pidor"
    hashmap.remove("101")
