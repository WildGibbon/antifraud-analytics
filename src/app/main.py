from collections import defaultdict
from contextlib import asynccontextmanager

from sqlalchemy import select

from src.app.data_structures.hash_map import HashMap
from src.app.data_structures.min_hash import MinHash
from src.app.data_structures.segment_tree import SegmentTree
from src.app.database import SessionLocal
from src.app.exception_routes import register_exception_handlers

import fastapi
from fastapi import FastAPI
from src.app.seed import seed
from src.app.auth.routes import router as auth_router
from src.app.dashboard.routes import router as dashboard_router
from src.app.dashboard.service import build_dashboard_static
from src.app.transaction.model import TransactionTicket
from src.app.transaction.routes import router as tx_router
from src.app.account.routes import router as account_router
from src.app.templates.templates import templates
from starlette.requests import Request
from src.data import loader

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()

    app.state.transactions = loader.load_transactions()
    app.state.tx_map = HashMap()
    app.state.seg_tree = SegmentTree(
        [tx.amount for tx in app.state.transactions],
        lambda x, y: x + y,
        0
    )

    app.state.account_txs = defaultdict(list)
    app.state.min_hash = MinHash()

    for tx in app.state.transactions:
        app.state.tx_map[tx.tx_id] = tx
        orig = str(tx.nameOrig)
        dest = str(tx.nameDest)
        app.state.account_txs[orig].append(tx)
        if dest != orig:
            app.state.account_txs[dest].append(tx)


    with SessionLocal() as db:
        tickets = db.scalars(select(TransactionTicket))
        for ticket in tickets:
            if ticket.frozen:
                tx_with_ticket = app.state.tx_map[ticket.tx_id]
                app.state.seg_tree.update(tx_with_ticket.row_id, 0)

    app.state.dashboard_static = build_dashboard_static(app.state.transactions)

    app.state.minhash = MinHash()
    for account, txs in app.state.account_txs.items():
        neighbors = {
            str(tx.nameDest) if str(tx.nameOrig) == account else str(tx.nameOrig)
            for tx in txs
        }
        if len(neighbors) >= 2:
            app.state.minhash.add(account, neighbors)

    yield

app = fastapi.FastAPI(lifespan=lifespan)

@app.get("/")
def root(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(tx_router)
app.include_router(dashboard_router)
app.include_router(account_router)
