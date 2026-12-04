from typing import Callable


def get_first_true(check: Callable[[int], bool], left: int, right: int) -> int:
    ans = -1

    while left < right:
        mid = (left + right) // 2
        if check(mid):
            ans = mid
            right = mid - 1
        else:
            left = mid + 1

    return ans

def get_last_true(check: Callable[[int], bool], left: int, right: int) -> int:
    ans = -1

    while left < right:
        mid = (left + right) // 2
        if check(mid):
            ans = mid
            left = mid + 1
        else:
            right = mid - 1

    return ans

if __name__ == "__main__":
    print(get_last_true(lambda x: x <= 100, 0, 100000))
    print(get_first_true(lambda x: x >= 100, 0, 100000))