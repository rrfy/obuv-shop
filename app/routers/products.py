from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app import dependencies, models
from app.database import get_db
from app.utils.image_handler import delete_image, save_upload_image

router = APIRouter()
templates = Jinja2Templates(directory="templates")


def get_suppliers(db: Session):
    return [
        s[0]
        for s in db.query(models.Product.supplier)
        .distinct()
        .order_by(models.Product.supplier)
        .all()
    ]


@router.get("/", response_class=HTMLResponse)
async def product_list(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(dependencies.get_current_user),
    search: str = "",
    supplier: str = "",
    sort: str = "",  # stock_asc, stock_desc
):
    query = db.query(models.Product)
    # Поиск по текстовым полям (для менеджера/админа)
    if current_user and current_user.role.name in ("Менеджер", "Администратор"):
        if search:
            query = query.filter(
                or_(
                    models.Product.name.ilike(f"%{search}%"),
                    models.Product.description.ilike(f"%{search}%"),
                    models.Product.supplier.ilike(f"%{search}%"),
                    models.Product.manufacturer.ilike(f"%{search}%"),
                    models.Product.category.ilike(f"%{search}%"),
                )
            )
        if supplier and supplier != "Все поставщики":
            query = query.filter(models.Product.supplier == supplier)
        if sort == "stock_asc":
            query = query.order_by(models.Product.stock_quantity.asc())
        elif sort == "stock_desc":
            query = query.order_by(models.Product.stock_quantity.desc())
    products = query.all()
    suppliers = (
        get_suppliers(db)
        if current_user and current_user.role.name in ("Менеджер", "Администратор")
        else []
    )
    return templates.TemplateResponse(
        "products.html",
        {
            "request": request,
            "products": products,
            "user": current_user,
            "search": search,
            "supplier": supplier,
            "suppliers": suppliers,
            "sort": sort,
        },
    )


@router.get("/add", response_class=HTMLResponse)
async def add_product_form(
    request: Request, admin: models.User = Depends(dependencies.require_admin)
):
    return templates.TemplateResponse("product_form.html", {"request": request, "product": None})


@router.post("/add")
async def add_product(
    request: Request,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
    article: str = Form(...),
    name: str = Form(...),
    unit: str = Form(...),
    price: float = Form(...),
    supplier: str = Form(...),
    manufacturer: str = Form(...),
    category: str = Form(...),
    discount: int = Form(0),
    stock_quantity: int = Form(0),
    description: str = Form(""),
    photo: UploadFile = File(None),
):
    # Валидация на отрицательные значения
    if price < 0 or stock_quantity < 0 or discount < 0:
        raise HTTPException(400, "Цена, количество и скидка не могут быть отрицательными")
    # Сохранение фото
    photo_path = None
    if photo and photo.filename:
        photo_path = await save_upload_image(photo)
    new_product = models.Product(
        article=article,
        name=name,
        unit=unit,
        price=price,
        supplier=supplier,
        manufacturer=manufacturer,
        category=category,
        discount=discount,
        stock_quantity=stock_quantity,
        description=description,
        photo_path=photo_path,
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return RedirectResponse(url="/products", status_code=302)


@router.get("/edit/{product_id}", response_class=HTMLResponse)
async def edit_product_form(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Товар не найден")
    return templates.TemplateResponse("product_form.html", {"request": request, "product": product})


@router.post("/edit/{product_id}")
async def edit_product(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
    article: str = Form(...),
    name: str = Form(...),
    unit: str = Form(...),
    price: float = Form(...),
    supplier: str = Form(...),
    manufacturer: str = Form(...),
    category: str = Form(...),
    discount: int = Form(0),
    stock_quantity: int = Form(0),
    description: str = Form(""),
    photo: UploadFile = File(None),
):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Товар не найден")
    # проверка отрицательных
    if price < 0 or stock_quantity < 0 or discount < 0:
        raise HTTPException(400, "Цена, количество и скидка не могут быть отрицательными")
    # обновление фото
    if photo and photo.filename:
        # удаляем старое
        if product.photo_path:
            delete_image(product.photo_path)
        new_path = await save_upload_image(photo)
        product.photo_path = new_path
    # обновляем поля
    product.article = article
    product.name = name
    product.unit = unit
    product.price = price
    product.supplier = supplier
    product.manufacturer = manufacturer
    product.category = category
    product.discount = discount
    product.stock_quantity = stock_quantity
    product.description = description
    db.commit()
    return RedirectResponse(url="/products", status_code=302)


@router.post("/delete/{product_id}")
async def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(dependencies.require_admin),
):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(404, "Товар не найден")
    # Проверяем, есть ли заказы с этим товаром
    if product.order_items:
        raise HTTPException(400, "Нельзя удалить товар, который присутствует в заказах")
    # удаляем фото
    if product.photo_path:
        delete_image(product.photo_path)
    db.delete(product)
    db.commit()
    return RedirectResponse(url="/products", status_code=302)
