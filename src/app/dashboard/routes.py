from fastapi import APIRouter, Depends
from starlette.requests import Request
from starlette.responses import JSONResponse

from src.app.auth.dependencies import LoginServiceDep, require_session
from src.app.auth.service import UnauthenticatedException
from src.app.dashboard.dependencies import DashboardServiceDep
from src.app.templates.templates import templates

router = APIRouter()


@router.get("/dashboard", dependencies=[Depends(require_session)])
def get_dashboard(
    request: Request,
    service: DashboardServiceDep,
):
    data = service.get_dashboard()
    return templates.TemplateResponse(
        name="dashboard.html",
        request=request,
        context=data,
    )