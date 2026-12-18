from src.app.account.state import compute_pagerank_scores
from src.app.data_structures.min_hash import MinHash
from src.app.transaction.dto import Transaction


class AccountService:
    def __init__(
        self,
        account_txs: dict[str, list[Transaction]],
        minhash: MinHash | None = None,
        tx_anomaly: dict[str, tuple[int, float]] | None = None,
        account_graph: dict[str, list[str]] | None = None,
        tx_map=None,
        flagged_tx_ids: set[str] | None = None,
    ):
        self._account_txs = account_txs
        self._minhash = minhash
        self._tx_anomaly = tx_anomaly if tx_anomaly is not None else {}
        self._account_graph = account_graph
        self._tx_map = tx_map
        self._flagged_tx_ids = flagged_tx_ids if flagged_tx_ids is not None else set()
        self._scores_cache: dict[str, float] | None = None

    def _get_scores(self) -> dict[str, float]:
        if self._scores_cache is None:
            if self._account_graph is None or self._tx_map is None:
                self._scores_cache = {}
            else:
                self._scores_cache = compute_pagerank_scores(
                    self._account_graph,
                    self._tx_map,
                    self._flagged_tx_ids,
                )
        return self._scores_cache

    def get_transactions(self, account: str) -> list[Transaction]:
        txs = self._account_txs.get(account)
        if not txs:
            raise KeyError(account)
        return txs

    def get_similar(self, account: str) -> list[tuple[str, float]]:
        if not self._minhash:
            return []
        return self._minhash.find_similar(account)

    def get_tx_anomaly(self, tx_id: str) -> tuple[int, float]:
        return self._tx_anomaly.get(tx_id, (1, 0.0))

    def get_risk_score(self, account: str) -> float:
        return self._get_scores().get(account, 0.0)

    def get_fraud_related(self, limit: int = 15) -> dict:
        scores = self._get_scores()
        if not scores:
            return {"transactions": [], "accounts": []}

        seeds = set()
        for tx_id in self._flagged_tx_ids:
            try:
                tx = self._tx_map[tx_id]
                seeds.add(str(tx.nameOrig))
                seeds.add(str(tx.nameDest))
            except Exception:
                continue

        candidates = {}
        for acc in scores:
            for tx in self._account_txs.get(acc, ()):
                if tx.tx_id not in self._flagged_tx_ids:
                    candidates[tx.tx_id] = tx

        top_txs = sorted(
            (
                (
                    tx,
                    scores.get(str(tx.nameOrig), 0.0) + scores.get(str(tx.nameDest), 0.0),
                )
                for tx in candidates.values()
            ),
            key=lambda item: (item[1], item[0].amount),
            reverse=True,
        )[:limit]

        top_accounts = sorted(
            (
                (acc, score, len(self._account_txs.get(acc, ())))
                for acc, score in scores.items()
                if acc not in seeds and score > 0
            ),
            key=lambda item: item[1],
            reverse=True,
        )[:limit]

        return {"transactions": top_txs, "accounts": top_accounts}
