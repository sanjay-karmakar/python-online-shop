# 🛒 Northfield Online Shop

A full-stack ecommerce application built with Python and Flask. Northfield supports product discovery, guest and authenticated shopping carts, wishlists, saved addresses, order history, and secure Stripe Checkout payments.

**Live site:** [shop.sanjaykarmakar.in](https://shop.sanjaykarmakar.in)  
**Source code:** [github.com/sanjay-karmakar/python-online-shop](https://github.com/sanjay-karmakar/python-online-shop)

## 🚀 Technology Stack

| Area | Technology |
| --- | --- |
| Backend | Python 3.10+, Flask 3 |
| Database | MySQL, SQLAlchemy 2.0, Flask-SQLAlchemy |
| Authentication | Flask-Login, Werkzeug password hashing |
| Forms | Flask-WTF, WTForms, email-validator |
| Payments | Stripe Checkout, Stripe webhooks |
| Frontend | HTML5, CSS3, Bootstrap 5, Bootstrap Icons, Jinja2 |
| UI interactions | JavaScript Fetch API, SweetAlert2 |
| Production server | Gunicorn |
| Configuration | python-dotenv |
| Database driver | PyMySQL, cryptography |

## 📖 Overview

This project demonstrates a complete ecommerce workflow from catalog browsing to payment confirmation. It uses SQLAlchemy 2.0 models for relational data, Flask-Login for account sessions, server-rendered Jinja templates for the storefront, and Stripe webhooks to reconcile payment status reliably.

The application is designed for a portfolio audience and includes responsive storefront pages, interactive cart controls, user account management, payment callbacks, and custom error pages.

## ✨ Key Features

- Browse featured products and categories on the homepage
- Search, filter, sort, and paginate the product catalog
- View product descriptions, images, sizes, related products, and reviews
- Add products to a guest cart without requiring an account
- Merge a guest cart into the account cart after registration or login
- Update quantities or remove items with asynchronous cart actions
- Maintain a user-specific wishlist
- Register and log in with securely hashed passwords
- Save multiple shipping addresses and choose a default address
- Review order history and product snapshots from the account dashboard
- Complete checkout through Stripe-hosted payment pages
- Verify payment through success callbacks and signed Stripe webhooks
- Automatically update order and payment statuses
- Receive loading overlays, toast notifications, and confirmation dialogs
- Display custom 401, 403 and 404 pages

## 🏗️ Application Architecture

```text
Browser
   |
   v
Flask application (main.py)
   |-- Jinja templates and static assets
   |-- Flask-Login account sessions
   |-- Cart and wishlist routes
   |-- Checkout and order routes
   |-- Stripe Checkout and webhook handling
   |
   v
SQLAlchemy ORM
   |
   v
MySQL database
```

The application uses `main.py` as its Flask entry point and registers routes directly on the app. SQLAlchemy creates the required tables automatically when the application starts.

## 🗄️ Database Models

- **User:** account details, hashed password, and administrator flag
- **Category:** catalog grouping and category metadata
- **Product:** pricing, descriptions, featured status, and product media
- **ProductImage:** additional product gallery images
- **ProductVariant:** available product sizes
- **ProductReview:** customer ratings and comments
- **Wishlist:** user-to-product wishlist entries
- **Cart:** authenticated or session-based shopping cart
- **CartItem:** product, variant, and quantity information
- **Address:** saved shipping addresses
- **Order:** immutable order totals, shipping snapshot, and payment state
- **OrderItem:** purchase-time product and pricing snapshots

Orders retain a snapshot of product and shipping details so the account history remains useful even if a catalog item is later changed or removed.

## 📂 Project Structure

```text
python-online-shop/
|-- app/
|   |-- static/
|   |   |-- assets/img/       # Logos and payment brand images
|   |   |-- css/              # Storefront and custom styles
|   |   `-- js/               # Cart, wishlist, filters, and UI behavior
|   |-- templates/
|   |   |-- auth/             # Account, address, dashboard, and wishlist pages
|   |   |-- errors/           # Custom 403 and 404 pages
|   |   |-- includes/         # Navigation and footer partials
|   |   |-- partials/         # Shared account and overlay UI
|   |   `-- shop/             # Catalog, product, cart, checkout, and order pages
|   |-- forms.py              # Registration, login, and address forms
|   |-- models.py             # SQLAlchemy data models
|   `-- __init__.py           # SQLAlchemy extension initialization
|-- main.py                   # Application setup, routes, and payment integration
|-- requirements.txt          # Python dependencies
|-- Procfile                  # Gunicorn production command
`-- README.md
```

## 🛠️ Local Setup

### 📋 Prerequisites

- Python 3.10 or newer
- MySQL 8.x or a compatible MySQL database
- A Stripe account for payment testing
- Git

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/sanjay-karmakar/python-online-shop.git
cd python-online-shop
```

### 2️⃣ Create and Activate a Virtual Environment

Windows:

```powershell
python -m venv .venv
.\venv\Scripts\activate
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3️⃣ Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4️⃣ Create the Database

```sql
CREATE DATABASE python_online_shop
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

The application calls `db.create_all()` at startup, so no separate migration command is required for a fresh database.

### 5️⃣ Configure Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=replace_with_a_long_random_value

DB_HOST=localhost
DB_USER=root
DB_PASS=your_mysql_password
DB_NAME=python_online_shop

FREE_SHIPPING_THRESHOLD=75
SHIPPING_AMOUNT=10
USER_PASSWORD=replace_with_a_secure_default_password

STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_signing_secret
```

Generate a Flask secret key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit `.env`, real API keys, database passwords, or webhook secrets. The repository `.gitignore` already excludes `.env`.

### 6️⃣ Run the Development Server

```bash
python main.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000).

## 💳 Stripe Configuration

The checkout flow creates a Stripe Checkout Session and sends the customer to Stripe's hosted payment page. The application expects a signed webhook endpoint at:

```text
/stripe-webhook
```

For local testing, use the Stripe CLI:

```bash
stripe listen --forward-to 127.0.0.1:5000/stripe-webhook
```

Copy the generated webhook signing secret into `STRIPE_WEBHOOK_SECRET`. The application handles:

- `checkout.session.completed` to mark paid orders as processing
- `checkout.session.expired` to cancel unpaid orders
- Duplicate payment callbacks through payment-status guards

Use Stripe test cards and test-mode API keys during development.

## 🌐 Production Deployment

The included `Procfile` starts the application with:

```text
web: gunicorn main:app
```

For a production deployment:

1. Configure the environment variables from the setup section on the hosting platform.
2. Use a production MySQL database and a strong `SECRET_KEY`.
3. Use live Stripe keys and register the deployed `/stripe-webhook` endpoint.
4. Run the app through Gunicorn behind a HTTPS-enabled reverse proxy.
5. Restrict database and application credentials to the deployment environment.

## 🔄 Core Workflows

### 🛒 Guest Shopping

Guests receive a session identifier and can add products to a persistent cart. On registration or login, the guest cart is merged into the user's cart, with duplicate product and variant entries combined.

### 💰 Checkout and Payments

Checkout validates the cart and shipping details, creates immutable order records, and starts a Stripe Checkout Session. Payment success is verified by the callback and confirmed again by the signed webhook before the cart is cleared.

### 👤 Account Management

Authenticated users can manage saved addresses, select a default address, maintain a wishlist, and review orders and line-item details from their dashboard.

## 🔐 Security Notes

- Passwords are stored as Werkzeug-generated hashes.
- Flask-WTF validates submitted forms and protects forms with CSRF tokens.
- Login redirects validate the `next` target before redirecting.
- Stripe webhook payloads are verified with their signing secret.
- Checkout and account routes use server-side ownership checks for addresses and carts.
- Secrets are loaded from environment variables and must not be committed to source control.

## 🗺️ Roadmap

- Add automated tests for cart, authentication, checkout, and webhook flows
- Add an administrative catalog and order management interface
- Add product inventory and stock validation
- Add database migrations for schema evolution
- Add CI/CD and automated deployment checks
- Improve product image and media management

## 📜 License

This project is available for portfolio and educational use. Add a license file if you plan to distribute it under specific terms.

## 👨‍💻 Author

**Sanjay Karmakar**  
[Portfolio](https://sanjaykarmakar.in) · [LinkedIn](https://www.linkedin.com/in/sanjay-karmakar/) · [GitHub](https://github.com/sanjay-karmakar)
