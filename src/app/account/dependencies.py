from typing import Annotated

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request

from src.app.account.service import AccountService
from src.app.database import get_db
from src.app.transaction.model import TransactionTicket


def create_service(request: Request, db: Annotated[Session, Depends(get_db)]):
    flagged_tx_ids = set(
        db.scalars(
            select(TransactionTicket.tx_id).where(TransactionTicket.flagged_fraud == True)
        ).all()
    )
    return AccountService(
        request.app.state.account_txs,
        request.app.state.minhash,
        request.app.state.tx_anomaly,
        request.app.state.account_graph,
        request.app.state.tx_map,
        flagged_tx_ids,
    )


AccountServiceDep = Annotated[AccountService, Depends(create_service)]
