import enum
import os
from datetime import datetime
from decimal import Decimal

from flask_login import UserMixin
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Relationship
from sqlalchemy import Integer, String, Column, DateTime, ForeignKey, Boolean, Text, Numeric, JSON, Enum as SQLEnum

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
	updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, onupdate=datetime.now)
	deleted_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

	# Relationships
	wishlist_items = relationship("Wishlist", back_populates="user")
	addresses = relationship("Address", back_populates='user', cascade="all, delete-orphan", order_by="desc(Address.is_default)")


# Category
class Category(db.Model):
	__tablename__ = 'categories'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	name: Mapped[str] = mapped_column(String(150), nullable=False)
	slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
	image: Mapped[str] = mapped_column(String(255), nullable=True)
	banner_image: Mapped[str] = mapped_column(String(255), nullable=True)
	banner_content: Mapped[str] = mapped_column(Text, nullable=True)
	banner_shop_button: Mapped[str] = mapped_column(String(255), nullable=True)
	short_description: Mapped[str] = mapped_column(Text, nullable=True)
	description: Mapped[str] = mapped_column(Text, nullable=True)

	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
	updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, onupdate=datetime.now)
	deleted_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

	# Relationships
	products = relationship("Product", back_populates="category")


# Product
class Product(db.Model):
	__tablename__ = 'products'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	category_id: Mapped[int] = mapped_column(Integer, ForeignKey('categories.id'), nullable=False)

	name: Mapped[str] = mapped_column(String(150), nullable=False)
	slug: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)

	# Price
	price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
	compare_at_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)

	main_image: Mapped[str] = mapped_column(String(255), nullable=True)

	# Descriptions & Tabs ("Details" and "Shipping")
	short_description: Mapped[str] = mapped_column(Text, nullable=True)
	description: Mapped[str] = mapped_column(Text, nullable=True)
	shipping_info: Mapped[str] = mapped_column(Text, nullable=True)

	is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
	updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, onupdate=datetime.now)
	deleted_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

	# Relationships
	category = relationship("Category", back_populates="products")
	images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
	variants = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
	product_reviews = relationship("ProductReview", back_populates="product", cascade="all, delete-orphan")


# Product Image
class ProductImage(db.Model):
	__tablename__ = 'product_images'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=False)
	image: Mapped[str] = mapped_column(String(255), nullable=False)
	sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

	# Relationship
	product = Relationship("Product", back_populates="images")


# Product Variants
class ProductVariant(db.Model):
	__tablename__ = 'product_variants'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=False)
	size: Mapped[str] = mapped_column(String(20), nullable=False)  # e.g., "S", "M", "L", "XL"

	# Relationship
	product = Relationship("Product", back_populates="variants")


# Product Variants
class ProductReview(db.Model):
	__tablename__ = 'product_reviews'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=False)
	user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

	rating: Mapped[int] = mapped_column(Integer, nullable=False)  # 1 to 5
	comment: Mapped[str] = mapped_column(Text, nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

	# Relationship
	product = relationship("Product", back_populates="product_reviews")
	author = Relationship("User")


# Wishlist
class Wishlist(db.Model):
	__tablename__ = 'wishlists'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
	product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=False)
	variant_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("product_variants.id"), nullable=True)
	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

	# Relationships
	user = relationship("User", back_populates="wishlist_items")
	variant = relationship("ProductVariant")
	product = relationship("Product")


# Cart
class Cart(db.Model):
	__tablename__ = 'carts'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	session_id = db.Column(db.String(100), nullable=True, index=True)
	user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=True, index=True)
	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

	# Relationship
	user = relationship("User")
	items = relationship('CartItem', back_populates='cart', cascade="all, delete-orphan")

	# @property methods automatically calculate totals on the fly whenever you access them
	@property
	def subtotal(self):
		return sum(item.total_price for item in self.items)

	@property
	def total_items(self):
		return sum(item.quantity for item in self.items)

	@property
	def shipping_cost(self):
		threshold = Decimal(os.environ.get("FREE_SHIPPING_THRESHOLD"))
		shipping_amount = Decimal(os.environ.get("SHIPPING_AMOUNT"))

		return Decimal("0.00") if self.subtotal > threshold else shipping_amount

	@property
	def grand_total(self):
		return self.subtotal + self.shipping_cost


# Cart Items
class CartItem(db.Model):
	__tablename__ = 'cart_items'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	cart_id: Mapped[int] = mapped_column(Integer, ForeignKey("carts.id"), nullable=False)
	product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=False)
	variant_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("product_variants.id"), nullable=True)
	quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

	# Relationship
	cart = relationship('Cart', back_populates='items')
	product = relationship("Product")
	variant = relationship("ProductVariant")

	# @property methods automatically calculate totals on the fly whenever you access them
	@property
	def total_price(self):
		return self.product.price * self.quantity


# Address
class Address(db.Model):
	__tablename__ = 'addresses'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

	full_name: Mapped[str] = mapped_column(String(150), nullable=False)
	email: Mapped[str] = mapped_column(String(250), nullable=False)
	phone: Mapped[str] = mapped_column(String(30), nullable=True)
	address_line1: Mapped[str] = mapped_column(String(255), nullable=False)
	address_line2: Mapped[str] = mapped_column(String(255), nullable=True)
	city: Mapped[str] = mapped_column(String(100), nullable=False)
	state: Mapped[str] = mapped_column(String(100), nullable=False)
	zip_code: Mapped[str] = mapped_column(String(20), nullable=False)
	country: Mapped[str] = mapped_column(String(100), nullable=False)
	is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

	# Relationship
	user = relationship("User", back_populates='addresses')


# Order
class OrderStatus(enum.Enum):
	PENDING = "pending"
	PROCESSING = "processing"
	SHIPPED = "shipped"
	DELIVERED = "delivered"
	CANCELLED = "cancelled"


class PaymentStatus(enum.Enum):
	UNPAID = "unpaid"
	PAID = "paid"
	FAILED = "failed"
	REFUNDED = "refunded"


class Order(db.Model):
	__tablename__ = 'orders'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	order_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)  # e.g., "ORD-20261210-0001"
	user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

	# Snapshot of shipping address & contact details at time of order (JSON)
	# Example: {"full_name": "...", "email": "...", "phone": "..."}
	shipping_address: Mapped[dict] = mapped_column(JSON, nullable=True)
	order_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

	# Financials (locked at time of checkout)
	subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
	shipping_cost: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
	grand_total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

	status: Mapped[OrderStatus] = mapped_column(
		SQLEnum(OrderStatus, values_callable=lambda obj: [e.value for e in obj]),
		default=OrderStatus.PENDING,
		nullable=False
	)
	payment_status: Mapped[PaymentStatus] = mapped_column(
		SQLEnum(PaymentStatus, values_callable=lambda obj: [e.value for e in obj]),
		default=PaymentStatus.UNPAID,
		nullable=False
	)
	# In Python Code => order.payment_status = PaymentStatus.PAID, 	in HTML => order.status.payment_status|title

	stripe_session_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
	stripe_payment_intent_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)

	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
	updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, onupdate=datetime.now)
	deleted_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

	# Relationship
	user = relationship("User")
	order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(db.Model):
	__tablename__ = 'order_items'

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, nullable=False)
	order_id: Mapped[str] = mapped_column(Integer, ForeignKey("orders.id"), nullable=False)  # e.g., "ORD-20261210-0001"
	user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

	# Nullable ForeignKeys so order history survives if admin deletes a product/variant later
	product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=False)
	variant_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("product_variants.id"), nullable=True)

	# Snapshot of product & variant details at purchase time (JSON)
	# e.g. {"name": "Linen Overshirt", "slug": "linen-overshirt", "size": "M", "image": "...", "category": "Clothing"}
	product_details: Mapped[dict] = mapped_column(JSON, nullable=False)

	# Financials (locked at time of checkout)
	unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
	quantity: Mapped[int] = mapped_column(Integer, nullable=False)
	subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

	created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)

	# Relationship
	user = relationship("User")
	order = relationship("Order", back_populates="order_items")
	product = relationship("Product")
	variant = relationship("ProductVariant")
