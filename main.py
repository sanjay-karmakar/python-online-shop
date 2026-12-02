import os

from dotenv import load_dotenv
from flask import Flask, render_template

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
	__name__,
	template_folder=os.path.join(BASE_DIR, 'app',  'templates'),
	static_folder=os.path.join(BASE_DIR, 'app',  'static'),
)

# Home page
@app.route("/")
def home():
	return render_template("shop/index.html")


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
@app.route("/registration")
def registration():
	return render_template("auth/registration.html")


# Login page
@app.route("/login")
def login():
	return render_template("auth/login.html")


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