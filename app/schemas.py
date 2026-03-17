from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, validator


# ---------- Product ----------
class ProductBase(BaseModel):
    article: str
    name: str
    unit: str = "шт."
    price: float
    supplier: str
    manufacturer: str
    category: str
    discount: int = 0
    stock_quantity: int = 0
    description: Optional[str] = None
    photo_path: Optional[str] = None

    @validator("price", "stock_quantity", "discount")
    def non_negative(cls, v):
        if v < 0:
            raise ValueError("Значение не может быть отрицательным")
        return v


class ProductCreate(ProductBase):
    pass


class ProductUpdate(ProductBase):
    pass


class Product(ProductBase):
    id: int

    class Config:
        from_attributes = True


# ---------- User ----------
class UserBase(BaseModel):
    full_name: str
    login: str
    role_id: int


class User(UserBase):
    id: int

    class Config:
        from_attributes = True


# ---------- Order ----------
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int


class OrderItemCreate(OrderItemBase):
    pass


class OrderItem(OrderItemBase):
    id: int
    order_id: int


class OrderBase(BaseModel):
    order_code: str
    order_date: datetime
    delivery_date: Optional[datetime] = None
    status: str = "Новый"
    user_id: int
    pickup_point_id: int


class OrderCreate(OrderBase):
    items: List[OrderItemCreate]


class OrderUpdate(OrderBase):
    items: List[OrderItemCreate]


class Order(OrderBase):
    id: int
    items: List[OrderItem] = []

    class Config:
        from_attributes = True


# ---------- Auth ----------
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None


class LoginForm(BaseModel):
    login: str
    password: str
