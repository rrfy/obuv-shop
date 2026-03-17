from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app import models
from app.config import settings
from app.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token", auto_error=False)


def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Извлекает пользователя из JWT cookie или заголовка Authorization."""
    token = request.cookies.get("access_token")
    if not token:
        # если нет куки, пробуем заголовок (для API)
        auth = request.headers.get("Authorization")
        if auth and auth.startswith("Bearer "):
            token = auth.split(" ")[1]
    if not token:
        return None  # гость
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            return None
    except JWTError:
        return None
    user = db.query(models.User).filter(models.User.id == user_id).first()
    return user


def require_admin(current_user: models.User = Depends(get_current_user)):
    if not current_user or current_user.role.name != "Администратор":
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return current_user


def require_manager_or_admin(current_user: models.User = Depends(get_current_user)):
    if not current_user or current_user.role.name not in ("Менеджер", "Администратор"):
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return current_user


def require_authenticated(current_user: models.User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Необходима авторизация")
    return current_user
