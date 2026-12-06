from contextlib import asynccontextmanager

from sqlalchemy import select

from src.app.data_structures.hash_map import HashMap
from src.app.database import SessionLocal
from src.app.exception_routes import register_exception_handlers

import fastapi
from fastapi import FastAPI
from src.app.seed import seed
from src.app.auth.routes import router as auth_router
from src.app.transaction.dto import Transaction
from src.app.transaction.model import TransactionTicket
from src.app.transaction.routes import router as tx_router
from src.app.templates.templates import templates
from starlette.requests import Request
from src.data import loader

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()
    app.state.transactions = loader.load_transactions()
    app.state.tx_map = HashMap()

    for tx in app.state.transactions:
        app.state.tx_map[tx.tx_id] = tx

    """
    with SessionLocal() as db:
        tickets = db.scalars(select(TransactionTicket))

        for ticket in tickets:
            tx_with_ticket : Transaction = app.state.tx_map[ticket.tx_id]

            tx_with_ticket.comment = ticket.comment
            tx_with_ticket.isFrozen = ticket.frozen
            tx_with_ticket.isFlaggedFraud = ticket.flagged_fraud
            tx_with_ticket.has_ticket = True
"""
    yield

app = fastapi.FastAPI(lifespan=lifespan)
@app.get("/")
def root(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(tx_router)

