import numpy as np


def bootstrap(values, repeats=1000, statistic=np.mean, seed=42) -> np.typing.ArrayLike:
    rng = np.random.default_rng(seed)
    n = len(values)
    results = []

    for _ in range(repeats):
        sample = rng.choice(values, size=n, replace=True)
        results.append(statistic(sample))

    return np.array(results)