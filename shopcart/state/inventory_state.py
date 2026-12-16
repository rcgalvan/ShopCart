"""Admin inventory, stock monitoring, and order management state."""

import reflex as rx
from reflex.config import get_config

from shopcart.db.database import init_db
from shopcart.db.models import CategoryRecord, OrderRecord, ProductRecord
from shopcart.utils import format_php
from shopcart.db.repository import (
    create_product,
    delete_product,
    get_thresholds,
    list_categories,
    list_orders,
    list_products,
    set_manual_stock_status,
    set_product_archived,
    update_product,
    update_thresholds,
)
from shopcart.realtime import create_stream_token
from shopcart.state.auth_state import AuthState


class InventoryState(rx.State):
    """Manages Admin dashboard KPIs, product CRUD, stock tags, and order logs."""

    products: list[ProductRecord] = []
    categories: list[CategoryRecord] = []
    orders: list[OrderRecord] = []

    # Filters & sorting
    search_query: str = ""
    category_filter: str = "All"
    status_filter: str = "All"
    archive_filter: str = "Active"  # "Active" | "Archived" | "All"
    sort_by: str = "Newest"  # "Newest" | "Name (A-Z)" | "Price (High-Low)" | "Price (Low-High)" | "Stock (Low-High)" | "Stock (High-Low)"

    # Thresholds
    low_stock_threshold: int = 10
    overstock_threshold: int = 100
    low_thresh_input: str = "10"
    over_thresh_input: str = "100"

    # Product Modal (Create / Edit)
    product_modal_open: bool = False
    is_editing: bool = False
    editing_product_id: int = 0
    form_name: str = ""
    form_category_id: str = ""
    form_description: str = ""
    form_price: str = ""
    form_stock_qty: str = ""
    form_image_url: str = ""
    form_manual_status: str = ""  # "" = Auto
    form_error: str = ""

    # Delete / Archive confirm
    delete_modal_open: bool = False
    delete_target_id: int = 0
    delete_target_name: str = ""

    def set_search_query(self, value: str) -> None:
        self.search_query = value

    def set_category_filter(self, value: str) -> None:
        self.category_filter = value

    def set_status_filter(self, value: str) -> None:
        self.status_filter = value

    def set_archive_filter(self, value: str) -> None:
        self.archive_filter = value

    def set_sort_by(self, value: str) -> None:
        self.sort_by = value

    def set_low_thresh_input(self, value: str) -> None:
        self.low_thresh_input = value

    def set_over_thresh_input(self, value: str) -> None:
        self.over_thresh_input = value

    def set_form_name(self, value: str) -> None:
        self.form_name = value

    def set_form_category_id(self, value: str) -> None:
        self.form_category_id = value

    def set_form_description(self, value: str) -> None:
        self.form_description = value

    def set_form_price(self, value: str) -> None:
        self.form_price = value

    def set_form_stock_qty(self, value: str) -> None:
        self.form_stock_qty = value

    def set_form_image_url(self, value: str) -> None:
        self.form_image_url = value

    def set_form_manual_status(self, value: str) -> None:
        self.form_manual_status = value

    async def load_admin_data(self):
        """Verify admin access and load fresh inventory, categories, thresholds, and orders."""
        auth = await self.get_state(AuthState)
        guard = auth.require_admin()
        if guard is not None:
            return guard
        self.refresh_all()
        token = create_stream_token(auth.current_user_id, auth.current_role)
        api_url = (get_config().api_url or "http://localhost:8000").rstrip("/")
        return rx.call_script(
            f"window.__SC_PENDING_RT={{token:'{token}',apiUrl:'{api_url}'}};"
            f"window.shopcartRealtime && window.shopcartRealtime.connect('{token}','{api_url}');"
        )

    def refresh_all(self) -> None:
        """Reload all inventory, category, threshold, and order records from SQLite."""
        init_db()
        self.categories = list_categories()
        self.products = list_products(include_archived=True)
        self.orders = list_orders(user_id=None)
        low_t, over_t = get_thresholds()
        self.low_stock_threshold = low_t
        self.overstock_threshold = over_t
        self.low_thresh_input = str(low_t)
        self.over_thresh_input = str(over_t)
        if not self.form_category_id and self.categories:
            self.form_category_id = str(self.categories[0].id)

    # ------------------------------------------------------------------
    # Computed KPIs
    # ------------------------------------------------------------------

    @rx.var
    def active_products(self) -> list[ProductRecord]:
        return [p for p in self.products if not p.is_archived]

    @rx.var
    def total_products_count(self) -> int:
        return len(self.active_products)

    @rx.var
    def total_inventory_value_display(self) -> str:
        total = sum(p.price * p.stock_qty for p in self.active_products)
        return format_php(total)

    @rx.var
    def total_available_units(self) -> int:
        return sum(p.stock_qty for p in self.active_products)

    @rx.var
    def low_stock_count(self) -> int:
        return sum(1 for p in self.active_products if p.stock_status == "Low Stock")

    @rx.var
    def overstock_count(self) -> int:
        return sum(1 for p in self.active_products if p.stock_status == "Overstock")

    @rx.var
    def out_of_stock_count(self) -> int:
        return sum(1 for p in self.active_products if p.stock_status == "Out of Stock")

    @rx.var
    def total_orders_count(self) -> int:
        return len(self.orders)

    @rx.var
    def total_revenue_display(self) -> str:
        total = sum(o.total_amount for o in self.orders)
        return format_php(total)

    @rx.var
    def recent_orders(self) -> list[OrderRecord]:
        return self.orders[:6]

    @rx.var
    def low_or_out_products(self) -> list[ProductRecord]:
        return [
            p
            for p in self.active_products
            if p.stock_status in ("Low Stock", "Out of Stock")
        ][:6]

    @rx.var
    def category_options(self) -> list[str]:
        return ["All"] + [c.name for c in self.categories]

    @rx.var
    def filtered_products(self) -> list[ProductRecord]:
        items = list(self.products)
        if self.archive_filter == "Active":
            items = [p for p in items if not p.is_archived]
        elif self.archive_filter == "Archived":
            items = [p for p in items if p.is_archived]

        if self.category_filter != "All":
            items = [p for p in items if p.category_name == self.category_filter]

        if self.status_filter != "All":
            items = [p for p in items if p.stock_status == self.status_filter]

        q = self.search_query.strip().lower()
        if q:
            items = [
                p
                for p in items
                if q in p.name.lower()
                or q in p.description.lower()
                or q in p.category_name.lower()
            ]

        if self.sort_by == "Name (A-Z)":
            items.sort(key=lambda p: p.name.lower())
        elif self.sort_by == "Price (High-Low)":
            items.sort(key=lambda p: p.price, reverse=True)
        elif self.sort_by == "Price (Low-High)":
            items.sort(key=lambda p: p.price)
        elif self.sort_by == "Stock (Low-High)":
            items.sort(key=lambda p: p.stock_qty)
        elif self.sort_by == "Stock (High-Low)":
            items.sort(key=lambda p: p.stock_qty, reverse=True)
        else:
            items.sort(key=lambda p: p.id, reverse=True)

        return items

    # ------------------------------------------------------------------
    # CRUD & Stock Status Actions
    # ------------------------------------------------------------------

    def open_create_modal(self) -> None:
        self.is_editing = False
        self.editing_product_id = 0
        self.form_name = ""
        self.form_category_id = str(self.categories[0].id) if self.categories else "1"
        self.form_description = ""
        self.form_price = ""
        self.form_stock_qty = "10"
        self.form_image_url = ""
        self.form_manual_status = "Auto"
        self.form_error = ""
        self.product_modal_open = True

    def open_edit_modal(self, product: ProductRecord) -> None:
        self.is_editing = True
        self.editing_product_id = product.id
        self.form_name = product.name
        self.form_category_id = str(product.category_id)
        self.form_description = product.description
        self.form_price = f"{product.price:.2f}"
        self.form_stock_qty = str(product.stock_qty)
        self.form_image_url = product.image_url
        self.form_manual_status = product.manual_status if product.manual_status else "Auto"
        self.form_error = ""
        self.product_modal_open = True

    def close_product_modal(self) -> None:
        self.product_modal_open = False
        self.form_error = ""

    def save_product(self):
        """Create or update a product and reload inventory."""
        self.form_error = ""
        try:
            cat_id = int(self.form_category_id)
        except (ValueError, TypeError):
            self.form_error = "Please select a valid category."
            return

        try:
            price = float(self.form_price)
        except (ValueError, TypeError):
            self.form_error = "Price must be a valid number."
            return

        try:
            stock_qty = int(self.form_stock_qty)
        except (ValueError, TypeError):
            self.form_error = "Stock quantity must be a whole number."
            return

        manual_val = "" if self.form_manual_status in ("", "Auto") else self.form_manual_status

        try:
            if self.is_editing:
                update_product(
                    product_id=self.editing_product_id,
                    name=self.form_name,
                    category_id=cat_id,
                    description=self.form_description,
                    price=price,
                    stock_qty=stock_qty,
                    image_url=self.form_image_url,
                    manual_status=manual_val,
                )
                msg = f"Updated '{self.form_name.strip()}'."
            else:
                create_product(
                    name=self.form_name,
                    category_id=cat_id,
                    description=self.form_description,
                    price=price,
                    stock_qty=stock_qty,
                    image_url=self.form_image_url,
                    manual_status=manual_val,
                )
                msg = f"Added '{self.form_name.strip()}' to inventory."
        except ValueError as exc:
            self.form_error = str(exc)
            return

        self.product_modal_open = False
        self.refresh_all()
        return rx.toast.success(msg)

    def change_manual_status(self, product_id: int, status_choice: str):
        """Allow quick stock status tagging directly from the inventory table."""
        manual_val = "" if status_choice in ("", "Auto") else status_choice
        set_manual_stock_status(product_id, manual_val)
        self.refresh_all()
        return rx.toast.info("Stock status updated.")

    def toggle_archive_product(self, product_id: int, currently_archived: bool):
        """Archive or restore a product."""
        set_product_archived(product_id, not currently_archived)
        self.refresh_all()
        if currently_archived:
            return rx.toast.success("Product restored to active catalog.")
        return rx.toast.info("Product archived and hidden from storefront.")

    def open_delete_modal(self, product: ProductRecord) -> None:
        self.delete_target_id = product.id
        self.delete_target_name = product.name
        self.delete_modal_open = True

    def close_delete_modal(self) -> None:
        self.delete_modal_open = False

    def confirm_delete_product(self):
        """Delete product (or archive if referenced by past orders)."""
        delete_product(self.delete_target_id)
        self.delete_modal_open = False
        self.refresh_all()
        return rx.toast.success(f"Removed '{self.delete_target_name}' from active inventory.")

    def save_thresholds(self):
        """Update global Low Stock and Overstock thresholds."""
        try:
            low_v = int(self.low_thresh_input)
            over_v = int(self.over_thresh_input)
            update_thresholds(low_v, over_v)
        except ValueError as exc:
            return rx.toast.error(str(exc))
        self.refresh_all()
        return rx.toast.success("Stock thresholds updated.")
