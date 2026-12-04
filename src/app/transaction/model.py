from sqlalchemy.orm import mapped_column, Mapped

from src.app.database import Base


class TransactionTicket(Base):
    __tablename__ = "tickets"

    tx_id: Mapped[str] = mapped_column(primary_key=True)
    flagged_fraud: Mapped[bool]
    frozen: Mapped[bool]
    comment: Mapped[str]
