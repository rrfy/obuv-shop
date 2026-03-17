import os

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.database import Base, engine
from app.routers import auth, orders, products

# Создание таблиц (в dev среде, в production лучше через alembic)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Обувь-Shop", version="1.0")

# Монтируем статику
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=settings.STATIC_DIR), name="static")

# Подключаем шаблоны
templates = Jinja2Templates(directory="templates")

# Роутеры
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(orders.router, prefix="/orders", tags=["orders"])


@app.get("/")
async def root():
    return RedirectResponse(url="/auth/login")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return RedirectResponse(url="/static/favicon.ico")
