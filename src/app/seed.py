from sqlalchemy import func

from src.app.database import SessionLocal, engine, Base
from src.app.auth.model import User
from hashlib import sha256

from src.app.transaction.model import TransactionTicket


def seed():
    with SessionLocal() as db:
        Base.metadata.create_all(engine)
        users_count = db.scalar(func.count(User.id))

        if users_count == 0:
            seed_users = [
                User(name="ainur", password=sha256(b"123").hexdigest(), role="admin"),
                User(name="moder", password=sha256(b"123").hexdigest(), role="moderator"),
                User(name="usa", password=sha256(b"123").hexdigest(), role="user"),
            ]

            db.add_all(seed_users)

        ticket_count = db.scalar(func.count(TransactionTicket.tx_id))

        if ticket_count == 0:
            seed_tickets = [
                TransactionTicket(tx_id="TX_0", flagged_fraud=True, frozen=True, comment="позор бро")
            ]

            db.add_all(seed_tickets)

        db.commit()


if __name__ == "__main__":
    seed()