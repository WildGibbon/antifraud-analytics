from contextlib import asynccontextmanager

import fastapi
from fastapi import FastAPI
from starlette.requests import Request
from starlette.staticfiles import StaticFiles

from src.app.account.routes import router as account_router
from src.app.account.state import build_account_txs, build_minhash, build_pagerank_state
from src.app.auth.routes import router as auth_router
from src.app.dashboard.routes import router as dashboard_router
from src.app.dashboard.state import build_dashboard_static
from src.app.exception_routes import register_exception_handlers
from src.app.seed import seed
from src.app.templates.templates import templates
from src.app.transaction.routes import router as tx_router
from src.app.transaction.state import build_tx_anomalies, build_tx_state
from src.data import loader


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()

    txs = loader.load_transactions()

    app.state.transactions = txs
    app.state.tx_map, app.state.seg_tree = build_tx_state(txs)
    app.state.account_txs = build_account_txs(txs)
    app.state.minhash = build_minhash(app.state.account_txs)
    app.state.account_graph, app.state.account_scores = build_pagerank_state(
        app.state.account_txs,
        app.state.tx_map,
    )
    app.state.tx_anomaly = build_tx_anomalies(txs, app.state.account_txs)
    app.state.dashboard_static = build_dashboard_static(txs)

    yield


app = fastapi.FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="src/static"), name="static")

@app.get("/")
def root(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")


register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(tx_router)
app.include_router(dashboard_router)
app.include_router(account_router)
