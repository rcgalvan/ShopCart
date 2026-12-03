"""Typed domain models for ShopCart database records and UI state."""

from dataclasses import dataclass, field


@dataclass
class UserRecord:
    """Authenticated user or admin account record."""

    id: int
    email: str
    full_name: str
    role: str  # "admin" | "user"
    created_at: str


@dataclass
class CategoryRecord:
    """Product category record."""

    id: int
    name: str
    description: str


@dataclass
class ProductRecord:
    """Inventory product record with computed stock status."""

    id: int
    name: str
    category_id: int
    category_name: str
    description: str
    price: float
    price_display: str
    stock_qty: int
    image_url: str
    manual_status: str  # "" for automatic, or explicit override
    stock_status: str  # "Available" | "Low Stock" | "Overstock" | "Out of Stock"
    inventory_value_display: str
    is_archived: bool
    created_at: str
    updated_at: str
    rating: float = 0.0
    review_count: int = 0


@dataclass
class CartItemRecord:
    """Shopping cart line item joined with live product stock."""

    id: int
    product_id: int
    product_name: str
    category_name: str
    image_url: str
    unit_price: float
    unit_price_display: str
    quantity: int
    available_stock: int
    stock_status: str
    line_total: float
    line_total_display: str


@dataclass
class OrderItemRecord:
    """Line item belonging to a completed order."""

    id: int
    order_id: int
    product_id: int
    product_name: str
    unit_price: float
    unit_price_display: str
    quantity: int
    line_total: float
    line_total_display: str


@dataclass
class OrderRecord:
    """Completed customer order and checkout record."""

    id: int
    order_code: str
    user_id: int
    customer_name: str
    customer_email: str
    total_amount: float
    total_display: str
    item_count: int
    items_summary: str
    status: str
    created_at: str
    items: list[OrderItemRecord] = field(default_factory=list)
