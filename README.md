# StoreFront Management System

A full-stack marketplace web application where **sellers** list products and **buyers** browse, add items to a cart, and check out. Built as a technical assignment for Digital Storemesh Co., Ltd.

| Component | Technology |
|---|---|
| Backend | Python 3.12+ / Django 6 / Django REST Framework |
| Frontend | React 19 + TypeScript (Vite) |
| Database | SQLite (dev) — swappable to PostgreSQL via Django settings |
| Auth | JWT (`djangorestframework-simplejwt`) |
| Testing | Django test runner (29 unit tests) |
| CI | GitHub Actions |

## Features

- **Authentication & authorization** — register/login with a `seller` or `buyer` role; every feature is gated by role at the API permission layer.
- **Product listings (seller)** — create, edit, and delete listings with image upload, title, description, unit price, and available quantity. Only the owning seller can modify a listing.
- **Marketplace browsing (buyer)** — list all products, filter by price range / stock status, full-text search, and view product details.
- **Shopping cart & checkout (buyer)** — add multiple items, adjust quantities (validated against stock), and check out to create an order.
- **Inventory management** — checkout atomically decrements stock with row-level locking, so concurrent purchases can never oversell.

## Project structure

```
storefront/
├── backend/
│   ├── config/        # Django project settings and root URLConf
│   ├── accounts/      # Custom User model (role), register/login/me endpoints
│   ├── products/      # Product model, CRUD API, filters, ownership permissions
│   ├── orders/        # Cart, CartItem, Order, OrderItem + checkout logic
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/       # Axios client (JWT interceptors) + shared TS types
│       ├── context/   # AuthContext (login/register/logout, current user)
│       ├── components/# Navbar, ProtectedRoute
│       └── pages/     # Marketplace, ProductDetail, SellerProducts, Cart, Orders, Login, Register
└── docs/
    └── er-diagram.md  # ER diagram (Mermaid) + schema design notes
```

## Getting started

### Prerequisites

- Python 3.12+
- Node.js 20+

### 1. Backend

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py runserver 8000

# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. Register a **seller** account to create listings, and a **buyer** account to shop.

### Run tests

```bash
cd backend
python manage.py test        # 29 tests: auth, RBAC, CRUD ownership, inventory, oversell rollback
```

```bash
cd frontend
npm run build                # type-checks (tsc) and builds the production bundle
```

## Environment variables

All variables are optional in development — sensible defaults are provided.

### Backend

| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | insecure dev key | Set a strong secret in production |
| `DJANGO_DEBUG` | `true` | Set `false` in production |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hostnames |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | Comma-separated frontend origins |

### Frontend

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_URL` | `http://localhost:8000/api` | Backend API base URL |

## API overview

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/auth/register/` | public | Register with role (`seller`/`buyer`) |
| POST | `/api/auth/login/` | public | Obtain JWT access + refresh pair |
| POST | `/api/auth/refresh/` | public | Refresh access token |
| GET | `/api/auth/me/` | authenticated | Current user profile |
| GET | `/api/products/` | authenticated | List products (`search`, `min_price`, `max_price`, `in_stock`, `mine`, `ordering`) |
| POST | `/api/products/` | seller | Create listing (multipart, image upload) |
| GET | `/api/products/{id}/` | authenticated | Product detail |
| PATCH/PUT/DELETE | `/api/products/{id}/` | owning seller | Modify or remove a listing |
| GET | `/api/cart/` | buyer | Current cart with items and total |
| POST | `/api/cart/items/` | buyer | Add item (merges quantity if already present) |
| PATCH/DELETE | `/api/cart/items/{id}/` | buyer | Update quantity / remove item |
| POST | `/api/checkout/` | buyer | Convert cart to order, decrement stock |
| GET | `/api/orders/` | buyer | Order history |

## Architectural choices

- **Separate SPA + REST API.** The frontend is a standalone Vite/React app talking to DRF over JSON — clean separation of concerns, independently deployable, and the API is reusable by other clients.
- **Single `User` table with a `role` column** instead of separate seller/buyer tables. Both roles share identical auth fields; access control lives in small, composable DRF permission classes (`IsSellerOrReadOnly`, `IsListingOwnerOrReadOnly`, `IsBuyer`) so business rules are explicit and unit-testable.
- **JWT authentication** — stateless API access tokens (60 min) with refresh tokens (1 day); the frontend axios client transparently refreshes expired access tokens.
- **Transactional checkout with `select_for_update`.** Product rows are locked inside a single DB transaction during checkout; all stock validations re-run against locked rows, so two buyers checking out the same item concurrently cannot oversell. Any failure rolls back the entire order.
- **Price snapshots on `OrderItem`.** Order items copy `unit_price` at purchase time, so sellers editing prices later never change historical order totals. `on_delete=PROTECT` keeps products referenced by orders from being hard-deleted.
- **Validation at every boundary** — serializer-level stock checks when adding to cart, model validators (non-negative price), and consistent HTTP status codes (`400` validation, `401` unauthenticated, `403` wrong role/owner, `404` missing).

## Database design

![ER diagram](docs/er-diagram.png)

See [docs/er-diagram.md](docs/er-diagram.md) for design notes on the schema.
