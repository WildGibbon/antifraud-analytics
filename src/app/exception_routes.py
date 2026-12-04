import fastapi
from fastapi import HTTPException, FastAPI
from starlette.requests import Request
from starlette.responses import RedirectResponse

from src.app.auth.service import UnauthenticatedException, UnauthorizedException
from src.app.templates.templates import templates


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(UnauthenticatedException)
    def handle_exception(
            request: Request,
            exc: HTTPException
    ):
        return RedirectResponse(
            url="/login",
            status_code=302
        )

    @app.exception_handler(UnauthorizedException)
    def handle_exception(
            request: Request,
            exc: HTTPException
    ):
        return templates.TemplateResponse(
            name="unauthorized.html",
            request=request,
        )

    @app.exception_handler(404)
    def handle_exception(
            request: Request,
            exc: HTTPException
    ):
        return templates.TemplateResponse(
            name="not_found.html",
            request=request,
        )