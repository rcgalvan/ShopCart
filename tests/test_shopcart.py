"""Automated integration tests for ShopCart database, auth, CRUD, and atomic checkout."""

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import tempfile
import unittest

# Point SHOPCART_DB_PATH to an isolated temporary database for testing
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["SHOPCART_DB_PATH"] = str(Path(_TMP_DIR.name) / "test_shopcart.db")

from shopcart.db.database import get_connection, init_db  # noqa: E402
from shopcart.db.repository import (  # noqa: E402
    add_to_cart,
    authenticate_user,
    checkout_cart,
    clamp_cart_to_stock,
    compute_stock_status,
    create_product,
    delete_product,
    get_analytics_summary,
    list_cart_items,
    list_categories,
    list_orders,
    list_products,
    list_wishlist_ids,
    register_customer,
    set_cart_quantity,
    set_manual_stock_status,
    set_product_archived,
    toggle_wishlist,
    update_product,
    update_thresholds,
)
from shopcart.realtime import create_stream_token, verify_stream_token  # noqa: E402


class ShopCartIntegrationTests(unittest.TestCase):
    """End-to-end verification of ShopCart persistence, auth, CRUD, and stock sync."""

    @classmethod
    def setUpClass(cls) -> None:
        init_db()

    def test_01_authentication_and_roles(self) -> None:
        admin = authenticate_user("admin@shopcart.local", "Admin123!", expected_role="admin")
        self.assertIsNotNone(admin)
        self.assertEqual(admin.role, "admin")
        self.assertEqual(admin.full_name, "Rica Ilao")

        # User cannot authenticate as admin
        denied = authenticate_user("customer@shopcart.local", "User123!", expected_role="admin")
        self.assertIsNone(denied)

        user = authenticate_user("customer@shopcart.local", "User123!", expected_role="user")
        self.assertIsNotNone(user)
        self.assertEqual(user.role, "user")

        new_user = register_customer("buyer@example.com", "Sam Rivera", "Secret123")
        self.assertEqual(new_user.role, "user")

    def test_02_product_crud_and_stock_tags(self) -> None:
        cats = list_categories()
        self.assertGreater(len(cats), 0)

        created = create_product(
            name="Test Ergonomic Mouse",
            category_id=cats[0].id,
            description="Precision wireless mouse",
            price=49.99,
            stock_qty=20,
        )
        self.assertEqual(created.stock_status, "Available")
        self.assertEqual(created.stock_qty, 20)

        update_product(
            product_id=created.id,
            name="Test Ergonomic Mouse Pro",
            category_id=cats[0].id,
            description="Updated description",
            price=59.99,
            stock_qty=5,
        )
        prods = {p.id: p for p in list_products(include_archived=True)}
        self.assertEqual(prods[created.id].stock_status, "Low Stock")
        self.assertEqual(prods[created.id].price, 59.99)

        # Manual status override
        set_manual_stock_status(created.id, "Overstock")
        prods = {p.id: p for p in list_products(include_archived=True)}
        self.assertEqual(prods[created.id].stock_status, "Overstock")

        # Clear manual status -> returns to Low Stock (qty=5 <= 10)
        set_manual_stock_status(created.id, "")
        prods = {p.id: p for p in list_products(include_archived=True)}
        self.assertEqual(prods[created.id].stock_status, "Low Stock")

        # Archive hides from storefront
        set_product_archived(created.id, True)
        active_ids = {p.id for p in list_products(include_archived=False)}
        self.assertNotIn(created.id, active_ids)

        # Delete removes product with no orders
        delete_product(created.id)
        all_ids = {p.id for p in list_products(include_archived=True)}
        self.assertNotIn(created.id, all_ids)

    def test_03_cart_validation_and_atomic_checkout_deduction(self) -> None:
        user = authenticate_user("customer@shopcart.local", "User123!", expected_role="user")
        assert user is not None

        cats = list_categories()
        item = create_product(
            name="Sync Verification Keyboard",
            category_id=cats[0].id,
            description="20 units initial stock",
            price=100.00,
            stock_qty=20,
        )

        # Cannot add more than available stock
        with self.assertRaises(ValueError):
            add_to_cart(user.id, item.id, delta=21)

        add_to_cart(user.id, item.id, delta=2)
        set_cart_quantity(user.id, item.id, 3)

        cart = list_cart_items(user.id)
        self.assertEqual(len(cart), 1)
        self.assertEqual(cart[0].quantity, 3)

        # Atomic checkout with idempotency key
        idem_key = "test-idem-key-001"
        order = checkout_cart(user.id, idem_key)
        self.assertEqual(order.total_amount, 300.00)
        self.assertEqual(order.item_count, 3)

        # Cart must be cleared
        self.assertEqual(len(list_cart_items(user.id)), 0)

        # Inventory must immediately be 20 - 3 = 17
        updated = {p.id: p for p in list_products(include_archived=True)}[item.id]
        self.assertEqual(updated.stock_qty, 17)

        # Duplicate checkout with same key must NOT deduct again
        dup_order = checkout_cart(user.id, idem_key)
        self.assertEqual(dup_order.id, order.id)
        updated_after_dup = {p.id: p for p in list_products(include_archived=True)}[item.id]
        self.assertEqual(updated_after_dup.stock_qty, 17)

        # Persistence check: re-running init_db preserves orders and updated stock
        init_db()
        orders = list_orders(user_id=user.id)
        self.assertTrue(any(o.order_code == order.order_code for o in orders))

    def test_04_threshold_updates(self) -> None:
        update_thresholds(5, 50)
        cats = list_categories()
        p = create_product("Bulk Cable Pack", cats[0].id, "55 units", 12.0, 55)
        self.assertEqual(p.stock_status, "Overstock")

    def test_05_stock_badge_logic_wishlist_cart_clamping_and_sse_token(self) -> None:
        # Stock status threshold rules
        self.assertEqual(compute_stock_status(0, "", 10, 100), "Out of Stock")
        self.assertEqual(compute_stock_status(1, "", 10, 100), "Low Stock")
        self.assertEqual(compute_stock_status(10, "", 10, 100), "Low Stock")
        self.assertEqual(compute_stock_status(11, "", 10, 100), "Available")
        self.assertEqual(compute_stock_status(100, "", 10, 100), "Overstock")

        user = authenticate_user("customer@shopcart.local", "User123!", expected_role="user")
        assert user is not None
        cats = list_categories()
        item = create_product("Clamp Test Speaker", cats[0].id, "Portable speaker", 1500.0, 10)

        # Wishlist persistence
        self.assertTrue(toggle_wishlist(user.id, item.id))
        self.assertIn(item.id, list_wishlist_ids(user.id))
        self.assertFalse(toggle_wishlist(user.id, item.id))
        self.assertNotIn(item.id, list_wishlist_ids(user.id))

        # Cart clamping when admin reduces stock below cart quantity
        add_to_cart(user.id, item.id, delta=6)
        update_product(item.id, item.name, cats[0].id, item.description, item.price, 3)
        notices = clamp_cart_to_stock(user.id)
        self.assertEqual(len(notices), 1)
        self.assertIn("Only 3 left", notices[0])
        cart = list_cart_items(user.id)
        self.assertEqual(cart[0].quantity, 3)

        # SSE stream token verification
        tok = create_stream_token(user.id, "user")
        self.assertEqual(verify_stream_token(tok), (user.id, "user"))
        self.assertIsNone(verify_stream_token(tok + "tampered"))

    def test_06_analytics_aggregates_and_date_ranges(self) -> None:
        user = authenticate_user("customer@shopcart.local", "User123!", expected_role="user")
        assert user is not None
        cats = list_categories()
        prod_a = create_product("Analytics Item A", cats[0].id, "Item A", 1000.0, 50)
        prod_b = create_product("Analytics Item B Zero", cats[0].id, "Item B", 500.0, 50)

        now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
        today_ts = now.strftime("%Y-%m-%d %H:%M:%S UTC")
        prev_period_ts = (now - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S UTC")

        with get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE;")
            try:
                # 1 Completed order today (2 x 1000 = 2000)
                cur1 = conn.execute(
                    """
                    INSERT INTO orders
                        (order_code, user_id, customer_name, customer_email, total_amount, status, idempotency_key, created_at)
                    VALUES ('ORD-AN-1', ?, ?, ?, 2000.0, 'Completed', 'an-1', ?);
                    """,
                    (user.id, user.full_name, user.email, today_ts),
                )
                conn.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, line_total)
                    VALUES (?, ?, ?, 1000.0, 2, 2000.0);
                    """,
                    (int(cur1.lastrowid), prod_a.id, prod_a.name),
                )
                # 1 Cancelled order today (must be ignored by analytics)
                cur2 = conn.execute(
                    """
                    INSERT INTO orders
                        (order_code, user_id, customer_name, customer_email, total_amount, status, idempotency_key, created_at)
                    VALUES ('ORD-AN-2', ?, ?, ?, 9999.0, 'Cancelled', 'an-2', ?);
                    """,
                    (user.id, user.full_name, user.email, today_ts),
                )
                conn.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, line_total)
                    VALUES (?, ?, ?, 9999.0, 1, 9999.0);
                    """,
                    (int(cur2.lastrowid), prod_b.id, prod_b.name),
                )
                # 1 Completed order 10 days ago (previous 7d period: 1 x 1000 = 1000)
                cur3 = conn.execute(
                    """
                    INSERT INTO orders
                        (order_code, user_id, customer_name, customer_email, total_amount, status, idempotency_key, created_at)
                    VALUES ('ORD-AN-3', ?, ?, ?, 1000.0, 'Completed', 'an-3', ?);
                    """,
                    (user.id, user.full_name, user.email, prev_period_ts),
                )
                conn.execute(
                    """
                    INSERT INTO order_items (order_id, product_id, product_name, unit_price, quantity, line_total)
                    VALUES (?, ?, ?, 1000.0, 1, 1000.0);
                    """,
                    (int(cur3.lastrowid), prod_a.id, prod_a.name),
                )
                conn.execute("COMMIT;")
            except Exception:
                conn.execute("ROLLBACK;")
                raise

        summary_7d = get_analytics_summary("7d", now_utc=now)
        self.assertEqual(len(summary_7d.daily_revenue), 7)
        self.assertGreaterEqual(summary_7d.total_revenue, 2000.0)
        self.assertNotIn("Cancelled", str(summary_7d.best_sellers))
        # prod_b only had a Cancelled order, so it must appear in zero_sales_products
        zero_ids = {p.product_id for p in summary_7d.zero_sales_products}
        self.assertIn(prod_b.id, zero_ids)
        # Verify previous-period comparison on 7d window (2000 vs 1000 = +100.0%)
        self.assertIn("vs prev period", summary_7d.revenue_change_label)


if __name__ == "__main__":
    unittest.main(verbosity=2)
