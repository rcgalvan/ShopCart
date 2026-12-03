"""User storefront, shopping cart, and checkout state."""

from typing import Optional
import uuid

import reflex as rx

from shopcart.db.database import init_db
from shopcart.utils import format_php
from shopcart.db.models import (
    CartItemRecord,
    CategoryRecord,
    OrderRecord,
    ProductRecord,
)
from shopcart.db.repository import (
    add_to_cart,
    checkout_cart,
    list_cart_items,
    list_categories,
    list_orders,
    list_products,
    remove_from_cart,
    set_cart_quantity,
)
from shopcart.state.auth_state import AuthState


class StorefrontState(rx.State):
    """Manages customer storefront browsing, shopping cart, and atomic checkout."""

    products: list[ProductRecord] = []
    categories: list[CategoryRecord] = []
    cart_items: list[CartItemRecord] = []
    orders: list[OrderRecord] = []

    # Storefront filters
    search_query: str = ""
    selected_category: str = "All"

    # Product detail modal
    detail_modal_open: bool = False
    selected_product: Optional[ProductRecord] = None

    # Checkout & confirmation
    checkout_modal_open: bool = False
    last_confirmed_order: Optional[OrderRecord] = None
    checkout_idempotency_key: str = ""
    failed_image_ids: list[int] = []

    def mark_image_failed(self, product_id: int) -> None:
        if product_id not in self.failed_image_ids:
            self.failed_image_ids = self.failed_image_ids + [product_id]

    def set_search_query(self, value: str) -> None:
        self.search_query = value

    def set_selected_category(self, value: str) -> None:
        self.selected_category = value

    async def load_storefront_data(self):
        """Verify user access and load active products, cart, and order history."""
        auth = await self.get_state(AuthState)
        guard = auth.require_user()
        if guard is not None:
            return guard
        self.refresh_storefront(auth.current_user_id)

    def refresh_storefront(self, user_id: int) -> None:
        """Reload active products, categories, cart items, and user orders."""
        init_db()
        self.categories = list_categories()
        self.products = list_products(include_archived=False)
        if user_id > 0:
            self.cart_items = list_cart_items(user_id)
            self.orders = list_orders(user_id=user_id)
        else:
            self.cart_items = []
            self.orders = []
        if not self.checkout_idempotency_key:
            self.checkout_idempotency_key = str(uuid.uuid4())

    # ------------------------------------------------------------------
    # Computed Properties
    # ------------------------------------------------------------------

    @rx.var
    def category_options(self) -> list[str]:
        return ["All"] + [c.name for c in self.categories]

    @rx.var
    def filtered_products(self) -> list[ProductRecord]:
        items = list(self.products)
        if self.selected_category != "All":
            items = [p for p in items if p.category_name == self.selected_category]
        q = self.search_query.strip().lower()
        if q:
            items = [
                p
                for p in items
                if q in p.name.lower()
                or q in p.description.lower()
                or q in p.category_name.lower()
            ]
        return items

    @rx.var
    def cart_count(self) -> int:
        return sum(item.quantity for item in self.cart_items)

    @rx.var
    def cart_subtotal(self) -> float:
        return round(sum(item.line_total for item in self.cart_items), 2)

    @rx.var
    def cart_subtotal_display(self) -> str:
        return format_php(self.cart_subtotal)

    @rx.var
    def cart_total_display(self) -> str:
        return format_php(self.cart_subtotal)

    @rx.var
    def active_products_count(self) -> int:
        return len(self.products)

    @rx.var
    def user_orders_count(self) -> int:
        return len(self.orders)

    # ------------------------------------------------------------------
    # Storefront & Cart Actions
    # ------------------------------------------------------------------

    def open_product_detail(self, product: ProductRecord) -> None:
        self.selected_product = product
        self.detail_modal_open = True

    def close_product_detail(self) -> None:
        self.detail_modal_open = False

    async def add_product_to_cart(self, product_id: int):
        auth = await self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")
        try:
            add_to_cart(auth.current_user_id, product_id, delta=1)
        except ValueError as exc:
            self.refresh_storefront(auth.current_user_id)
            return rx.toast.error(str(exc))

        self.refresh_storefront(auth.current_user_id)
        return rx.toast.success("Added to your shopping cart.")

    async def increment_cart_item(self, product_id: int, current_qty: int):
        auth = await self.get_state(AuthState)
        try:
            set_cart_quantity(auth.current_user_id, product_id, current_qty + 1)
        except ValueError as exc:
            self.refresh_storefront(auth.current_user_id)
            return rx.toast.error(str(exc))
        self.refresh_storefront(auth.current_user_id)

    async def decrement_cart_item(self, product_id: int, current_qty: int):
        auth = await self.get_state(AuthState)
        try:
            set_cart_quantity(auth.current_user_id, product_id, current_qty - 1)
        except ValueError as exc:
            return rx.toast.error(str(exc))
        self.refresh_storefront(auth.current_user_id)

    async def remove_cart_item(self, product_id: int):
        auth = await self.get_state(AuthState)
        remove_from_cart(auth.current_user_id, product_id)
        self.refresh_storefront(auth.current_user_id)
        return rx.toast.info("Item removed from cart.")

    def open_checkout_modal(self):
        if not self.cart_items:
            return rx.toast.warning("Your cart is empty.")
        self.checkout_idempotency_key = str(uuid.uuid4())
        self.checkout_modal_open = True

    def close_checkout_modal(self) -> None:
        self.checkout_modal_open = False

    async def confirm_checkout(self):
        """Execute atomic checkout, deduct stock, clear cart, and show confirmation."""
        auth = await self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")

        if not self.checkout_idempotency_key:
            self.checkout_idempotency_key = str(uuid.uuid4())

        try:
            order = checkout_cart(auth.current_user_id, self.checkout_idempotency_key)
        except ValueError as exc:
            self.checkout_modal_open = False
            self.refresh_storefront(auth.current_user_id)
            return rx.toast.error(str(exc))

        self.last_confirmed_order = order
        self.checkout_modal_open = False
        self.checkout_idempotency_key = str(uuid.uuid4())
        self.refresh_storefront(auth.current_user_id)
        return rx.toast.success(
            f"Order {order.order_code} confirmed! Total: {order.total_display}"
        )

    def dismiss_order_confirmation(self) -> None:
        self.last_confirmed_order = None
