import os
from pprint import pprint
from urllib.parse import quote_plus

import math

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, request, url_for, abort, flash, jsonify
from flask_bootstrap import Bootstrap5

from app.forms import RegistrationForm, LoginForm
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload, selectinload, contains_eager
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
from app.models import User, Category, Product, ProductReview, Wishlist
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
	page = request.args.get('page', 1, type=int)
	per_page = 12

	sort_by = request.args.get('sort_by', 'newest')		# Default to 'newest'

	selected_categories = request.args.getlist('category')
	selected_min_price = request.args.get('min_price', type=float)
	selected_max_price = request.args.get('max_price', type=float)

	# Fetch all categories for the sidebar accordion
	categories = db.session.execute(
		db.select(Category).order_by(Category.name.asc())
	).scalars().all()


	# Query section start
	query = (
		db.select(Product)
		.join(Product.category)
		.options(
			joinedload(Product.category),
			selectinload(Product.images),
			selectinload(Product.variants),
		)
		.where(Product.deleted_at.is_(None))
	)


	# Get lowest and highest product prices dynamically
	price_bounds = db.session.execute(
		db.select(func.min(Product.price), func.max(Product.price))
		.where(Product.deleted_at.is_(None))
	).one()

	# Fallback to 0 and 5000 if no products exist yet
	db_min_price = math.floor(price_bounds[0]) if price_bounds[0] is not None	else 0
	db_max_price = math.floor(price_bounds[1]) if price_bounds[1] is not None	else 5000

	# Active slider positions
	current_min_price = selected_min_price 	if selected_min_price is not None 	else db_min_price
	current_max_price = selected_max_price	if selected_max_price is not None 	else db_max_price

	# Generate evenly spaced price steps for Min/Max dropdowns
	step = max(1, math.ceil((db_max_price - db_min_price) / 5))
	price_steps = list(range(db_min_price, db_max_price, step))
	if db_max_price not in price_steps:
		price_steps.append(db_max_price)

	# Filter products by selected min and max prices
	if selected_min_price is not None:
		query = query.where(Product.price >= selected_min_price)
	if selected_max_price is not None:
		query = query.where(Product.price <= selected_max_price)


	# Map URL query values to SQLAlchemy order clauses
	sort_options = {
		'newest': Product.created_at.desc(),
		'price_asc': Product.price.asc(),
		'price_desc': Product.price.desc(),
		'name_asc': Product.name.asc(),
		'name_desc': Product.name.desc(),
	}
	# Fallback to 'newest' if someone enters an invalid sort_by value
	order_clause = sort_options.get(sort_by, Product.created_at.desc())


	# Apply category filter if any checkboxes are selected
	# tells the database to grab all products whose category slug matches any checked box
	# (e.g., WHERE categories.slug IN ('clothing', 'bags'))
	if selected_categories:
		query = query.where(Category.slug.in_(selected_categories))

	# Sort by
	query = query.order_by(order_clause)

	pagination = db.paginate(query, per_page=per_page, page=page, error_out=False)

	return render_template(
		"shop/shop.html",
		products=pagination.items,
		pagination=pagination,
		sort_by=sort_by,

		categories=categories,
		selected_categories=selected_categories,

		db_min_price=db_min_price,
		db_max_price=db_max_price,
		current_min_price=int(current_min_price),
		current_max_price=int(current_max_price),
		price_steps=price_steps,
	)


# Product page
@app.route("/product/<string:product_slug>")
def product(product_slug):
	product_details = db.session.execute(
		db.select(Product)
		.options(
			joinedload(Product.category),
			selectinload(Product.images),
			selectinload(Product.variants),
			selectinload(Product.product_reviews),
		)
		.where(Product.slug == product_slug, Product.deleted_at.is_(None))
	).scalar_one_or_none()
	# pprint(vars(product_details))

	related_products = db.session.execute(
		db.select(Product)
		.options(
			joinedload(Product.category),
			selectinload(Product.images),
			selectinload(Product.variants),
			selectinload(Product.product_reviews),
		)
		.where(
			Product.slug != product_slug,
			Product.category_id == product_details.category_id,
			Product.deleted_at.is_(None)
		)
		.order_by(func.rand())
		.limit(4)
	).scalars().all()
	# pprint(vars(related_products))

	if not product_details:
		abort(404)

	return render_template("shop/product.html", product=product_details, related_products=related_products)


# Toggle Wishlist Item (Add / Remove)
@app.route("/wishlist/toggle/<int:product_id>", methods=['POST'])
@login_required
def toggle_wishlist(product_id):
	variant_id = request.args.get("variant_id", type=int)

	item_exist = db.session.execute(
		db.select(Wishlist)
		.where(
			Wishlist.user_id == current_user.id,
			Wishlist.product_id == product_id,
			Wishlist.variant_id == variant_id,
		)
	).scalar_one_or_none()

	if item_exist:
		db.session.delete(item_exist)
		added = False
	else:
		db.session.add(
			Wishlist(user_id=current_user.id, product_id=product_id, variant_id=variant_id)
		)
		added = True

	db.session.commit()

	return jsonify({"added": added})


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
@login_required
def wishlist():
	products = db.session.execute(
		db.select(Wishlist)
		.join(Wishlist.product)		# Performs an INNER JOIN with Product
		.options(
			# Without contains_eager(), SQLAlchemy uses your JOIN only
			# for filtering / sorting, ignores the product columns in the result set,
			# and fires a separate SELECT query for every single item's product.
			# avoid triggering an extra SQL query (the N+1 problem)
			contains_eager(
				Wishlist.product
			)
		)
		.where(Wishlist.user_id == current_user.id, Product.deleted_at.is_(None))
	).scalars().unique().all()

	return render_template("shop/wishlist.html", products=products)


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





# Wishlisted items
@app.context_processor
def inject_wishlist():
	wishlisted_product_ids = []

	if current_user.is_authenticated:
		wishlists = Wishlist.query.filter_by(user_id=current_user.id).all()

		wishlisted_product_ids = [item.product_id	for item in wishlists]

	return dict(wishlisted_product_ids=wishlisted_product_ids)



if __name__ == "__main__":
	app.run(debug=True)