import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://localhost/obuv")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "secret-key-dev")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    STATIC_DIR: str = "static"
    UPLOAD_DIR: str = "app/static/uploads"
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".gif"}


settings = Settings()
