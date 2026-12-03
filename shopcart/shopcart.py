"""Main Reflex application entry point for ShopCart."""

import reflex as rx

from shopcart import styles
from shopcart.db.database import init_db
from shopcart.pages import (
    admin_dashboard_page,
    admin_inventory_page,
    admin_orders_page,
    login_page,
    user_cart_page,
    user_orders_page,
    user_storefront_page,
)
from shopcart.realtime import sse_product_events

# Initialize database schema and seed demo data on startup
init_db()

app = rx.App(
    style=styles.BASE_STYLE,
    stylesheets=styles.GLOBAL_STYLESHEET,
)

app.add_page(login_page, route="/", title="ShopCart | Sign In")
app.add_page(login_page, route="/login", title="ShopCart | Sign In")

# Admin Portal Routes
app.add_page(admin_dashboard_page, route="/admin", title="ShopCart Admin | Dashboard")
app.add_page(admin_inventory_page, route="/admin/inventory", title="ShopCart Admin | Inventory")
app.add_page(admin_orders_page, route="/admin/orders", title="ShopCart Admin | Orders")

# User Storefront & Cart Routes
app.add_page(user_storefront_page, route="/store", title="ShopCart | Storefront")
app.add_page(user_cart_page, route="/cart", title="ShopCart | Shopping Cart")
app.add_page(user_orders_page, route="/orders", title="ShopCart | My Orders")

# Authenticated Real-Time SSE Endpoint
app._api.add_route("/api/events/products", sse_product_events, methods=["GET"])
