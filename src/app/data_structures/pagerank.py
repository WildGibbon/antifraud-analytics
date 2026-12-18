def build_account_graph(account_txs: dict) -> dict[str, list[str]]:
    return {
        account: [
            str(tx.nameDest) if str(tx.nameOrig) == account else str(tx.nameOrig)
            for tx in txs
        ]
        for account, txs in account_txs.items()
    }


def personalized_pagerank(
    graph: dict[str, list[str]],
    seeds: set[str],
    damping: float = 0.85,
    iterations: int = 20,
) -> dict[str, float]:
    if not seeds:
        return {}

    scores = {node: 1.0 / len(seeds) for node in seeds}
    base = (1.0 - damping) / len(seeds)

    for _ in range(iterations):
        next_scores = {node: base for node in seeds}
        for node, score in scores.items():
            neighbors = graph.get(node, ())
            if not neighbors:
                continue
            share = damping * score / len(neighbors)
            for neighbor in neighbors:
                next_scores[neighbor] = next_scores.get(neighbor, 0.0) + share
        scores = next_scores

    return scores
