import os
import uuid

import aiofiles
from fastapi import UploadFile
from PIL import Image

from app.config import settings


async def save_upload_image(file: UploadFile) -> str:
    """Сохраняет изображение, изменяет размер до 300x200, возвращает относительный путь."""
    # Генерируем уникальное имя
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise ValueError("Недопустимый формат файла")
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    # Сохраняем временно
    temp_path = file_path + ".tmp"
    async with aiofiles.open(temp_path, "wb") as f:
        content = await file.read()
        await f.write(content)

    # Изменяем размер
    try:
        with Image.open(temp_path) as img:
            img.thumbnail((300, 200))
            img.save(file_path, optimize=True)
    finally:
        os.remove(temp_path)

    # Возвращаем путь для БД (относительно static)
    return f"uploads/{filename}"


def delete_image(relative_path: str):
    """Удаляет файл изображения по относительному пути."""
    if not relative_path:
        return
    full_path = os.path.join(settings.STATIC_DIR, relative_path)
    if os.path.exists(full_path):
        os.remove(full_path)
