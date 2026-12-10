from src.app.data_structures.min_hash import MinHash
from src.app.transaction.dto import Transaction


class AccountService:
    def __init__(self, account_txs: dict[str, list[Transaction]], minhash: MinHash | None = None):
        self._account_txs = account_txs
        self._minhash = minhash

    def get_transactions(self, account: str) -> list[Transaction]:
        txs = self._account_txs.get(account)
        if not txs:
            raise KeyError(account)
        return txs

    def get_similar(self, account: str) -> list[tuple[str, float]]:
        if not self._minhash:
            return []
        return self._minhash.find_similar(account)
