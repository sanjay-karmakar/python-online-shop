import os
import uuid
from pprint import pprint
from urllib.parse import quote_plus

import math

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, request, url_for, abort, flash, jsonify,session
from flask_bootstrap import Bootstrap5

from app.forms import RegistrationForm, LoginForm
from flask_login import LoginManager, login_user, logout_user, current_user, login_required
from sqlalchemy import func, exists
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
from app.models import User, Category, Product, ProductReview, Wishlist, Cart, CartItem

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
			Wishlist(
				user_id=current_user.id,
				product_id=product_id,
				variant_id=variant_id
			)
		)
		added = True

	db.session.commit()

	return jsonify({"added": added}), 200


# """Cart section"""

# Get cart details
def get_or_create_cart():
	"""Finds an existing cart or creates a new one for logged-in or guest users."""
	if current_user.is_authenticated:
		cart_details = db.session.execute(
			db.select(Cart)
			.where(Cart.user_id == current_user.id)
		).scalar_one_or_none()

		if not cart_details:
			cart_details = Cart(user_id=current_user.id)
			db.session.add(cart_details)
			db.session.commit()
	else:
		# Assign a unique ID to the guest's browser session if they don't have one
		if 'guest_user_id' not in session:
			session['guest_user_id'] = uuid.uuid4().hex

		guest_user_id = session['guest_user_id']

		cart_details = db.session.execute(
			db.select(Cart)
			.where(Cart.session_id == guest_user_id)
		).scalar_one_or_none()

		if not cart_details:
			cart_details = Cart(session_id=guest_user_id)
			db.session.add(cart_details)
			db.session.commit()

	return cart_details


# Merge guest cart
def merge_guest_cart(user_id):
	"""Merges a guest session cart into a logged-in user's cart."""
	guest_user_id = session.get('guest_user_id')
	if not guest_user_id:
		# safely removes the 'guest_user_id' key from a user's session dictionary and returns its value,
		# without raising an error if the key does not exist.
		session.pop('guest_user_id', None)
		return

	# Find the guest cart
	guest_cart = db.session.execute(
		db.select(Cart).where(Cart.session_id == guest_user_id)
	).scalar_one_or_none()
	if not guest_cart:
		session.pop('guest_user_id', None)
		return

	# Find or create the user's cart
	user_cart = db.session.execute(
		db.select(Cart).where(Cart.user_id == user_id)
	).scalar_one_or_none()
	if not user_cart:
		# If the user has no existing cart, just reassign the guest cart to them
		guest_cart.user_id = user_id
		guest_cart.session_id = None
		db.session.commit()
		session.pop('guest_user_id', None)
		return

	# Merge items from guest_cart into user_cart
	for guest_item in list(guest_cart.items):
		existing_item = db.session.execute(
			db.select(CartItem)
			.where(
				CartItem.cart_id == user_cart.id,
				CartItem.product_id == guest_item.product_id,
				CartItem.variant_id == guest_item.variant_id
			)
		).scalar_one_or_none()

		if existing_item:
			existing_item.quantity += guest_item.quantity
			guest_cart.items.remove(guest_item)  # take it out of the cart first
			db.session.delete(guest_item)
		else:
			guest_item.cart = user_cart

	# Flush item updates before deleting the parent cart to prevent cascade-delete issues
	# The changes are sent to the database: A is deleted, and B's cart_id is updated to the user's cart.
	db.session.flush()				# 1. save item changes to DB (not permanent)

	# Clean up the now-empty guest cart
	db.session.delete(guest_cart)	# 2. then delete the cart
	db.session.commit()				# 3. make everything permanent

	# Remove from session only after successful commit
	session.pop('guest_user_id', None)

	"""Step by step: Say the guest cart has two items: A (also in the user's cart) and B (new).
	1. Before the loop:	guest_cart.items = [A, B]

	2. Item A (duplicate)
		guest_cart.items.remove(A)
		db.session.delete(A)
		guest_cart.items = [B]      # A is gone from the list and marked for deletion

	3. Item B (new)
		B.cart = user_cart			# SQLAlchemy automatically removes B from the old list and adds it to the new one:

		guest_cart.items = []                  # B left the guest cart
		user_cart.items  = [..., B]            # B joined the user cart

	4. db.session.flush()			# The changes are sent to the database: A is deleted, and B's cart_id is updated to the user's cart.

	5. db.session.delete(guest_cart)
		SQLAlchemy asks: "Which items are in guest_cart.items?" The answer is nothing, since the list is empty. So the cascade has no items to delete, and only the empty cart row is deleted.

	6. commit()
		Everything becomes permanent. B is safely in the user's cart."""


# Add to cart
@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
	# Use silent=True so malformed JSON returns None instead of throwing a 400 HTML error
	data = request.get_json(silent=True)

	# Safely extract and validate inputs
	try:
		# Extract individual fields
		product_id 	= int(data.get('product_id'))
		raw_variant_id 	= data.get('variant_id')
		variant_id = int(raw_variant_id) 	if raw_variant_id not in (None,"") 		else None
		quantity	= int(data.get('quantity')) if data.get('quantity') is not None else 1
	except (KeyError, TypeError, ValueError, AttributeError):
		return jsonify({'status': 'error', 'message': 'Invalid data types provided'}), 400

	if not product_id or quantity < 1:
		return jsonify({ 'status': 'error', 'message': 'Invalid product or quantity' }), 400

	try:
		product_details = db.session.execute(
			db.select(Product)
			.options(
				selectinload(Product.variants)
			)
			.where(Product.id == product_id, Product.deleted_at.is_(None))
		).scalar_one_or_none()

		if not product_details:
			return jsonify({'status': 'error', 'message': 'Product not found'}), 404

		if variant_id:
			valid_variant_ids = [v.id for v in product_details.variants]
			# OR valid_variant_ids = {v.id for v in product_details.variants}
			pprint(valid_variant_ids)
			if variant_id not in valid_variant_ids:
				return jsonify({'status': 'error', 'message': 'Invalid variant for this product'}), 400

		elif product_details.variants:
			variant_id = product_details.variants[0].id

		# Get the user's or guest's cart
		cart_details = get_or_create_cart()
		if not cart_details:
			return jsonify({'status': 'error', 'message': 'Unable to initialize cart'}), 500

		# Check if this exact product + variant is already in the cart
		existing_product = db.session.execute(
			db.select(CartItem)
			.where(
				CartItem.cart_id == cart_details.id,
				CartItem.product_id == product_id,
				CartItem.variant_id == variant_id
			)
		).scalar_one_or_none()

		if existing_product:
			# Update quantity if it already exists
			existing_product.quantity += quantity
		else:
			new_item = CartItem(
				cart_id=cart_details.id,
				product_id=product_id,
				variant_id=variant_id,
				quantity=quantity
			)
			db.session.add(new_item)

		db.session.commit()

		return jsonify({
			'status': 'success',
			'message': 'Item added to cart',
			'cart_id': cart_details.id,
			'total_items': cart_details.total_items
		}), 200

	except Exception as e:
		db.session.rollback()
		return jsonify({'status': 'error', 'message': str(e)}), 500


# Cart page
@app.route("/cart",methods=['GET', 'POST'])
def cart():
	# Cart update section
	if request.method == 'POST':
		# Reuse your existing helper so we always verify ownership
		user_cart = get_or_create_cart()

		data = request.get_json(silent=True) or {}

		try:
			cart_item_id = int(data.get('cart_item_id'))
		except (TypeError, ValueError):
			return jsonify({'status': 'error', 'message': 'Invalid cart item ID'}), 400

		action = data.get('action')
		if action not in ('increase', 'decrease', 'set', 'remove'):
			return jsonify({'status': 'error', 'message': 'Invalid action'}), 400


		cart_item = db.session.execute(
			db.select(CartItem).where(
				CartItem.id == cart_item_id,
				CartItem.cart_id == user_cart.id
			)
		).scalar_one_or_none()
		if not cart_item:
			return jsonify({'status': 'error', 'message': 'Cart item not found'}), 404

		# pprint(vars(cart_item))
		msg = 'Cart updated successfully'
		item_removed = False

		if action == 'increase':
			cart_item.quantity += 1

		elif action == 'decrease':
			if cart_item.quantity > 1:
				cart_item.quantity -= 1
			else:
				db.session.delete(cart_item)
				item_removed = True
				msg = 'Item removed from cart'

		elif action == 'set':
			try:
				new_quantity = int(data.get('quantity'))
			except (TypeError, ValueError):
				return jsonify({'status': 'error', 'message': 'Invalid quantity'}), 400

			if new_quantity < 1:
				db.session.delete(cart_item)
				item_removed = True
				msg = 'Item removed from cart'
			else:
				cart_item.quantity = new_quantity

		elif action == 'remove':
			db.session.delete(cart_item)
			item_removed = True
			msg = 'Item removed successfully'

		# Flush changes so exists() sees the deleted row
		db.session.flush()

		# Check if any items remain in this cart
		has_items = db.session.execute(
			db.select(
				exists().where(CartItem.cart_id == user_cart.id)
			)
		).scalar()

		if not has_items:
			db.session.delete(user_cart)
			db.session.commit()

			return jsonify({
				'status': 'success',
				'message': 'Cart is now empty',
				'removed': True,
				'cart_deleted': True,
				'item_total': "0.00",
				'cart_subtotal': "0.00",
				'shipping': "0.00",
				'grand_total': "0.00",
				'total_items': 0
			}), 200

		db.session.commit()
		db.session.expire(user_cart, ['items'])

		# Reuse your model's @property methods directly
		return jsonify({
			'status': 'success',
			'message': msg,
			'removed': item_removed,
			'cart_deleted': False,
			'item_total': "0.00" if item_removed else f"{cart_item.total_price:.2f}",
			'cart_subtotal': f"{user_cart.subtotal:.2f}",
			'shipping': "0.00" if user_cart.subtotal > 75 else f"{10:.2f}",
			'grand_total': f"{user_cart.grand_total:.2f}",
			'total_items': user_cart.total_items
		}), 200

	# Fetching cart details and showing in the cart page
	if current_user.is_authenticated:
		cart  = db.session.execute(
			db.select(Cart)
			.options(
				selectinload(Cart.items).joinedload(CartItem.product),
				selectinload(Cart.items).joinedload(CartItem.variant),
			)
			.where(Cart.user_id == current_user.id)
		).scalar_one_or_none()
	else:
		guest_id = session.get('guest_user_id')
		cart = db.session.execute(
			db.select(Cart)
			.options(
				selectinload(Cart.items).joinedload(CartItem.product),
				selectinload(Cart.items).joinedload(CartItem.variant),
			)
			.where(Cart.session_id == guest_id)
		).scalar_one_or_none()

	return render_template("shop/cart.html", cart=cart)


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
		# Merge Guest cart data with logged in cart data
		merge_guest_cart(new_user.id)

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

			# Merge Guest cart data with logged in cart data
			merge_guest_cart(user.id)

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


# Cart count
@app.context_processor
def inject_cart_count():
	cart = None

	if current_user.is_authenticated:
		cart  = db.session.execute(
			db.select(Cart).where(Cart.user_id == current_user.id)
		).scalar_one_or_none()
	else:
		guest_id = session.get('guest_user_id')
		cart = db.session.execute(
			db.select(Cart).where(Cart.session_id == guest_id)
		).scalar_one_or_none()

	total_quantity = sum(item.quantity for item in cart.items) if cart else 0

	return dict(cart_count=total_quantity)



if __name__ == "__main__":
	app.run(debug=True)