"""Page exports for ShopCart."""

from shopcart.pages.admin_analytics import admin_analytics_page
from shopcart.pages.admin_dashboard import admin_dashboard_page
from shopcart.pages.admin_inventory import admin_inventory_page
from shopcart.pages.admin_orders import admin_orders_page
from shopcart.pages.login import login_page
from shopcart.pages.user_cart import user_cart_page
from shopcart.pages.user_orders import user_orders_page
from shopcart.pages.user_storefront import user_storefront_page

__all__ = [
    "admin_analytics_page",
    "admin_dashboard_page",
    "admin_inventory_page",
    "admin_orders_page",
    "login_page",
    "user_cart_page",
    "user_orders_page",
    "user_storefront_page",
]
