from typing import Protocol

from src.app.transaction.dto import Transaction
from src.app.transaction.model import TransactionTicket


class TransactionRepository(Protocol):
    def get_ticket_by_id(self, tx_id: str) -> TransactionTicket | None:
        ...


class TransactionService:
    def __init__(self, transactions_map, repo: TransactionRepository):
        self._transactions_map = transactions_map
        self._repo = repo

    def get_transaction(self, tx_id) -> Transaction:
        transaction: Transaction = self._transactions_map[tx_id]
        ticket = self._repo.get_ticket_by_id(tx_id)

        if ticket:
            transaction.isFlaggedFraud = ticket.flagged_fraud
            transaction.comment = ticket.comment
            transaction.isFrozen = ticket.frozen

        return transaction