from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session
from starlette.requests import Request

from src.app.dashboard.repository import DashboardOrmRepository
from src.app.dashboard.service import DashboardRepository, DashboardService
from src.app.database import get_db


def create_repo(db: Annotated[Session, Depends(get_db)]):
    return DashboardOrmRepository(db)


DashboardRepositoryDep = Annotated[DashboardRepository, Depends(create_repo)]


def create_service(request: Request, repo: DashboardRepositoryDep):
    return DashboardService(
        request.app.state.transactions,
        request.app.state.seg_tree,
        repo,
        request.app.state,
    )


DashboardServiceDep = Annotated[DashboardService, Depends(create_service)]
