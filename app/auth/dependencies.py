from functools import wraps
from typing import Annotated

from fastapi import Depends
from starlette.requests import Request

from app.auth.model import User
from app.auth.repository import LoginRepository
from sqlalchemy.orm import Session

from app.auth.service import LoginService
from app.database import get_db


def create_repository(db: Annotated[Session, Depends(get_db)]):
    return LoginRepository(db)

LoginRepositoryDep = Annotated[LoginRepository, Depends(create_repository)]


def create_service(repo: LoginRepositoryDep):
    return LoginService(repo)

LoginServiceDep = Annotated[LoginService, Depends(create_service)]


def require_session(request: Request, service: LoginServiceDep):
    return service.get_user_require_session(request.cookies.get("session_id"))

RequireSessionUserDep = Annotated[User, Depends(require_session)]


def require_min_role(role: str):
    def handler(user: RequireSessionUserDep, service: LoginServiceDep):
        service.require_min_role(user, role)

    return handler