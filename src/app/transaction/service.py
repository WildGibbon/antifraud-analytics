from typing import Protocol

from src.app.transaction.dto import Transaction
from src.app.transaction.model import TransactionTicket


class TicketRepository(Protocol):
    def get_ticket_by_id(self, tx_id: str) -> TransactionTicket | None:
        ...

    def create_ticket(self, tx_id: str) -> None:
        ...


class TransactionService:
    def __init__(self, transactions_map, repo: TicketRepository):
        self._transactions_map = transactions_map
        self._repo = repo

    def get_transaction(self, tx_id: str) -> Transaction:
        return self._transactions_map[tx_id]

    def get_ticket(self, tx_id: str) -> TransactionTicket | None:
        return self._repo.get_ticket_by_id(tx_id)

    def update_ticket(self, tx_id: str, frozen: bool, flagged_fraud: bool, comment: str) -> None:
        ticket = self._repo.get_ticket_by_id(tx_id)
        ticket.frozen = frozen
        ticket.flagged_fraud = flagged_fraud
        ticket.comment = comment

    def create_ticket(self, tx_id: str) -> None:
        self._repo.create_ticket(tx_id)