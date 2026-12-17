"""Transactional repository functions for ShopCart."""

from datetime import datetime, timedelta, timezone
import sqlite3
from typing import Optional

from shopcart.auth.security import hash_password, verify_password
from shopcart.config import DEFAULT_LOW_STOCK_THRESHOLD, DEFAULT_OVERSTOCK_THRESHOLD
from shopcart.db.database import get_connection
from shopcart.realtime import publish_product_event
from shopcart.utils import format_php
from shopcart.db.models import (
    AnalyticsSummary,
    CartItemRecord,
    CategoryRecord,
    CategoryRevenuePoint,
    CustomerSpendRow,
    DailyRevenuePoint,
    OrderItemRecord,
    OrderRecord,
    ProductRecord,
    ProductSalesRow,
    UserRecord,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def compute_stock_status(
    stock_qty: int,
    manual_status: str,
    low_threshold: int,
    over_threshold: int,
) -> str:
    """Resolve effective stock status from quantity, manual tag, and thresholds."""
    if stock_qty <= 0:
        return "Out of Stock"
    if manual_status in ("Available", "Low Stock", "Overstock", "Out of Stock"):
        return manual_status
    if stock_qty <= low_threshold:
        return "Low Stock"
    if stock_qty >= over_threshold:
        return "Overstock"
    return "Available"


def get_thresholds() -> tuple[int, int]:
    """Fetch (low_stock_threshold, overstock_threshold) from settings."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT key, value FROM settings WHERE key IN ('low_stock_threshold', 'overstock_threshold');"
        ).fetchall()
    mapping = {r["key"]: int(r["value"]) for r in rows}
    return mapping.get("low_stock_threshold", DEFAULT_LOW_STOCK_THRESHOLD), mapping.get(
        "overstock_threshold", DEFAULT_OVERSTOCK_THRESHOLD
    )


def update_thresholds(low_threshold: int, over_threshold: int) -> None:
    """Persist updated stock thresholds."""
    if low_threshold < 1 or over_threshold <= low_threshold:
        raise ValueError("Overstock threshold must be greater than low stock threshold (min 1).")
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('low_stock_threshold', ?);",
                (str(low_threshold),),
            )
            conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('overstock_threshold', ?);",
                (str(over_threshold),),
            )
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise


# ---------------------------------------------------------------------------
# Authentication & Users
# ---------------------------------------------------------------------------


def authenticate_user(email: str, password: str, expected_role: Optional[str] = None) -> Optional[UserRecord]:
    """Authenticate a user by email and password, optionally enforcing role."""
    clean_email = email.strip().lower()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, email, full_name, password_hash, role, created_at FROM users WHERE lower(email) = ?;",
            (clean_email,),
        ).fetchone()
    if not row:
        return None
    if not verify_password(password, row["password_hash"]):
        return None
    if expected_role and row["role"] != expected_role:
        return None
    return UserRecord(
        id=row["id"],
        email=row["email"],
        full_name=row["full_name"],
        role=row["role"],
        created_at=row["created_at"],
    )


def register_customer(email: str, full_name: str, password: str) -> UserRecord:
    """Register a new standard customer account."""
    clean_email = email.strip().lower()
    clean_name = full_name.strip()
    if not clean_email or "@" not in clean_email:
        raise ValueError("Please provide a valid email address.")
    if not clean_name:
        raise ValueError("Full name is required.")
    if len(password) < 6:
        raise ValueError("Password must be at least 6 characters.")

    now = _utc_now()
    pw_hash = hash_password(password)
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            existing = conn.execute(
                "SELECT id FROM users WHERE lower(email) = ?;", (clean_email,)
            ).fetchone()
            if existing:
                raise ValueError("An account with this email already exists.")
            cur = conn.execute(
                """
                INSERT INTO users (email, full_name, password_hash, role, created_at)
                VALUES (?, ?, ?, 'user', ?);
                """,
                (clean_email, clean_name, pw_hash, now),
            )
            user_id = int(cur.lastrowid)
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    return UserRecord(
        id=user_id,
        email=clean_email,
        full_name=clean_name,
        role="user",
        created_at=now,
    )


def get_user_by_id(user_id: int) -> Optional[UserRecord]:
    """Fetch a user by ID."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, email, full_name, role, created_at FROM users WHERE id = ?;",
            (user_id,),
        ).fetchone()
    if not row:
        return None
    return UserRecord(
        id=row["id"],
        email=row["email"],
        full_name=row["full_name"],
        role=row["role"],
        created_at=row["created_at"],
    )


# ---------------------------------------------------------------------------
# Categories & Products
# ---------------------------------------------------------------------------


def list_categories() -> list[CategoryRecord]:
    """Return all product categories ordered by name."""
    with get_connection() as conn:
        rows = conn.execute("SELECT id, name, description FROM categories ORDER BY name ASC;").fetchall()
    return [CategoryRecord(id=r["id"], name=r["name"], description=r["description"]) for r in rows]


def _row_to_product(row: sqlite3.Row, low_t: int, over_t: int) -> ProductRecord:
    price = float(row["price"])
    qty = int(row["stock_qty"])
    manual = row["manual_status"] or ""
    status = compute_stock_status(qty, manual, low_t, over_t)
    return ProductRecord(
        id=row["id"],
        name=row["name"],
        category_id=row["category_id"],
        category_name=row["category_name"],
        description=row["description"],
        price=price,
        price_display=format_php(price),
        stock_qty=qty,
        image_url=row["image_url"] or "",
        manual_status=manual,
        stock_status=status,
        inventory_value_display=format_php(price * qty),
        is_archived=bool(row["is_archived"]),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        rating=float(row["rating"]) if "rating" in row.keys() else 0.0,
        review_count=int(row["review_count"]) if "review_count" in row.keys() else 0,
    )


def list_products(include_archived: bool = True) -> list[ProductRecord]:
    """Return products joined with category names and computed stock status."""
    low_t, over_t = get_thresholds()
    where_clause = "" if include_archived else "WHERE p.is_archived = 0"
    with get_connection() as conn:
        rows = conn.execute(
            f"""
            SELECT p.*, c.name AS category_name
            FROM products p
            JOIN categories c ON c.id = p.category_id
            {where_clause}
            ORDER BY p.is_archived ASC, p.id DESC;
            """
        ).fetchall()
    return [_row_to_product(r, low_t, over_t) for r in rows]


def create_product(
    name: str,
    category_id: int,
    description: str,
    price: float,
    stock_qty: int,
    image_url: str = "",
    manual_status: str = "",
) -> ProductRecord:
    """Insert a new product into inventory."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Product name is required.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if stock_qty < 0:
        raise ValueError("Stock quantity cannot be negative.")

    now = _utc_now()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cur = conn.execute(
                """
                INSERT INTO products
                    (name, category_id, description, price, stock_qty, image_url, manual_status, is_archived, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?);
                """,
                (
                    clean_name,
                    category_id,
                    description.strip(),
                    round(float(price), 2),
                    int(stock_qty),
                    image_url.strip(),
                    manual_status.strip(),
                    now,
                    now,
                ),
            )
            new_id = int(cur.lastrowid)
            row = conn.execute(
                """
                SELECT p.*, c.name AS category_name
                FROM products p
                JOIN categories c ON c.id = p.category_id
                WHERE p.id = ?;
                """,
                (new_id,),
            ).fetchone()
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    low_t, over_t = get_thresholds()
    created = _row_to_product(row, low_t, over_t)
    publish_product_event(
        "product:updated",
        {
            "productId": created.id,
            "stock": created.stock_qty,
            "price": created.price,
            "isArchived": created.is_archived,
            "updatedAt": created.updated_at,
        },
    )
    return created


def update_product(
    product_id: int,
    name: str,
    category_id: int,
    description: str,
    price: float,
    stock_qty: int,
    image_url: str = "",
    manual_status: str = "",
) -> None:
    """Update an existing product's details, price, stock, or status tag."""
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Product name is required.")
    if price < 0:
        raise ValueError("Price cannot be negative.")
    if stock_qty < 0:
        raise ValueError("Stock quantity cannot be negative.")

    now = _utc_now()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            cur = conn.execute(
                """
                UPDATE products
                SET name = ?, category_id = ?, description = ?, price = ?,
                    stock_qty = ?, image_url = ?, manual_status = ?, updated_at = ?
                WHERE id = ?;
                """,
                (
                    clean_name,
                    category_id,
                    description.strip(),
                    round(float(price), 2),
                    int(stock_qty),
                    image_url.strip(),
                    manual_status.strip(),
                    now,
                    product_id,
                ),
            )
            if cur.rowcount == 0:
                raise ValueError("Product not found.")
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    publish_product_event(
        "product:updated",
        {
            "productId": product_id,
            "stock": int(stock_qty),
            "price": round(float(price), 2),
            "updatedAt": now,
        },
    )
    publish_product_event(
        "stock:updated",
        {"productId": product_id, "stock": int(stock_qty), "updatedAt": now},
    )


def set_product_archived(product_id: int, archived: bool) -> None:
    """Archive or restore a product."""
    now = _utc_now()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            conn.execute(
                "UPDATE products SET is_archived = ?, updated_at = ? WHERE id = ?;",
                (1 if archived else 0, now, product_id),
            )
            if archived:
                conn.execute("DELETE FROM cart_items WHERE product_id = ?;", (product_id,))
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    publish_product_event(
        "product:updated",
        {"productId": product_id, "isArchived": archived, "updatedAt": now},
    )


def delete_product(product_id: int) -> None:
    """Delete a product permanently if it has no historical order items, otherwise archive it."""
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            ordered = conn.execute(
                "SELECT COUNT(*) FROM order_items WHERE product_id = ?;", (product_id,)
            ).fetchone()[0]
            if ordered > 0:
                conn.execute(
                    "UPDATE products SET is_archived = 1, updated_at = ? WHERE id = ?;",
                    (_utc_now(), product_id),
                )
                conn.execute("DELETE FROM cart_items WHERE product_id = ?;", (product_id,))
            else:
                conn.execute("DELETE FROM products WHERE id = ?;", (product_id,))
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    publish_product_event(
        "product:updated",
        {"productId": product_id, "deleted": True, "updatedAt": _utc_now()},
    )


def set_manual_stock_status(product_id: int, manual_status: str) -> None:
    """Set or clear a manual stock status override on a product."""
    now = _utc_now()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            conn.execute(
                "UPDATE products SET manual_status = ?, updated_at = ? WHERE id = ?;",
                (manual_status, now, product_id),
            )
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    publish_product_event(
        "product:updated",
        {"productId": product_id, "manualStatus": manual_status, "updatedAt": now},
    )


# ---------------------------------------------------------------------------
# Shopping Cart & Atomic Checkout
# ---------------------------------------------------------------------------


def list_cart_items(user_id: int) -> list[CartItemRecord]:
    """Fetch active cart items for a user with real-time product stock."""
    low_t, over_t = get_thresholds()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT ci.id, ci.product_id, ci.quantity,
                   p.name AS product_name, p.price, p.stock_qty, p.image_url,
                   p.manual_status, p.is_archived, c.name AS category_name
            FROM cart_items ci
            JOIN products p ON p.id = ci.product_id
            JOIN categories c ON c.id = p.category_id
            WHERE ci.user_id = ? AND p.is_archived = 0
            ORDER BY ci.id ASC;
            """,
            (user_id,),
        ).fetchall()

    items: list[CartItemRecord] = []
    for r in rows:
        price = float(r["price"])
        qty = int(r["quantity"])
        avail = int(r["stock_qty"])
        line_total = round(price * qty, 2)
        status = compute_stock_status(avail, r["manual_status"] or "", low_t, over_t)
        items.append(
            CartItemRecord(
                id=r["id"],
                product_id=r["product_id"],
                product_name=r["product_name"],
                category_name=r["category_name"],
                image_url=r["image_url"] or "",
                unit_price=price,
                unit_price_display=format_php(price),
                quantity=qty,
                available_stock=avail,
                stock_status=status,
                line_total=line_total,
                line_total_display=format_php(line_total),
            )
        )
    return items


def add_to_cart(user_id: int, product_id: int, delta: int = 1) -> None:
    """Add or increment a product in the user's cart, enforcing available stock."""
    if delta <= 0:
        raise ValueError("Quantity must be positive.")

    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            prod = conn.execute(
                "SELECT id, name, stock_qty, is_archived FROM products WHERE id = ?;",
                (product_id,),
            ).fetchone()
            if not prod or prod["is_archived"] == 1:
                raise ValueError("This product is no longer available.")
            avail = int(prod["stock_qty"])
            if avail <= 0:
                raise ValueError(f"{prod['name']} is currently out of stock.")

            existing = conn.execute(
                "SELECT id, quantity FROM cart_items WHERE user_id = ? AND product_id = ?;",
                (user_id, product_id),
            ).fetchone()
            new_qty = (int(existing["quantity"]) if existing else 0) + delta
            if new_qty > avail:
                raise ValueError(
                    f"Cannot add more than {avail} available units of {prod['name']}."
                )

            if existing:
                conn.execute(
                    "UPDATE cart_items SET quantity = ? WHERE id = ?;",
                    (new_qty, existing["id"]),
                )
            else:
                conn.execute(
                    "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?);",
                    (user_id, product_id, new_qty),
                )
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise


def set_cart_quantity(user_id: int, product_id: int, quantity: int) -> None:
    """Set exact quantity for a cart item or remove if quantity <= 0."""
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            if quantity <= 0:
                conn.execute(
                    "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?;",
                    (user_id, product_id),
                )
                conn.execute("COMMIT;")
                return

            prod = conn.execute(
                "SELECT name, stock_qty, is_archived FROM products WHERE id = ?;",
                (product_id,),
            ).fetchone()
            if not prod or prod["is_archived"] == 1:
                raise ValueError("This product is no longer available.")
            avail = int(prod["stock_qty"])
            if quantity > avail:
                raise ValueError(
                    f"Only {avail} units of {prod['name']} are available in stock."
                )

            conn.execute(
                "UPDATE cart_items SET quantity = ? WHERE user_id = ? AND product_id = ?;",
                (quantity, user_id, product_id),
            )
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise


def remove_from_cart(user_id: int, product_id: int) -> None:
    """Remove a product from the user's cart."""
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            conn.execute(
                "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?;",
                (user_id, product_id),
            )
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise


def checkout_cart(user_id: int, idempotency_key: str) -> OrderRecord:
    """Atomically validate stock, deduct inventory, create order, and clear cart."""
    now = _utc_now()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            existing_order = conn.execute(
                "SELECT id FROM orders WHERE idempotency_key = ?;",
                (idempotency_key,),
            ).fetchone()
            if existing_order:
                conn.execute("COMMIT;")
                return get_order_by_id(existing_order["id"])  # type: ignore[return-value]

            user = conn.execute(
                "SELECT id, full_name, email FROM users WHERE id = ?;",
                (user_id,),
            ).fetchone()
            if not user:
                raise ValueError("User session is invalid.")

            cart_rows = conn.execute(
                """
                SELECT ci.product_id, ci.quantity, p.name, p.price, p.stock_qty, p.is_archived
                FROM cart_items ci
                JOIN products p ON p.id = ci.product_id
                WHERE ci.user_id = ?;
                """,
                (user_id,),
            ).fetchall()

            if not cart_rows:
                raise ValueError("Your shopping cart is empty.")

            total_amount = 0.0
            for item in cart_rows:
                if item["is_archived"] == 1:
                    raise ValueError(f"{item['name']} is no longer available for purchase.")
                qty = int(item["quantity"])
                avail = int(item["stock_qty"])
                if qty <= 0 or avail < qty:
                    raise ValueError(
                        f"Insufficient stock for {item['name']} (requested {qty}, available {avail})."
                    )
                total_amount += float(item["price"]) * qty

            total_amount = round(total_amount, 2)

            for item in cart_rows:
                cur = conn.execute(
                    """
                    UPDATE products
                    SET stock_qty = stock_qty - ?, updated_at = ?
                    WHERE id = ? AND stock_qty >= ? AND is_archived = 0;
                    """,
                    (int(item["quantity"]), now, item["product_id"], int(item["quantity"])),
                )
                if cur.rowcount != 1:
                    raise ValueError(f"Stock changed for {item['name']}. Please review your cart.")

            next_seq = conn.execute("SELECT COALESCE(MAX(id), 0) + 1001 FROM orders;").fetchone()[0]
            order_code = f"ORD-{next_seq}"

            order_cur = conn.execute(
                """
                INSERT INTO orders
                    (order_code, user_id, customer_name, customer_email, total_amount, status, idempotency_key, created_at)
                VALUES (?, ?, ?, ?, ?, 'Completed', ?, ?);
                """,
                (
                    order_code,
                    user_id,
                    user["full_name"],
                    user["email"],
                    total_amount,
                    idempotency_key,
                    now,
                ),
            )
            order_id = int(order_cur.lastrowid)

            for item in cart_rows:
                unit_price = float(item["price"])
                qty = int(item["quantity"])
                line_total = round(unit_price * qty, 2)
                conn.execute(
                    """
                    INSERT INTO order_items
                        (order_id, product_id, product_name, unit_price, quantity, line_total)
                    VALUES (?, ?, ?, ?, ?, ?);
                    """,
                    (order_id, item["product_id"], item["name"], unit_price, qty, line_total),
                )

            conn.execute("DELETE FROM cart_items WHERE user_id = ?;", (user_id,))
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    for item in cart_rows:
        new_stock = int(item["stock_qty"]) - int(item["quantity"])
        publish_product_event(
            "stock:updated",
            {"productId": item["product_id"], "stock": new_stock, "updatedAt": now},
        )
        publish_product_event(
            "product:updated",
            {
                "productId": item["product_id"],
                "stock": new_stock,
                "price": float(item["price"]),
                "updatedAt": now,
            },
        )

    order = get_order_by_id(order_id)
    assert order is not None
    return order


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------


def _build_order_records(conn: sqlite3.Connection, order_rows: list[sqlite3.Row]) -> list[OrderRecord]:
    if not order_rows:
        return []
    order_ids = [r["id"] for r in order_rows]
    placeholders = ",".join("?" for _ in order_ids)
    item_rows = conn.execute(
        f"SELECT * FROM order_items WHERE order_id IN ({placeholders}) ORDER BY id ASC;",
        order_ids,
    ).fetchall()

    items_by_order: dict[int, list[OrderItemRecord]] = {}
    for ir in item_rows:
        unit_p = float(ir["unit_price"])
        line_t = float(ir["line_total"])
        rec = OrderItemRecord(
            id=ir["id"],
            order_id=ir["order_id"],
            product_id=ir["product_id"],
            product_name=ir["product_name"],
            unit_price=unit_p,
            unit_price_display=format_php(unit_p),
            quantity=int(ir["quantity"]),
            line_total=line_t,
            line_total_display=format_php(line_t),
        )
        items_by_order.setdefault(ir["order_id"], []).append(rec)

    results: list[OrderRecord] = []
    for orow in order_rows:
        oid = orow["id"]
        o_items = items_by_order.get(oid, [])
        total_amt = float(orow["total_amount"])
        item_count = sum(i.quantity for i in o_items)
        summary = ", ".join(f"{i.product_name} ×{i.quantity}" for i in o_items)
        results.append(
            OrderRecord(
                id=oid,
                order_code=orow["order_code"],
                user_id=orow["user_id"],
                customer_name=orow["customer_name"],
                customer_email=orow["customer_email"],
                total_amount=total_amt,
                total_display=format_php(total_amt),
                item_count=item_count,
                items_summary=summary,
                status=orow["status"],
                created_at=orow["created_at"],
                items=o_items,
            )
        )
    return results


def get_order_by_id(order_id: int) -> Optional[OrderRecord]:
    """Fetch a single order with its line items."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM orders WHERE id = ?;", (order_id,)).fetchall()
        built = _build_order_records(conn, rows)
    return built[0] if built else None


def list_orders(user_id: Optional[int] = None) -> list[OrderRecord]:
    """List all orders (admin) or orders for a specific user."""
    with get_connection() as conn:
        if user_id is not None:
            rows = conn.execute(
                "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC;",
                (user_id,),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM orders ORDER BY id DESC;").fetchall()
        return _build_order_records(conn, rows)


# ---------------------------------------------------------------------------
# Wishlist & Live Cart Clamping
# ---------------------------------------------------------------------------


def list_wishlist_ids(user_id: int) -> list[int]:
    """Return product IDs saved to the user's wishlist."""
    if user_id <= 0:
        return []
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT product_id FROM wishlist_items WHERE user_id = ? ORDER BY id DESC;",
            (user_id,),
        ).fetchall()
    return [int(r["product_id"]) for r in rows]


def toggle_wishlist(user_id: int, product_id: int) -> bool:
    """Toggle a product in the user's wishlist; returns True if now wishlisted."""
    now = _utc_now()
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            existing = conn.execute(
                "SELECT id FROM wishlist_items WHERE user_id = ? AND product_id = ?;",
                (user_id, product_id),
            ).fetchone()
            if existing:
                conn.execute("DELETE FROM wishlist_items WHERE id = ?;", (existing["id"],))
                added = False
            else:
                conn.execute(
                    "INSERT INTO wishlist_items (user_id, product_id, created_at) VALUES (?, ?, ?);",
                    (user_id, product_id, now),
                )
                added = True
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise
    return added


def clamp_cart_to_stock(user_id: int) -> list[str]:
    """Clamp or remove cart items if live stock dropped or product became unavailable."""
    if user_id <= 0:
        return []
    notices: list[str] = []
    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            rows = conn.execute(
                """
                SELECT ci.id, ci.product_id, ci.quantity, p.name, p.stock_qty, p.is_archived
                FROM cart_items ci
                JOIN products p ON p.id = ci.product_id
                WHERE ci.user_id = ?;
                """,
                (user_id,),
            ).fetchall()
            for r in rows:
                qty = int(r["quantity"])
                avail = int(r["stock_qty"])
                if r["is_archived"] == 1 or avail <= 0:
                    conn.execute("DELETE FROM cart_items WHERE id = ?;", (r["id"],))
                    notices.append(f"{r['name']} is no longer available and was removed from your cart.")
                elif qty > avail:
                    conn.execute(
                        "UPDATE cart_items SET quantity = ? WHERE id = ?;",
                        (avail, r["id"]),
                    )
                    notices.append(f"Only {avail} left of {r['name']}, we updated your cart.")
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise
    return notices


# ---------------------------------------------------------------------------
# Admin Analytics Aggregations
# ---------------------------------------------------------------------------


def _fmt_ts(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S UTC")


def _pct_change_label(current: float, previous: float, has_prev: bool) -> str:
    if not has_prev:
        return "All-time total"
    if previous <= 0:
        if current > 0:
            return "+100.0% vs prev period"
        return "0.0% vs prev period"
    pct = ((current - previous) / previous) * 100.0
    sign = "+" if pct > 0 else ""
    return f"{sign}{pct:.1f}% vs prev period"


def _query_kpi_totals(
    conn: sqlite3.Connection, start_ts: Optional[str], end_ts: Optional[str]
) -> tuple[float, int, float, int]:
    """Return (total_revenue, orders_count, avg_order_value, items_sold) for Completed orders."""
    if start_ts is not None and end_ts is not None:
        date_clause = "AND o.created_at >= ? AND o.created_at < ?"
        params: tuple = ("Completed", start_ts, end_ts)
    else:
        date_clause = ""
        params = ("Completed",)

    row = conn.execute(
        f"""
        SELECT
            COALESCE(SUM(o.total_amount), 0.0) AS total_revenue,
            COUNT(*) AS orders_count
        FROM orders o
        WHERE o.status = ? {date_clause};
        """,
        params,
    ).fetchone()
    total_rev = round(float(row["total_revenue"]), 2)
    orders_cnt = int(row["orders_count"])
    aov = round(total_rev / orders_cnt, 2) if orders_cnt > 0 else 0.0

    items_row = conn.execute(
        f"""
        SELECT COALESCE(SUM(oi.quantity), 0) AS items_sold
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE o.status = ? {date_clause};
        """,
        params,
    ).fetchone()
    items_sold = int(items_row["items_sold"])
    return total_rev, orders_cnt, aov, items_sold


def get_analytics_summary(
    date_range: str = "30d",
    now_utc: Optional[datetime] = None,
) -> AnalyticsSummary:
    """Compute Completed-order analytics for Today, 7d, 30d, or All time."""
    now = now_utc or datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    if date_range == "today":
        cur_start: Optional[datetime] = today_start
        cur_end: Optional[datetime] = tomorrow_start
        prev_start: Optional[datetime] = today_start - timedelta(days=1)
        prev_end: Optional[datetime] = today_start
        num_days = 1
    elif date_range == "7d":
        cur_start = today_start - timedelta(days=6)
        cur_end = tomorrow_start
        prev_start = cur_start - timedelta(days=7)
        prev_end = cur_start
        num_days = 7
    elif date_range == "30d":
        cur_start = today_start - timedelta(days=29)
        cur_end = tomorrow_start
        prev_start = cur_start - timedelta(days=30)
        prev_end = cur_start
        num_days = 30
    else:
        cur_start = None
        cur_end = None
        prev_start = None
        prev_end = None
        num_days = 0

    start_ts = _fmt_ts(cur_start) if cur_start else None
    end_ts = _fmt_ts(cur_end) if cur_end else None

    if start_ts is not None and end_ts is not None:
        date_clause = "AND o.created_at >= ? AND o.created_at < ?"
        params: tuple = ("Completed", start_ts, end_ts)
    else:
        date_clause = ""
        params = ("Completed",)

    with get_connection() as conn:
        total_rev, orders_cnt, aov, items_sold = _query_kpi_totals(conn, start_ts, end_ts)

        has_prev = prev_start is not None and prev_end is not None
        if has_prev and prev_start is not None and prev_end is not None:
            p_rev, p_orders, p_aov, p_items = _query_kpi_totals(
                conn, _fmt_ts(prev_start), _fmt_ts(prev_end)
            )
        else:
            p_rev, p_orders, p_aov, p_items = 0.0, 0, 0.0, 0

        # Daily revenue with empty-day zero filling
        daily_rows = conn.execute(
            f"""
            SELECT
                substr(o.created_at, 1, 10) AS order_day,
                COALESCE(SUM(o.total_amount), 0.0) AS revenue,
                COUNT(*) AS orders_count
            FROM orders o
            WHERE o.status = ? {date_clause}
            GROUP BY order_day
            ORDER BY order_day ASC;
            """,
            params,
        ).fetchall()
        daily_map = {
            r["order_day"]: (round(float(r["revenue"]), 2), int(r["orders_count"]))
            for r in daily_rows
        }

        daily_points: list[DailyRevenuePoint] = []
        if num_days > 0 and cur_start is not None:
            for offset in range(num_days):
                day_str = (cur_start + timedelta(days=offset)).strftime("%Y-%m-%d")
                rev, cnt = daily_map.get(day_str, (0.0, 0))
                daily_points.append(DailyRevenuePoint(date=day_str, revenue=rev, orders=cnt))
        else:
            if daily_map:
                min_day = datetime.strptime(min(daily_map.keys()), "%Y-%m-%d").replace(
                    tzinfo=timezone.utc
                )
                span = max(1, (today_start - min_day).days + 1)
                for offset in range(span):
                    day_str = (min_day + timedelta(days=offset)).strftime("%Y-%m-%d")
                    rev, cnt = daily_map.get(day_str, (0.0, 0))
                    daily_points.append(DailyRevenuePoint(date=day_str, revenue=rev, orders=cnt))

        # Product sales (best sellers + top 5)
        prod_rows = conn.execute(
            f"""
            SELECT
                oi.product_id AS product_id,
                COALESCE(p.name, oi.product_name) AS product_name,
                COALESCE(c.name, 'Uncategorized') AS category_name,
                SUM(oi.quantity) AS units_sold,
                SUM(oi.line_total) AS revenue
            FROM order_items oi
            JOIN orders o ON o.id = oi.order_id
            LEFT JOIN products p ON p.id = oi.product_id
            LEFT JOIN categories c ON c.id = p.category_id
            WHERE o.status = ? {date_clause}
            GROUP BY oi.product_id, product_name, category_name
            ORDER BY units_sold DESC, revenue DESC;
            """,
            params,
        ).fetchall()
        best_sellers = [
            ProductSalesRow(
                product_id=int(r["product_id"]),
                product_name=r["product_name"],
                category_name=r["category_name"],
                units_sold=int(r["units_sold"]),
                revenue=round(float(r["revenue"]), 2),
                revenue_display=format_php(float(r["revenue"])),
            )
            for r in prod_rows
        ]
        top_products = best_sellers[:5]

        # Revenue by category
        cat_rows = conn.execute(
            f"""
            SELECT
                c.name AS category_name,
                COALESCE(SUM(oi.line_total), 0.0) AS revenue,
                COALESCE(SUM(oi.quantity), 0) AS units_sold
            FROM order_items oi
            JOIN orders o ON o.id = oi.order_id
            JOIN products p ON p.id = oi.product_id
            JOIN categories c ON c.id = p.category_id
            WHERE o.status = ? {date_clause}
            GROUP BY c.id, c.name
            ORDER BY revenue DESC;
            """,
            params,
        ).fetchall()
        category_revenue = [
            CategoryRevenuePoint(
                category=r["category_name"],
                revenue=round(float(r["revenue"]), 2),
                units_sold=int(r["units_sold"]),
            )
            for r in cat_rows
        ]

        # Active products with zero completed sales in the selected period
        sold_ids = {p.product_id for p in best_sellers}
        active_rows = conn.execute(
            """
            SELECT p.id AS product_id, p.name AS product_name, c.name AS category_name
            FROM products p
            JOIN categories c ON c.id = p.category_id
            WHERE p.is_archived = 0
            ORDER BY p.name ASC;
            """
        ).fetchall()
        zero_sales_products = [
            ProductSalesRow(
                product_id=int(r["product_id"]),
                product_name=r["product_name"],
                category_name=r["category_name"],
                units_sold=0,
                revenue=0.0,
                revenue_display=format_php(0.0),
            )
            for r in active_rows
            if int(r["product_id"]) not in sold_ids
        ]

        # Top 5 customers by spend
        cust_rows = conn.execute(
            f"""
            SELECT
                o.user_id AS user_id,
                o.customer_name AS customer_name,
                o.customer_email AS customer_email,
                COUNT(*) AS orders_count,
                COALESCE(SUM(o.total_amount), 0.0) AS total_spend
            FROM orders o
            WHERE o.status = ? {date_clause}
            GROUP BY o.user_id, o.customer_name, o.customer_email
            ORDER BY total_spend DESC, orders_count DESC
            LIMIT 5;
            """,
            params,
        ).fetchall()
        top_customers = [
            CustomerSpendRow(
                user_id=int(r["user_id"]),
                customer_name=r["customer_name"],
                customer_email=r["customer_email"],
                orders_count=int(r["orders_count"]),
                total_spend=round(float(r["total_spend"]), 2),
                total_spend_display=format_php(float(r["total_spend"])),
            )
            for r in cust_rows
        ]

    return AnalyticsSummary(
        total_revenue=total_rev,
        total_revenue_display=format_php(total_rev),
        orders_count=orders_cnt,
        avg_order_value=aov,
        avg_order_value_display=format_php(aov),
        items_sold=items_sold,
        revenue_change_label=_pct_change_label(total_rev, p_rev, has_prev),
        orders_change_label=_pct_change_label(float(orders_cnt), float(p_orders), has_prev),
        aov_change_label=_pct_change_label(aov, p_aov, has_prev),
        items_change_label=_pct_change_label(float(items_sold), float(p_items), has_prev),
        daily_revenue=daily_points,
        top_products=top_products,
        category_revenue=category_revenue,
        best_sellers=best_sellers,
        zero_sales_products=zero_sales_products,
        top_customers=top_customers,
    )
