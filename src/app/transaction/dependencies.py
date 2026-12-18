from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from starlette.requests import Request

from src.app.database import get_db
from src.app.transaction.repository import TransactionOrmRepository
from src.app.transaction.service import TransactionService, TicketRepository


def create_repo(db: Annotated[Session, Depends(get_db)]):
    return TransactionOrmRepository(db)

TransactionRepositoryDep = Annotated[TicketRepository, Depends(create_repo)]

def create_service(request: Request, repo: TransactionRepositoryDep):
    return TransactionService(
        request.app.state.tx_map,
        repo,
        request.app.state.seg_tree,
        request.app.state.transactions,
        request.app.state.tx_anomaly,
    )

TransactionServiceDep = Annotated[TransactionService, Depends(create_service)]
