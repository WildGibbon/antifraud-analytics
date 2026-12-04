from src.app.auth.model import User, Session as UserSession
from sqlalchemy.orm import Session as OrmSession
from sqlalchemy import select, delete


class LoginRepository:
    def __init__(self, db: OrmSession):
        self._db = db

    def get_user_by_login(self, login: str | None):
        query = select(User).where(User.name == login)

        return self._db.scalar(query)

    def insert_session(self, user_id: int, session_id: str):
        session = UserSession(id=session_id, user_id=user_id)
        self._db.add(session)
        self._db.commit()

    def get_user_by_session(self, session_id: str | None):
        query = select(User).join(UserSession).where(UserSession.id == session_id)

        return self._db.scalar(query)

    def delete_session(self, session_id: str):
        self._db.execute(delete(UserSession).where(UserSession.id == session_id))
        self._db.commit()
