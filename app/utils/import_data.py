from datetime import datetime

import pandas as pd
from passlib.context import CryptContext

from app import models
from app.database import Base, SessionLocal, engine

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain):
    return pwd_context.hash(plain)


def import_all():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Роли
    roles = ["Администратор", "Менеджер", "Авторизированный клиент"]
    for r in roles:
        db.add(models.Role(name=r))
    db.commit()

    # Пользователи
    df_users = pd.read_excel("data/user_import.xlsx", engine="openpyxl")
    for _, row in df_users.iterrows():
        role_name = row["Роль сотрудника"]
        role = db.query(models.Role).filter(models.Role.name == role_name).first()
        user = models.User(
            full_name=row["ФИО"],
            login=row["Логин"],
            password=hash_password(row["Пароль"]),
            role_id=role.id,
        )
        db.add(user)
    db.commit()

    # Пункты выдачи
    df_pickup = pd.read_excel(
        "data/Пункты выдачи_import.xlsx",
        engine="openpyxl",
        header=None,
        names=["address"],
    )
    for _, row in df_pickup.iterrows():
        db.add(models.PickupPoint(address=row["address"]))
    db.commit()

    # Товары
    df_prod = pd.read_excel("data/Tovar.xlsx", engine="openpyxl")
    for _, row in df_prod.iterrows():
        # путь к фото (если есть файл)
        photo = row.get("Фото", "")
        photo_path = f"uploads/{photo}" if photo and isinstance(photo, str) else None
        prod = models.Product(
            article=row["Артикул"],
            name=row["Наименование товара"],
            unit=row["Единица измерения"],
            price=row["Цена"],
            supplier=row["Поставщик"],
            manufacturer=row["Производитель"],
            category=row["Категория товара"],
            discount=(row["Действующая скидка"] if pd.notna(row["Действующая скидка"]) else 0),
            stock_quantity=(row["Кол-во на складе"] if pd.notna(row["Кол-во на складе"]) else 0),
            description=(row["Описание товара"] if pd.notna(row["Описание товара"]) else ""),
            photo_path=photo_path,
        )
        db.add(prod)
    db.commit()

    # Заказы
    df_orders = pd.read_excel("data/Заказ_import.xlsx", engine="openpyxl")  # .xls файл
    for _, row in df_orders.iterrows():
        # поиск пользователя по ФИО
        user = (
            db.query(models.User)
            .filter(models.User.full_name == row["ФИО авторизированного клиента"])
            .first()
        )
        if not user:
            continue
        # пункт выдачи по индексу (номеру)
        point_id = row["Адрес пункта выдачи"]
        point = db.query(models.PickupPoint).filter(models.PickupPoint.id == point_id).first()
        if not point:
            continue
        # даты
        try:
            order_date = pd.to_datetime(row["Дата заказа"], dayfirst=True).to_pydatetime()
        except Exception:
            order_date = datetime.now()
        try:
            delivery_date = pd.to_datetime(row["Дата доставки"], dayfirst=True).to_pydatetime()
        except Exception:
            delivery_date = None

        order = models.Order(
            order_code=str(row["Код для получения"]),
            order_date=order_date,
            delivery_date=delivery_date,
            status=row["Статус заказа"],
            user_id=user.id,
            pickup_point_id=point.id,
        )
        db.add(order)
        db.flush()

        # парсим артикулы: "А112Т4, 2, F635R4, 2"
        items_str = row["Артикул заказа"]
        # разбиваем по запятой, четные элементы - артикулы, нечетные - количества
        parts = [p.strip() for p in items_str.split(",")]
        i = 0
        while i < len(parts):
            if i + 1 < len(parts):
                art = parts[i]
                qty = int(parts[i + 1])
                product = db.query(models.Product).filter(models.Product.article == art).first()
                if product:
                    db.add(models.OrderItem(order_id=order.id, product_id=product.id, quantity=qty))
                i += 2
            else:
                break
    db.commit()
    db.close()
    print("Импорт завершён успешно.")


if __name__ == "__main__":
    import_all()
