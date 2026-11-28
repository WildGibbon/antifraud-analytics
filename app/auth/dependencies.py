from typing import Annotated

from fastapi import Depends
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