from sqlalchemy import Column, Integer, Float, String, Text, Boolean, ForeignKey, Enum, Date, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from eapp import db
from enum import Enum as RoleEnum
from flask_login import UserMixin
from datetime import datetime, date


class BaseModel(db.Model):
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class UserRoleEnum(RoleEnum):
    ADMIN = 1  # Quản trị viên
    USER = 2   # Giáo viên


class GenderEnum(RoleEnum):
    MALE = "Nam"
    FEMALE = "Nữ"


class User(BaseModel, UserMixin):
    name = Column(String(50), nullable=False)
    username = Column(String(50), nullable=False, unique=True)
    password = Column(String(255), nullable=False)
    user_role = Column(Enum(UserRoleEnum), default=UserRoleEnum.USER)
    health_records = relationship('HealthRecord', backref='teacher', lazy=True)
    invoices = relationship('TuitionInvoice', backref='cashier', lazy=True)

    def __str__(self):
        return self.name


class Regulation(BaseModel):
    """Yêu cầu 5: Thay đổi quy định"""
    base_tuition = Column(Float, nullable=False, default=1500000)
    meal_fee_per_day = Column(Float, nullable=False, default=25000)
    max_children_per_class = Column(Integer, nullable=False, default=25)
    fever_threshold = Column(Float, nullable=False, default=37.5)


class Classroom(BaseModel):
    name = Column(String(100), nullable=False, unique=True)
    teacher_name = Column(String(100))
    children = relationship('Child', backref='classroom', lazy=True)

    def __str__(self):
        return self.name


class Child(BaseModel):
    """Yêu cầu 1: Danh sách trẻ"""
    full_name = Column(String(120), nullable=False)
    birth_date = Column(Date, nullable=False)
    gender = Column(Enum(GenderEnum), nullable=False)
    parent_name = Column(String(120), nullable=False)
    parent_phone = Column(String(20), nullable=False)
    classroom_id = Column(Integer, ForeignKey(Classroom.id), nullable=False)
    health_records = relationship('HealthRecord', backref='child', lazy=True, cascade='all, delete-orphan')
    invoices = relationship('TuitionInvoice', backref='child', lazy=True, cascade='all, delete-orphan')

    def __str__(self):
        return self.full_name


class HealthRecord(BaseModel):
    """Yêu cầu 2: Sức khoẻ hàng ngày"""
    child_id = Column(Integer, ForeignKey(Child.id), nullable=False)
    recorded_by = Column(Integer, ForeignKey(User.id), nullable=True)
    record_date = Column(Date, nullable=False, default=date.today)
    weight = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    is_fever = Column(Boolean, default=False)
    note = Column(Text)


class TuitionInvoice(BaseModel):
    """Yêu cầu 3: Thu học phí"""
    __table_args__ = (UniqueConstraint('child_id', 'month', 'year', name='uq_child_month_year'),)
    invoice_code = Column(String(30), unique=True, nullable=False)
    child_id = Column(Integer, ForeignKey(Child.id), nullable=False)
    created_by = Column(Integer, ForeignKey(User.id), nullable=True)
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)
    base_tuition = Column(Float, nullable=False)
    meal_days = Column(Integer, default=0)
    meal_fee_per_day = Column(Float, default=25000)
    meal_total = Column(Float, default=0)
    total_amount = Column(Float, nullable=False)
    payment_date = Column(DateTime, default=datetime.now)
    note = Column(Text)
