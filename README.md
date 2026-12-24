# ShopEase (CodeAlpha Full Stack Task 1)
Django + SQLite store with HTML, CSS and vanilla JavaScript.

## Run (inside the ShopEase folder)
    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed
    python manage.py createsuperuser
    python manage.py runserver
Open http://127.0.0.1:8000/ (admin: /admin/). Needs Python 3.10+.

After changing models: `python manage.py makemigrations`, then `migrate`.
Run tests: `python manage.py test`

## Hosted workspace with a preview URL
Set these before runserver, using your preview host name:

    export ALLOWED_HOSTS=your-host.example
    export CSRF_TRUSTED_ORIGINS=https://your-host.example
    python manage.py runserver 0.0.0.0:8000

## Features
Search, category filter, price sort, product details and stock, session cart,
email registration and login, protected checkout (simulated payment), order IDs,
order history, admin for products, categories and orders.

## How the code is organised
- `shopease/`: settings and URLs
- `store/`: models, views, forms, admin, sample data, tests
- `templates/`, `static/`: pages, CSS, JavaScript
- `media/products/`: product images (upload your own in admin)

## Limits
Development setup only, not for production. No real payments, emails or password reset.
Ratings are set by the admin, not by customer reviews. Changing an order to Cancelled
does not restore stock. Only upload SVG images you trust.
