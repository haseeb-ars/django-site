# Django Subscriptions Demo (Django 5.2 LTS)

A production-style Django project showing:
- Product catalog (server-rendered templates)
- Stripe Checkout + webhook activation
- Subscription rules (no duplicate active subs per product)
- MFA (django-two-factor-auth) for protected areas
- JWT for web usage stored in HTTP-only cookies (subscriber-only)
- Staff dashboard with business metrics + Chart.js
- Security hardening (CSRF, security middleware, secure cookies toggles)

> Target runtime: Python 3.12+ recommended. Works on Python 3.11+ with Django 5.2.

## 1) Prerequisites
- Python 3.11+ (3.12 recommended)
- (Recommended) Stripe CLI for local webhook testing

## 2) Setup

### a) Create a virtual environment
**macOS/Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
```

**Windows (PowerShell)**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### b) Install dependencies
```bash
pip install -r requirements.txt
```

### c) Configure environment variables
Copy `.env.example` to `.env` and fill in values:
```bash
cp .env.example .env
```

Generate a secret key:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Paste it into `DJANGO_SECRET_KEY`.

## 3) Database & Admin
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Admin: http://127.0.0.1:8000/admin/
- Products: http://127.0.0.1:8000/products/
- Health check: http://127.0.0.1:8000/health/

## 4) Add products
In admin, go to **Catalog → Products** and add an active product.

## 5) MFA setup
Login via the built-in two-factor routes:
- Login: http://127.0.0.1:8000/account/login/

After login, follow prompts to enroll MFA using an authenticator app.

Protected areas require MFA:
- `/dashboard/`
- `/accounts/jwt/issue/`
- `/accounts/jwt/refresh/`

## 6) Stripe Checkout + Webhooks

### a) Set Stripe keys
In `.env`:
- `STRIPE_SECRET_KEY=sk_test_...`

### b) Use Stripe CLI to forward webhooks (recommended)
Install Stripe CLI, then:
```bash
stripe login
stripe listen --forward-to http://127.0.0.1:8000/payments/webhook/stripe/
```

Stripe CLI will print a webhook signing secret like `whsec_...`.
Copy it into `.env` as `STRIPE_WEBHOOK_SECRET`, then restart Django.

### c) Run checkout
Go to a product page and click **Subscribe**.
- A pending subscription is created.
- Stripe Checkout handles payment.
- The webhook marks payment as paid and activates the subscription.

### d) Manual webhook testing
```bash
stripe trigger checkout.session.completed
```

## 7) JWT usage (subscriber-only)

### Issue tokens
While logged in + MFA verified + active subscription, call:
```bash
curl -X POST -c cookies.txt http://127.0.0.1:8000/accounts/jwt/issue/
```

### Call protected API (cookie auth)
```bash
curl -b cookies.txt http://127.0.0.1:8000/accounts/api/whoami/
```

### Refresh
```bash
curl -X POST -b cookies.txt -c cookies.txt http://127.0.0.1:8000/accounts/jwt/refresh/
```

## 8) Dashboard
Dashboard is staff-only + MFA:
- http://127.0.0.1:8000/dashboard/

Make your user staff in admin:
- Admin → Users → set `is_staff`.

## 9) Tests
```bash
python manage.py test
```

## Notes
- Secure cookies can be enabled locally by setting `DJANGO_SECURE_COOKIES=1` (best with HTTPS).
- This repo uses ORM only (no raw SQL).
