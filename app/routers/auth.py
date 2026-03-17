from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Form, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app import models
from app.config import settings
from app.database import get_db

router = APIRouter()
templates = Jinja2Templates(directory="templates")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta = timedelta(hours=24)):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login")
async def login(
    response: Response,
    db: Session = Depends(get_db),
    login: str = Form(...),
    password: str = Form(...),
):
    user = db.query(models.User).filter(models.User.login == login).first()
    if not user or not verify_password(password, user.password):
        return templates.TemplateResponse(
            "login.html", {"request": {}, "error": "Неверный логин или пароль"}
        )
    access_token = create_access_token(data={"sub": str(user.id)})
    response = RedirectResponse(url="/products", status_code=302)
    response.set_cookie(key="access_token", value=access_token, httponly=True)
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/auth/login")
    response.delete_cookie("access_token")
    return response


@router.get("/guest")
async def guest_login():
    response = RedirectResponse(url="/products")
    response.delete_cookie("access_token")
    return response
