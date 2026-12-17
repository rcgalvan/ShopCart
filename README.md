# ShopCart — Inventory Management & Shopping Cart Web Application

A full-stack, multi-role **Inventory Management and Shopping Cart** web application built with **Python Reflex** and persistent **SQLite** storage.

## Features

- **Role-Based Authentication & Access Control**: Separate Admin and User workflows with PBKDF2-HMAC-SHA256 password hashing, protected routes, session management, and logout.
- **Admin Dashboard & Inventory CRUD**: Real-time KPI overview (Total Products, Total Inventory Value, Available Stock, Low Stock, Overstock, Total Orders), full product CRUD (Create, Read, Update, Archive/Delete), search, category & stock-status filters, sorting, configurable stock thresholds, and manual/automatic stock status tagging (`Available`, `Low Stock`, `Overstock`, `Out of Stock`).
- **Admin Order Management**: Complete order and checkout history with Order ID, customer details, ordered items, quantities, totals, timestamps, and status.
- **User Storefront & Shopping Cart**: Browse active (non-archived) products, search & filter by category, view product details, manage persistent cart quantities with strict stock validation, and complete checkout.
- **Real-Time Inventory Synchronization**: Atomic SQLite transactions (`BEGIN IMMEDIATE`) deduct purchased quantities immediately upon checkout, prevent negative stock or duplicate checkout submissions, and keep Admin views in sync.

## Project Structure

```text
ShopCart/
├── rxconfig.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
└── shopcart/
    ├── __init__.py
    ├── shopcart.py          # Main Reflex app & route registration
    ├── styles.py            # Design tokens, typography & reusable styles
    ├── auth/
    │   ├── __init__.py
    │   └── security.py      # Password hashing & verification
    ├── db/
    │   ├── __init__.py
    │   ├── database.py      # SQLite connection, schema & seed data
    │   ├── models.py        # Typed domain models
    │   └── repository.py    # Transactional DB operations
    ├── state/
    │   ├── __init__.py
    │   ├── auth_state.py        # Authentication & route protection state
    │   ├── inventory_state.py   # Admin dashboard, CRUD & order state
    │   └── storefront_state.py  # User storefront, cart & checkout state
    ├── components/
    │   ├── __init__.py
    │   ├── badges.py        # Stock & order status badges
    │   ├── kpi_card.py      # Dashboard metric cards
    │   ├── layout.py        # Sidebar & topbar navigation shell
    │   ├── modals.py        # Product CRUD, detail & checkout modals
    │   └── product_card.py  # Storefront product cards
    └── pages/
        ├── __init__.py
        ├── login.py             # Dual Admin/User login page
        ├── admin_dashboard.py   # Admin KPI & recent orders overview
        ├── admin_inventory.py   # Admin inventory CRUD & stock management
        ├── admin_orders.py      # Admin order & checkout history
        ├── user_storefront.py   # User storefront & catalog
        ├── user_cart.py         # User shopping cart & checkout
        └── user_orders.py       # User order history
```

## Quick Start

1. **Create and activate a virtual environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Optional environment configuration**:
   Copy `.env.example` to `.env` if you want to customize the database path or stock thresholds.

4. **Run the application**:
   ```powershell
   reflex run
   ```

5. **Demo Accounts** (seeded automatically on first run):
   - **Admin**: `admin@shopcart.local` / `Admin123!`
   - **User**: `customer@shopcart.local` / `User123!`

## Admin Analytics

The `/admin/analytics` page provides Admin-only sales insights computed from `'Completed'` orders:

- **Date Range Filtering**: `Today`, `7 days`, `30 days` (default), and `All time` with previous-period `%` comparison.
- **KPIs & Charts**: Total Revenue (`₱`), Orders, Average Order Value, Items Sold, daily revenue area chart (empty days zero-filled), Top 5 Products by units sold, and Revenue by Category (`rx.recharts`).
- **Tables & CSV Export**: Best Sellers, Zero-Sales Products, Top 5 Customers by spend, and **Download CSV** export.
- **Optional Demo Order Seeder**:
  ```powershell
  python scripts/seed_demo_orders.py
  ```
