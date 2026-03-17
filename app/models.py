from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    login = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(200), nullable=False)  # хэш пароля
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    role = relationship("Role", back_populates="users")
    orders = relationship("Order", back_populates="user")


class PickupPoint(Base):
    __tablename__ = "pickup_points"
    id = Column(Integer, primary_key=True, index=True)
    address = Column(String(300), nullable=False, unique=True)
    orders = relationship("Order", back_populates="pickup_point")


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    article = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    unit = Column(String(20), nullable=False, default="шт.")
    price = Column(Float, nullable=False)
    supplier = Column(String(100), nullable=False)
    manufacturer = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)
    discount = Column(Integer, default=0)  # скидка в процентах
    stock_quantity = Column(Integer, default=0)
    description = Column(Text)
    photo_path = Column(String(300))  # относительный путь в static/uploads

    order_items = relationship("OrderItem", back_populates="product")


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    order_code = Column(String(50), unique=True, nullable=False)  # "Код для получения"
    order_date = Column(DateTime, default=datetime.now)
    delivery_date = Column(DateTime, nullable=True)
    status = Column(String(50), default="Новый")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pickup_point_id = Column(Integer, ForeignKey("pickup_points.id"), nullable=False)

    user = relationship("User", back_populates="orders")
    pickup_point = relationship("PickupPoint", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)

    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")
