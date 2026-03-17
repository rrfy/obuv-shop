from datetime import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session, joinedload

from app import dependencies, models
from app.database import get_db

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def order_list(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(dependencies.require_manager_or_admin),
):
    orders = (
        db.query(models.Order)
        .options(
            joinedload(models.Order.user),
            joinedload(models.Order.pickup_point),
            joinedload(models.Order.items).joinedload(models.OrderItem.product),
        )
        .all()
    )
    return templates.TemplateResponse(
        "orders.html", {"request": request, "orders": orders, "user": current_user}
    )


@router.get("/add", response_class=HTMLResponse)
async def add_order_form(
    request: Request,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
):
    # для выпадающих списков
    users = db.query(models.User).filter(models.User.role.has(name="Авторизированный клиент")).all()
    points = db.query(models.PickupPoint).all()
    products = db.query(models.Product).all()
    return templates.TemplateResponse(
        "order_form.html",
        {
            "request": request,
            "order": None,
            "users": users,
            "points": points,
            "products": products,
        },
    )


@router.post("/add")
async def add_order(
    request: Request,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
    # поля формы (нужно много полей, для простоты используем ручной парсинг)
    # но в реальности надо использовать Pydantic, но для примера упростим
    order_code: str = Form(...),
    order_date: str = Form(...),
    delivery_date: str = Form(""),
    status: str = Form(...),
    user_id: int = Form(...),
    pickup_point_id: int = Form(...),
    # items: ожидаем строку вида "product_id:quantity,product_id:quantity"
    items_str: str = Form(...),
):
    # парсим даты
    try:
        order_date_dt = datetime.strptime(order_date, "%Y-%m-%d")
        delivery_date_dt = datetime.strptime(delivery_date, "%Y-%m-%d") if delivery_date else None
    except ValueError:
        raise HTTPException(400, "Неверный формат даты")
    # создаём заказ
    new_order = models.Order(
        order_code=order_code,
        order_date=order_date_dt,
        delivery_date=delivery_date_dt,
        status=status,
        user_id=user_id,
        pickup_point_id=pickup_point_id,
    )
    db.add(new_order)
    db.flush()  # чтобы получить id
    # парсим items_str
    items = []
    for part in items_str.split(","):
        if not part.strip():
            continue
        try:
            prod_id, qty = part.strip().split(":")
            items.append(
                models.OrderItem(order_id=new_order.id, product_id=int(prod_id), quantity=int(qty))
            )
        except Exception:
            raise HTTPException(400, f"Неверный формат элемента заказа: {part}")
    db.add_all(items)
    db.commit()
    return RedirectResponse(url="/orders", status_code=302)


# Аналогично редактирование и удаление
@router.get("/edit/{order_id}", response_class=HTMLResponse)
async def edit_order_form(
    request: Request,
    order_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(404)
    users = db.query(models.User).filter(models.User.role.has(name="Авторизированный клиент")).all()
    points = db.query(models.PickupPoint).all()
    products = db.query(models.Product).all()
    return templates.TemplateResponse(
        "order_form.html",
        {
            "request": request,
            "order": order,
            "users": users,
            "points": points,
            "products": products,
        },
    )


@router.post("/edit/{order_id}")
async def edit_order(
    order_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
    order_code: str = Form(...),
    order_date: str = Form(...),
    delivery_date: str = Form(""),
    status: str = Form(...),
    user_id: int = Form(...),
    pickup_point_id: int = Form(...),
    items_str: str = Form(...),
):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(404)
    # удаляем старые позиции
    db.query(models.OrderItem).filter(models.OrderItem.order_id == order_id).delete()
    # обновляем поля
    order.order_code = order_code
    order.order_date = datetime.strptime(order_date, "%Y-%m-%d")
    order.delivery_date = datetime.strptime(delivery_date, "%Y-%m-%d") if delivery_date else None
    order.status = status
    order.user_id = user_id
    order.pickup_point_id = pickup_point_id
    # добавляем новые items
    for part in items_str.split(","):
        if not part.strip():
            continue
        prod_id, qty = part.strip().split(":")
        item = models.OrderItem(order_id=order_id, product_id=int(prod_id), quantity=int(qty))
        db.add(item)
    db.commit()
    return RedirectResponse(url="/orders", status_code=302)


@router.post("/delete/{order_id}")
async def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(404)
    db.delete(order)  # каскадное удаление items из-за cascade
    db.commit()
    return RedirectResponse(url="/orders", status_code=302)
