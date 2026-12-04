from sqlalchemy import select
from sqlalchemy.orm import Session

from src.app.transaction.model import TransactionTicket


class TransactionOrmRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_ticket_by_id(self, tx_id: str):
        query = select(TransactionTicket).where(TransactionTicket.tx_id == tx_id)

        return self._db.scalar(query)
