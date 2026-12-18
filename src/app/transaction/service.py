from typing import Protocol, List

from src.app.data_structures import binary_search
from src.app.data_structures.segment_tree import SegmentTree
from src.app.transaction.dto import Transaction
from src.app.transaction.model import TransactionTicket


class TicketRepository(Protocol):
    def get_ticket_by_id(self, tx_id: str) -> TransactionTicket | None:
        ...

    def create_ticket(self, tx_id: str) -> None:
        ...

    def delete_ticket(self, tx_id: str) -> None:
        ...


class TransactionService:
    def __init__(
            self,
            transactions_map,
            repo: TicketRepository,
            seg_tree: SegmentTree,
            transactions: List[Transaction],
            tx_anomaly: dict[str, tuple[int, float]] | None = None
    ):
        self._transactions_map = transactions_map
        self._repo = repo
        self._seg_tree = seg_tree
        self._transactions = transactions
        self._tx_anomaly = tx_anomaly if tx_anomaly is not None else {}

    def get_transaction(self, tx_id: str) -> Transaction:
        return self._transactions_map[tx_id]

    def get_anomaly(self, tx_id: str) -> tuple[int, float]:
        return self._tx_anomaly.get(tx_id, (1, 0.0))

    def get_ticket(self, tx_id: str) -> TransactionTicket | None:
        return self._repo.get_ticket_by_id(tx_id)

    def update_ticket(self, tx_id: str, frozen: bool, flagged_fraud: bool, comment: str) -> None:
        ticket = self._repo.get_ticket_by_id(tx_id)
        ticket.frozen = frozen
        ticket.flagged_fraud = flagged_fraud
        ticket.comment = comment

        edited_transaction = self.get_transaction(tx_id)

        if frozen:
            self._seg_tree.update(edited_transaction.row_id, 0)
        else:
            self._seg_tree.update(edited_transaction.row_id, edited_transaction.amount)

    def create_ticket(self, tx_id: str) -> None:
        self._repo.create_ticket(tx_id)

    def delete_ticket(self, tx_id: str) -> None:
        edited_transaction = self.get_transaction(tx_id)

        self._seg_tree.update(edited_transaction.row_id, edited_transaction.amount)
        self._repo.delete_ticket(tx_id)

    def get_sum_on_steps(self, start_step: int, end_step: int) -> int:
        def left_check(x):
            return self._transactions[x].step >= start_step

        def right_check(x):
            return self._transactions[x].step <= end_step

        start_row_id = binary_search.get_first_true(left_check, 0, len(self._transactions))
        end_row_id = binary_search.get_last_true(right_check, 0, len(self._transactions))
        print(start_row_id, end_row_id)

        return self._seg_tree.query(start_row_id, end_row_id)

    def get_min_step(self):
        return self._transactions[0].step

    def get_max_step(self):
        return self._transactions[-1].step
