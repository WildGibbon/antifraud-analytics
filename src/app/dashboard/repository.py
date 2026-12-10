from sqlalchemy import func, select
from sqlalchemy.orm import Session

from src.app.transaction.model import TransactionTicket


class DashboardOrmRepository:
    def __init__(self, db: Session):
        self._db = db

    def get_tickets_count(self) -> int:
        return self._db.scalar(select(func.count()).select_from(TransactionTicket)) or 0

    def get_frozen_count(self) -> int:
        query = select(func.count()).select_from(TransactionTicket).where(TransactionTicket.frozen == True)
        return self._db.scalar(query) or 0

    def get_frozen_tx_ids(self) -> set[str]:
        query = select(TransactionTicket.tx_id).where(TransactionTicket.frozen == True)
        return set(self._db.scalars(query).all())
