from datetime import datetime

from flask_login import UserMixin
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Column, DateTime, ForeignKey, Boolean

from app import db


# User
# UserMixin => Flask-Login automatically provides is_active, is_authenticated, is_anonymous, and get_id()
class User(UserMixin, db.Model):
	__tablename__ = 'users'
	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	full_name: Mapped[str] = mapped_column(String(150), nullable=False)
	email: Mapped[str] = mapped_column(String(150), nullable=False)
	password: Mapped[str] = mapped_column(String(255), nullable=False)
	is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
	updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
	deleted_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)