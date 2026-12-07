from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from src.app.transaction.model import TransactionTicket


class TransactionOrmRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_ticket_by_id(self, tx_id: str) -> TransactionTicket | None:
        query = select(TransactionTicket).where(TransactionTicket.tx_id == tx_id)

        return self._db.scalar(query)

    def create_ticket(self, tx_id: str) -> None:
        ticket = TransactionTicket(tx_id=tx_id, flagged_fraud=False, frozen=False, comment="")

        self._db.add(ticket)

    def delete_ticket(self, tx_id: str) -> None:
        self._db.execute(delete(TransactionTicket).where(TransactionTicket.tx_id == tx_id))