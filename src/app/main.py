from contextlib import asynccontextmanager
from src.app.exception_routes import register_exception_handlers

import fastapi
from fastapi import FastAPI
from src.app.seed import seed
from src.app.auth.routes import router as auth_router
from src.app.transaction.routes import router as tx_router
from src.app.templates.templates import templates
from starlette.requests import Request
from src.data import loader

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed()
    app.state.transactions = loader.load_transactions()
    app.state.tx_map = loader.load_hashmap("tx_id")

    yield

app = fastapi.FastAPI(lifespan=lifespan)
@app.get("/")
def root(request: Request):
    return templates.TemplateResponse(request=request, name="main.html")

register_exception_handlers(app)
app.include_router(auth_router)
app.include_router(tx_router)

