from typing import Annotated

from fastapi import Depends
from starlette.requests import Request

from src.app.account.service import AccountService


def create_service(request: Request):
    return AccountService(request.app.state.account_txs, request.app.state.minhash)


AccountServiceDep = Annotated[AccountService, Depends(create_service)]
