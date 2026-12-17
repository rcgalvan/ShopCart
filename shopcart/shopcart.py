"""Main Reflex application entry point for ShopCart."""

import os
from pathlib import Path

import reflex as rx
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles

from shopcart import styles
from shopcart.db.database import init_db
from shopcart.pages import (
    admin_analytics_page,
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
app.add_page(admin_analytics_page, route="/admin/analytics", title="ShopCart Admin | Analytics")

# User Storefront & Cart Routes
app.add_page(user_storefront_page, route="/store", title="ShopCart | Storefront")
app.add_page(user_cart_page, route="/cart", title="ShopCart | Shopping Cart")
app.add_page(user_orders_page, route="/orders", title="ShopCart | My Orders")

# Authenticated Real-Time SSE Endpoint
app._api.add_route("/api/events/products", sse_product_events, methods=["GET"])

# Single-port container mode: serve exported React frontend from Starlette when enabled
if os.getenv("SHOPCART_SERVE_STATIC") == "1":
    _client_dir = Path(__file__).resolve().parents[1] / ".web" / "build" / "client"
    if _client_dir.exists():
        async def _spa_fallback(request):
            req_path = request.path_params.get("full_path", "").lstrip("/")
            candidate = _client_dir / req_path
            if req_path and candidate.is_file():
                return FileResponse(candidate)
            route_index = _client_dir / req_path / "index.html"
            if req_path and route_index.is_file():
                return FileResponse(route_index)
            return FileResponse(_client_dir / "index.html")

        app._api.mount("/assets", StaticFiles(directory=str(_client_dir / "assets")), name="client_assets")
        app._api.add_route("/", _spa_fallback, methods=["GET"])
        app._api.add_route("/{full_path:path}", _spa_fallback, methods=["GET"])
