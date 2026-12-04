import secrets

from src.app.auth.model import User
from src.app.auth.repository import LoginRepository
from hashlib import sha256


class UnauthorizedException(Exception):
    pass

class UnauthenticatedException(Exception):
    pass


class LoginService:
    def __init__(self, repo: LoginRepository):
        self._repo = repo

    def check_user_password(self, login: str, password: str):
        user = self._repo.get_user_by_login(login)
        password_digest = sha256(password.encode()).hexdigest()

        if user is None:
            return False

        return user.password == password_digest

    def get_new_session(self, login: str):
        user = self._repo.get_user_by_login(login)
        session_token = secrets.token_hex(16)

        self._repo.insert_session(user.id, session_token)

        return session_token

    def delete_session(self, session_token: str):
        self._repo.delete_session(session_token)

    
    def get_user_require_session(self, session_id: str | None):
        user = self._repo.get_user_by_session(session_id)
    
        if user is None:
            raise UnauthenticatedException()
    
        return user

    def require_min_role(self, user: User, role: str):
        privilege = {
            "user": 1,
            "moderator": 2,
            "admin": 3,
        }

        if privilege[user.role] < privilege[role]:
            raise UnauthorizedException()