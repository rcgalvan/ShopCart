"""SQLite database configuration, schema initialization, and seed data."""

from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3
from typing import Iterator

from shopcart.auth.security import hash_password
from shopcart.config import DEFAULT_LOW_STOCK_THRESHOLD, DEFAULT_OVERSTOCK_THRESHOLD

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "shopcart.db"


def get_db_path() -> Path:
    """Return the configured SQLite database file path."""
    env_path = os.getenv("SHOPCART_DB_PATH", "").strip()
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection configured with row factory and foreign keys."""
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=15.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    try:
        yield conn
    finally:
        conn.close()


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def init_db() -> None:
    """Create database tables if missing and seed initial demo data once."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('admin', 'user')),
                created_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL DEFAULT ''
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER NOT NULL REFERENCES categories(id),
                description TEXT NOT NULL DEFAULT '',
                price REAL NOT NULL CHECK (price >= 0),
                stock_qty INTEGER NOT NULL CHECK (stock_qty >= 0),
                image_url TEXT NOT NULL DEFAULT '',
                manual_status TEXT NOT NULL DEFAULT '',
                is_archived INTEGER NOT NULL DEFAULT 0 CHECK (is_archived IN (0, 1)),
                rating REAL NOT NULL DEFAULT 0.0,
                review_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        # Safe column migration for existing databases
        cols = {
            r["name"]
            for r in conn.execute("PRAGMA table_info(products);").fetchall()
        }
        if "rating" not in cols:
            conn.execute("ALTER TABLE products ADD COLUMN rating REAL NOT NULL DEFAULT 0.0;")
        if "review_count" not in cols:
            conn.execute("ALTER TABLE products ADD COLUMN review_count INTEGER NOT NULL DEFAULT 0;")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS wishlist_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                created_at TEXT NOT NULL,
                UNIQUE(user_id, product_id)
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cart_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                UNIQUE(user_id, product_id)
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT NOT NULL UNIQUE,
                user_id INTEGER NOT NULL REFERENCES users(id),
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                total_amount REAL NOT NULL CHECK (total_amount >= 0),
                status TEXT NOT NULL DEFAULT 'Completed',
                idempotency_key TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
                product_id INTEGER NOT NULL REFERENCES products(id),
                product_name TEXT NOT NULL,
                unit_price REAL NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                line_total REAL NOT NULL
            );
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders(created_at);"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_order_items_product_id ON order_items(product_id);"
        )

        _seed_defaults(conn)


def _seed_defaults(conn: sqlite3.Connection) -> None:
    """Seed default thresholds, demo accounts, categories, and starter products."""
    now = _utc_now()

    low_thresh = str(DEFAULT_LOW_STOCK_THRESHOLD)
    over_thresh = str(DEFAULT_OVERSTOCK_THRESHOLD)
    conn.execute(
        "INSERT OR IGNORE INTO settings (key, value) VALUES ('low_stock_threshold', ?);",
        (low_thresh,),
    )
    conn.execute(
        "INSERT OR IGNORE INTO settings (key, value) VALUES ('overstock_threshold', ?);",
        (over_thresh,),
    )

    user_count = conn.execute("SELECT COUNT(*) FROM users;").fetchone()[0]
    if user_count == 0:
        conn.execute(
            """
            INSERT INTO users (email, full_name, password_hash, role, created_at)
            VALUES (?, ?, ?, 'admin', ?);
            """,
            ("admin@shopcart.local", "Rica Ilao", hash_password("Admin123!"), now),
        )
        conn.execute(
            """
            INSERT INTO users (email, full_name, password_hash, role, created_at)
            VALUES (?, ?, ?, 'user', ?);
            """,
            ("customer@shopcart.local", "Jordan Lee", hash_password("User123!"), now),
        )

    # Ensure existing admin account display name is updated without altering email/password/role
    conn.execute(
        "UPDATE users SET full_name = 'Rica Ilao' WHERE lower(email) = 'admin@shopcart.local' AND role = 'admin' AND full_name != 'Rica Ilao';"
    )

    cat_count = conn.execute("SELECT COUNT(*) FROM categories;").fetchone()[0]
    if cat_count == 0:
        categories = [
            ("Electronics", "Audio, peripherals, and smart devices"),
            ("Office & Desk", "Ergonomic workspace essentials and stationery"),
            ("Home & Living", "Lighting, drinkware, and everyday home goods"),
            ("Accessories", "Travel organizers, cables, and protective sleeves"),
            ("Storage", "Modular bins, organizers, and shelving hardware"),
        ]
        conn.executemany(
            "INSERT INTO categories (name, description) VALUES (?, ?);",
            categories,
        )

    prod_count = conn.execute("SELECT COUNT(*) FROM products;").fetchone()[0]
    if prod_count == 0:
        cat_rows = conn.execute("SELECT id, name FROM categories;").fetchall()
        cat_map = {row["name"]: row["id"] for row in cat_rows}

        starter_products = [
            (
                "Wireless Mechanical Keyboard",
                cat_map["Electronics"],
                "Compact 75% tactile wireless mechanical keyboard with aluminum frame and USB-C charging.",
                7500.00,
                20,
                "https://attackshark.com.ph/cdn/shop/files/X66_e7a2dfde-d1c4-425a-b02c-a2f7a2302531.jpg?v=1776667387&width=2048",
                "",
            ),
            (
                "Noise-Canceling Studio Headphones",
                cat_map["Electronics"],
                "Over-ear wireless headphones with 40-hour battery life and multipoint Bluetooth.",
                11500.00,
                8,
                "https://luxurylaunches.com/wp-content/uploads/2012/12/dr-dre-headphones-2.jpg",
                "",
            ),
            (
                "USB-C 8-in-1 Docking Hub",
                cat_map["Accessories"],
                "4K HDMI, Gigabit Ethernet, 100W PD pass-through, and SD/microSD card reader.",
                3150.00,
                135,
                "https://m.media-amazon.com/images/I/61QbS525pgL.jpg",
                "",
            ),
            (
                "Ergonomic Aluminum Laptop Stand",
                cat_map["Office & Desk"],
                "Precision-machined riser with silicone pads and ventilated cooling cutout.",
                2800.00,
                34,
                "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS1s3tot947bQ0VdySao8Arsluh5wltlMvuCdEs0V0CRWjLF8mrPcIW-b6S&s=10",
                "",
            ),
            (
                "LED Task Desk Lamp",
                cat_map["Home & Living"],
                "Dimmable stepless color-temperature LED lamp with weighted base.",
                3700.00,
                6,
                "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSEHurqcKaeDQ9ACZgK4vpPHyZrRMVkNyJTbcN6sLtLVw&s=10",
                "",
            ),
            (
                "Insulated Stainless Tumbler 20oz",
                cat_map["Home & Living"],
                "Double-wall vacuum-insulated matte tumbler with leak-resistant lid.",
                1650.00,
                115,
                "https://camelbak.ph/cdn/shop/files/Shopify_20oz_ALL.png?v=1752290349",
                "",
            ),
            (
                "Modular Felt Desk Organizer",
                cat_map["Storage"],
                "Three-piece stackable desk tray set for cables, pens, and notebooks.",
                2100.00,
                22,
                "https://m.media-amazon.com/images/I/71sOAjiZ8eL._AC_UF894,1000_QL80_.jpg",
                "",
            ),
            (
                "27-Inch 4K IPS Monitor",
                cat_map["Electronics"],
                "Factory-calibrated 4K UHD display with USB-C 65W power delivery and height-adjustable stand.",
                22500.00,
                0,
                "https://www.lg.com/content/dam/channel/wcms/ph/images/monitors/27up850n-w_aph_eacm_ph_c/large02.jpg?w=800",
                "",
            ),
        ]
        conn.executemany(
            """
            INSERT INTO products
                (name, category_id, description, price, stock_qty, image_url, manual_status, is_archived, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?);
            """,
            [(n, cid, d, p, q, img, ms, now, now) for n, cid, d, p, q, img, ms in starter_products],
        )

    # Backfill starter product image URLs and PHP prices on existing databases if unmigrated
    starter_images = {
        "27-Inch 4K IPS Monitor": "https://www.lg.com/content/dam/channel/wcms/ph/images/monitors/27up850n-w_aph_eacm_ph_c/large02.jpg?w=800",
        "Modular Felt Desk Organizer": "https://m.media-amazon.com/images/I/71sOAjiZ8eL._AC_UF894,1000_QL80_.jpg",
        "Insulated Stainless Tumbler 20oz": "https://camelbak.ph/cdn/shop/files/Shopify_20oz_ALL.png?v=1752290349",
        "LED Task Desk Lamp": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSEHurqcKaeDQ9ACZgK4vpPHyZrRMVkNyJTbcN6sLtLVw&s=10",
        "Ergonomic Aluminum Laptop Stand": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS1s3tot947bQ0VdySao8Arsluh5wltlMvuCdEs0V0CRWjLF8mrPcIW-b6S&s=10",
        "USB-C 8-in-1 Docking Hub": "https://m.media-amazon.com/images/I/61QbS525pgL.jpg",
        "Noise-Canceling Studio Headphones": "https://luxurylaunches.com/wp-content/uploads/2012/12/dr-dre-headphones-2.jpg",
        "Wireless Mechanical Keyboard": "https://attackshark.com.ph/cdn/shop/files/X66_e7a2dfde-d1c4-425a-b02c-a2f7a2302531.jpg?v=1776667387&width=2048",
    }
    for prod_name, img_url in starter_images.items():
        conn.execute(
            "UPDATE products SET image_url = ? WHERE name = ? AND (image_url IS NULL OR image_url = '');",
            (img_url, prod_name),
        )

    starter_php_prices = {
        "27-Inch 4K IPS Monitor": (389.00, 22500.00),
        "Modular Felt Desk Organizer": (36.00, 2100.00),
        "Insulated Stainless Tumbler 20oz": (28.50, 1650.00),
        "LED Task Desk Lamp": (64.00, 3700.00),
        "Ergonomic Aluminum Laptop Stand": (48.00, 2800.00),
        "USB-C 8-in-1 Docking Hub": (54.00, 3150.00),
        "Noise-Canceling Studio Headphones": (199.50, 11500.00),
        "Wireless Mechanical Keyboard": (129.00, 7500.00),
    }
    for prod_name, (old_usd, new_php) in starter_php_prices.items():
        conn.execute(
            "UPDATE products SET price = ? WHERE name = ? AND price = ?;",
            (new_php, prod_name, old_usd),
        )
