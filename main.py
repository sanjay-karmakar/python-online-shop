import os
from pprint import pprint
from urllib.parse import quote_plus

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, request, url_for, abort, flash
from flask_bootstrap import Bootstrap5

from app.forms import RegistrationForm, LoginForm
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload, selectinload
from werkzeug.security import generate_password_hash, check_password_hash

# Environment load
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
	__name__,
	template_folder=os.path.join(BASE_DIR, 'app',  'templates'),
	static_folder=os.path.join(BASE_DIR, 'app',  'static'),
)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-fallback-secret-key")
Bootstrap5(app)


# Start:: Configure Login
login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message_category = "warning"
login_manager.init_app(app)

# Create a user_loader callback
# "user_loader", this callback is used to reload the user object from the user ID stored in the session.
# It should take the str ID of a user, and return the corresponding user object.
@login_manager.user_loader
def load_user(user_id):
	return db.session.get(User, int(user_id))
# End:: Configure Login


# Start:: Database section
from app import db

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASS = quote_plus(os.environ.get("DB_PASS", ""))
DB_PORT = os.environ.get("DB_PORT", 3306)
DB_NAME = os.environ.get("DB_NAME", "python_online_shop")

app.config['SQLALCHEMY_DATABASE_URI'] = (
	f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}?charset=utf8mb4"
)
db.init_app(app)

# Import models AFTER db.init_app(app) so db.create_all() sees them
from app.models import User, Category, Product, ProductReview
with app.app_context():
	db.create_all()
# End:: Database section


# Home page
@app.route("/")
def home():
	result_categories = db.session.execute(
		db.select(Category.id, Category.name, Category.slug, Category.image)
		.order_by(func.rand())
		.limit(4)
	)
	categories = result_categories.all()
	# Prints a dictionary of all fields and their values for each category

	feature_products = db.session.execute(
		db.select(Product)
		.options(
			joinedload(Product.category),
			# selectinload(Product.variants)
		)
		.where(Product.is_featured == True, Product.deleted_at.is_(None))
		.order_by(func.rand())
		.limit(4)
	).scalars().all()

	reviews = db.session.execute(
		db.select(ProductReview)
		.options(
			joinedload(ProductReview.author),
		)
		.order_by(func.rand())
		.limit(3)
	).scalars().all()

	return render_template("shop/index.html", categories=categories, feature_products=feature_products, reviews=reviews)


# Shop page
@app.route("/shop")
def shop():
	return render_template("shop/shop.html")


# Product page
@app.route("/product")
def product():
	return render_template("shop/product.html")


# Cart page
@app.route("/cart")
def cart():
	return render_template("shop/cart.html")


# Checkout page
@app.route("/checkout")
def checkout():
	return render_template("shop/checkout.html")


# Wishlist page
@app.route("/wishlist")
def wishlist():
	return render_template("shop/wishlist.html")


# Registration page
@app.route("/registration", methods=['GET', 'POST'])
def registration():
	if current_user.is_authenticated:
		return redirect(url_for('dashboard'))

	registration_form = RegistrationForm()

	if registration_form.validate_on_submit():
		full_name = registration_form.full_name.data
		email = registration_form.email.data

		result = db.session.execute(
			db.select(User).where(User.email == email)
		)
		user = result.scalar()

		if user:
			# User already exists
			flash("You've already signed up with that email, log in instead!", "danger")
			return redirect(url_for('login'))

		hashed_password = generate_password_hash(
			registration_form.password.data,
			method="pbkdf2:sha256",
			salt_length=8
		)

		new_user = User(
			full_name=full_name,
			email=email,
			password=hashed_password
		)
		db.session.add(new_user)
		db.session.commit()

		# flash("Registration successful! Please log in.", "success")
		# return redirect(url_for("login"))

		login_user(new_user, remember=True)
		flash("Account created! Welcome to Northfield.", "success")
		return redirect(url_for('home'))

	return render_template("auth/registration.html", form=registration_form)


# Login page
@app.route("/login", methods=['GET', 'POST'])
def login():
	if current_user.is_authenticated:
		return redirect(url_for('dashboard'))

	login_form = LoginForm()
	if login_form.validate_on_submit():
		email = login_form.email.data
		password = login_form.password.data

		result = db.session.execute(
			db.select(User).where(User.email == email)
		)
		user = result.scalar()

		# Check stored password hash against entered password hashed.
		if not user:
			flash("This email address is not registered with us!", "danger")
			return redirect(url_for('login'))
		elif not check_password_hash(user.password, password):
			flash('Password incorrect, please try again.', "danger")
			return redirect(url_for('login'))
		else:
			login_user(user)
			# flash("Successfully logged in", "Success")
			return redirect(url_for('dashboard'))

	return render_template("auth/login.html", form=login_form)


# Dashboard page
@app.route("/dashboard")
@login_required
def dashboard():
	return render_template("auth/dashboard.html")


# Logout
@app.route('/logout')
def logout():
	logout_user()
	return redirect(url_for('home'))


# About page
@app.route("/about")
def about():
	return render_template("shop/about.html")


# FAQ page
@app.route("/faq")
def faq():
	return render_template("shop/faq.html")


# Contact page
@app.route("/contact")
def contact():
	return render_template("shop/contact.html")


# 401


# 403
@app.errorhandler(403)
def forbidden(error):
	return render_template("errors/403.html"), 403

# 404
@app.errorhandler(404)
def page_not_found(error):
	return render_template("errors/404.html"), 404



if __name__ == "__main__":
	app.run(debug=True)