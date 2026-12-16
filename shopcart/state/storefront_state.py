"""User storefront, shopping cart, wishlist, realtime sync, and checkout state."""

import json
from typing import Optional
import uuid

import reflex as rx
from reflex.config import get_config

from shopcart.db.database import init_db
from shopcart.db.models import (
    CartItemRecord,
    CategoryRecord,
    OrderRecord,
    ProductRecord,
)
from shopcart.db.repository import (
    add_to_cart,
    checkout_cart,
    clamp_cart_to_stock,
    list_cart_items,
    list_categories,
    list_orders,
    list_products,
    list_wishlist_ids,
    remove_from_cart,
    set_cart_quantity,
    toggle_wishlist,
)
from shopcart.realtime import create_stream_token
from shopcart.state.auth_state import AuthState
from shopcart.utils import format_php


class StorefrontState(rx.State):
    """Manages customer storefront browsing, wishlist, cart drawer, realtime sync, and checkout."""

    products: list[ProductRecord] = []
    categories: list[CategoryRecord] = []
    cart_items: list[CartItemRecord] = []
    orders: list[OrderRecord] = []
    wishlist_ids: list[int] = []

    # Storefront search, filters, sorting, and view mode
    search_query: str = ""
    selected_category: str = "All"
    sort_by: str = "Featured"
    view_mode: str = "grid"  # "grid" | "list"
    filter_drawer_open: bool = False
    in_stock_only: bool = False
    min_price_input: str = ""
    max_price_input: str = ""
    recent_searches: list[str] = []
    search_focused: bool = False
    is_loading: bool = False

    # Quick-view modal
    detail_modal_open: bool = False
    selected_product: Optional[ProductRecord] = None
    quick_view_qty: int = 1

    # Mini-cart drawer & checkout
    cart_drawer_open: bool = False
    checkout_modal_open: bool = False
    last_confirmed_order: Optional[OrderRecord] = None
    checkout_idempotency_key: str = ""
    failed_image_ids: list[int] = []
    last_added_product_id: int = 0
    cart_pop_seq: int = 0

    # Realtime SSE & UI accessibility
    stream_token: str = ""
    connection_status: str = "Connecting..."
    flashed_product_ids: list[int] = []
    live_announcement: str = ""
    mobile_nav_open: bool = False
    dark_mode: bool = False

    def set_search_query(self, value: str) -> None:
        self.search_query = value

    def set_selected_category(self, value: str) -> None:
        self.selected_category = value

    def set_sort_by(self, value: str) -> None:
        self.sort_by = value

    def set_view_mode(self, mode: str) -> None:
        self.view_mode = mode

    def set_filter_drawer_open(self, open_val: bool) -> None:
        self.filter_drawer_open = open_val

    def set_in_stock_only(self, val: bool) -> None:
        self.in_stock_only = val

    def set_min_price_input(self, val: str) -> None:
        self.min_price_input = val

    def set_max_price_input(self, val: str) -> None:
        self.max_price_input = val

    def set_search_focused(self, focused: bool) -> None:
        self.search_focused = focused

    def set_mobile_nav_open(self, open_val: bool) -> None:
        self.mobile_nav_open = open_val

    def set_connection_status(self, status: str) -> None:
        self.connection_status = status

    def toggle_dark_mode(self) -> rx.event.EventSpec:
        self.dark_mode = not self.dark_mode
        theme_val = "dark" if self.dark_mode else "light"
        return rx.call_script(f"document.documentElement.setAttribute('data-theme', '{theme_val}');")

    def clear_filters(self) -> None:
        self.in_stock_only = False
        self.min_price_input = ""
        self.max_price_input = ""
        self.selected_category = "All"

    def clear_search(self) -> None:
        self.search_query = ""

    def submit_search(self) -> None:
        term = self.search_query.strip()
        if term and term not in self.recent_searches:
            self.recent_searches = [term] + self.recent_searches[:4]
        self.search_focused = False

    def select_search_suggestion(self, term: str) -> None:
        self.search_query = term
        self.submit_search()

    def mark_image_failed(self, product_id: int) -> None:
        if product_id not in self.failed_image_ids:
            self.failed_image_ids = self.failed_image_ids + [product_id]

    async def load_storefront_data(self):
        """Verify user access and load active products, wishlist, cart, and order history."""
        auth = await self.get_state(AuthState)
        guard = auth.require_user()
        if guard is not None:
            return guard
        self.stream_token = create_stream_token(auth.current_user_id, auth.current_role)
        self.refresh_storefront(auth.current_user_id)
        api_url = (get_config().api_url or "http://localhost:8000").rstrip("/")
        return rx.call_script(
            f"window.__SC_PENDING_RT={{token:'{self.stream_token}',apiUrl:'{api_url}'}};"
            f"window.shopcartRealtime && window.shopcartRealtime.connect('{self.stream_token}','{api_url}');"
        )

    def refresh_storefront(self, user_id: int) -> None:
        """Reload active products, categories, wishlist, cart items, and user orders."""
        init_db()
        self.categories = list_categories()
        self.products = list_products(include_archived=False)
        if user_id > 0:
            self.cart_items = list_cart_items(user_id)
            self.orders = list_orders(user_id=user_id)
            self.wishlist_ids = list_wishlist_ids(user_id)
        else:
            self.cart_items = []
            self.orders = []
            self.wishlist_ids = []
        if not self.checkout_idempotency_key:
            self.checkout_idempotency_key = str(uuid.uuid4())
        if self.selected_product is not None:
            refreshed = next(
                (p for p in self.products if p.id == self.selected_product.id), None
            )
            self.selected_product = refreshed

    # ------------------------------------------------------------------
    # Computed Properties
    # ------------------------------------------------------------------

    @rx.var
    def category_options(self) -> list[str]:
        return ["All"] + [c.name for c in self.categories]

    @rx.var
    def active_filter_count(self) -> int:
        count = 0
        if self.in_stock_only:
            count += 1
        if self.min_price_input.strip():
            count += 1
        if self.max_price_input.strip():
            count += 1
        return count

    @rx.var
    def filtered_products(self) -> list[ProductRecord]:
        items = list(self.products)
        if self.selected_category != "All":
            items = [p for p in items if p.category_name == self.selected_category]
        if self.in_stock_only:
            items = [p for p in items if p.stock_qty > 0]

        try:
            if self.min_price_input.strip():
                min_p = float(self.min_price_input)
                items = [p for p in items if p.price >= min_p]
        except ValueError:
            pass
        try:
            if self.max_price_input.strip():
                max_p = float(self.max_price_input)
                items = [p for p in items if p.price <= max_p]
        except ValueError:
            pass

        q = self.search_query.strip().lower()
        if q:
            items = [
                p
                for p in items
                if q in p.name.lower()
                or q in p.description.lower()
                or q in p.category_name.lower()
            ]

        if self.sort_by == "Price: Low to High":
            items.sort(key=lambda p: p.price)
        elif self.sort_by == "Price: High to Low":
            items.sort(key=lambda p: p.price, reverse=True)
        elif self.sort_by == "Newest":
            items.sort(key=lambda p: p.id, reverse=True)
        elif self.sort_by == "Popular":
            items.sort(key=lambda p: (p.review_count, p.rating, -p.id), reverse=True)
        else:
            # Featured: in-stock items first, then newest
            items.sort(key=lambda p: (p.stock_qty > 0, p.id), reverse=True)

        return items

    @rx.var
    def filtered_count_label(self) -> str:
        n = len(self.filtered_products)
        noun = "product" if n == 1 else "products"
        return f"Showing {n} {noun}"

    @rx.var
    def search_suggestions(self) -> list[str]:
        q = self.search_query.strip().lower()
        if not q:
            return []
        matches = [p.name for p in self.products if q in p.name.lower()]
        return matches[:5]

    @rx.var
    def cart_qty_by_product(self) -> dict[int, int]:
        return {item.product_id: item.quantity for item in self.cart_items}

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
    # Quick View, Wishlist & Cart Actions
    # ------------------------------------------------------------------

    def open_product_detail(self, product: ProductRecord) -> None:
        self.selected_product = product
        self.quick_view_qty = 1
        self.detail_modal_open = True

    def close_product_detail(self) -> None:
        self.detail_modal_open = False

    def increment_quick_view_qty(self) -> None:
        if self.selected_product and self.quick_view_qty < self.selected_product.stock_qty:
            self.quick_view_qty += 1

    def decrement_quick_view_qty(self) -> None:
        if self.quick_view_qty > 1:
            self.quick_view_qty -= 1

    def open_cart_drawer(self) -> None:
        self.cart_drawer_open = True

    def close_cart_drawer(self) -> None:
        self.cart_drawer_open = False

    async def toggle_wishlist_item(self, product_id: int):
        auth = await self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")
        added = toggle_wishlist(auth.current_user_id, product_id)
        self.wishlist_ids = list_wishlist_ids(auth.current_user_id)
        msg = "Saved to wishlist." if added else "Removed from wishlist."
        return rx.toast.info(msg)

    async def add_product_to_cart(self, product_id: int, delta: int = 1):
        auth = await self.get_state(AuthState)
        if not auth.is_authenticated:
            return rx.redirect("/login")
        try:
            add_to_cart(auth.current_user_id, product_id, delta=delta)
        except ValueError as exc:
            self.refresh_storefront(auth.current_user_id)
            return rx.toast.error(str(exc))

        self.last_added_product_id = product_id
        self.cart_pop_seq += 1
        self.refresh_storefront(auth.current_user_id)
        self.live_announcement = f"Added to cart. Cart now has {self.cart_count} items."
        return [
            rx.call_script(f"window.shopcartFlyToCart && window.shopcartFlyToCart({product_id});"),
            rx.toast.success("Added to cart"),
        ]

    async def add_quick_view_to_cart(self):
        if self.selected_product is None:
            return
        res = await self.add_product_to_cart(self.selected_product.id, delta=self.quick_view_qty)
        self.detail_modal_open = False
        return res

    async def undo_last_add(self):
        if self.last_added_product_id <= 0:
            return
        auth = await self.get_state(AuthState)
        current_qty = self.cart_qty_by_product.get(self.last_added_product_id, 0)
        if current_qty > 0:
            set_cart_quantity(auth.current_user_id, self.last_added_product_id, current_qty - 1)
        self.last_added_product_id = 0
        self.refresh_storefront(auth.current_user_id)
        return rx.toast.info("Undid last item added.")

    async def increment_cart_item(self, product_id: int, current_qty: int):
        auth = await self.get_state(AuthState)
        try:
            set_cart_quantity(auth.current_user_id, product_id, current_qty + 1)
        except ValueError as exc:
            self.refresh_storefront(auth.current_user_id)
            return rx.toast.error(str(exc))
        self.cart_pop_seq += 1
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
        self.cart_drawer_open = False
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

    # ------------------------------------------------------------------
    # Realtime SSE Handler
    # ------------------------------------------------------------------

    async def sync_from_realtime(self, payload_json: str = ""):
        """Merge incoming SSE product/stock update, clamp cart, and notify user."""
        auth = await self.get_state(AuthState)
        if not auth.is_authenticated:
            return

        old_prices = {item.product_id: item.unit_price for item in self.cart_items}
        notices = clamp_cart_to_stock(auth.current_user_id)
        self.refresh_storefront(auth.current_user_id)

        events: list = []
        for msg in notices:
            events.append(rx.toast.warning(msg))

        # Check if any cart item's price changed live
        for item in self.cart_items:
            old_p = old_prices.get(item.product_id)
            if old_p is not None and abs(old_p - item.unit_price) > 0.001:
                events.append(
                    rx.toast.info(
                        f"Price updated for {item.product_name}: {item.unit_price_display}."
                    )
                )

        if payload_json:
            try:
                data = json.loads(payload_json)
                pid = int(data.get("productId", 0))
                if pid > 0 and pid not in self.flashed_product_ids:
                    self.flashed_product_ids = self.flashed_product_ids + [pid]
                    self.live_announcement = "Product stock updated in real time."
            except (ValueError, TypeError):
                pass

        return events if events else None

    def clear_flash(self, product_id: int) -> None:
        if product_id in self.flashed_product_ids:
            self.flashed_product_ids = [i for i in self.flashed_product_ids if i != product_id]
