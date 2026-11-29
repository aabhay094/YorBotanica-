# YOR BOTANICA — Django botanical storefront

A pure Django + server-rendered template project. No Node.js, React, TypeScript, or frontend build step is required.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000 and the Django admin at http://127.0.0.1:8000/admin/.

## Important setup

- The project references `{% static 'images/logo.png' %}` exactly. Add your logo at `store/static/images/logo.png`; an SVG/text fallback is built in.
- Product images are optional in the database. If none is uploaded, the botanical placeholder is used. Upload real product photos through Django Admin.
- By default, email uses Django's console backend in DEBUG mode. Configure `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`, and `EMAIL_BACKEND` in environment variables to send real SMTP email.
- Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` environment variables with Razorpay **test** credentials first. The callback verifies the Razorpay HMAC signature. Use HTTPS and live credentials only in production.
- Set `WHATSAPP_NUMBER` to the business number including country code and digits only. WhatsApp opens a prefilled summary; it cannot silently send a message without the customer pressing Send.
- Change `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=0`, configure `DJANGO_ALLOWED_HOSTS`, use HTTPS, and use a production database/server before deploying.

## Catalog

`python manage.py seed_catalog` is idempotent. It creates 6 categories, 18 subcategories and 180 curated product entries (10 products in each subcategory). The names/prices are editable starter catalog data, not supplied manufacturer SKUs. Run after migrations.

## Shipping rule

Orders with subtotal **greater than ₹399** get free shipping. Subtotal ₹399 or below gets ₹69 shipping. The same server-side calculation is used for cart, checkout, and order creation.

## Payment and order caveat

The storefront creates a pending order before Razorpay checkout and verifies the returned signature. For production-grade payment handling, also configure Razorpay webhooks, reconcile failed/abandoned payments, and review stock reservation/restoration rules. A failed payment is marked failed, but this starter does not automatically restock inventory after a payment failure.

## Owner-only Django Admin

The built-in Django admin is available at `/admin/`, but access is restricted to an active **superuser** (the owner). Ordinary staff accounts cannot enter this admin site. Create the owner account with:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_catalog
python manage.py runserver
```

Open `http://127.0.0.1:8000/admin/` and sign in with the superuser credentials. Manage Categories, Subcategories, Products (including image uploads, price, discount, stock and featured status), Orders and Website settings there. Add one Website settings record to manage the site's brand text and contact details. Ensure `MEDIA_ROOT`/`MEDIA_URL` are configured as in `settings.py` for uploads.

If you previously ran the seeder and got `no such table: store_category`, run the migration commands above first. Do not delete `db.sqlite3` if it contains orders or other data.
