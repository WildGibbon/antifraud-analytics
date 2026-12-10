from src.app.transaction.dto import Transaction


class AccountService:
    def __init__(self, account_txs: dict[str, list[Transaction]]):
        self._account_txs = account_txs

    def get_transactions(self, account: str) -> list[Transaction]:
        txs = self._account_txs.get(account)
        if not txs:
            raise KeyError(account)
        return txs
