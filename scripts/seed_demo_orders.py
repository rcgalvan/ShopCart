"""Manual script to seed ~80 realistic demo orders over the last 45 days for Analytics."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import random
import sys
import uuid

# Ensure project root is on sys.path when executed directly
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shopcart.auth.security import hash_password  # noqa: E402
from shopcart.db.database import get_connection, init_db  # noqa: E402


DEMO_CUSTOMERS = [
    ("customer@shopcart.local", "Jordan Lee"),
    ("maria.santos@shopcart.local", "Maria Santos"),
    ("carlo.reyes@shopcart.local", "Carlo Reyes"),
    ("ana.villanueva@shopcart.local", "Ana Villanueva"),
    ("paolo.mendoza@shopcart.local", "Paolo Mendoza"),
    ("bianca.cruz@shopcart.local", "Bianca Cruz"),
]


def seed_demo_orders(count: int = 80) -> int:
    """Insert `count` Completed demo orders distributed across the last 45 days."""
    init_db()
    now = datetime.now(timezone.utc)
    rng = random.Random(42)

    with get_connection() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        try:
            # Ensure demo customer accounts exist
            customer_rows: list[tuple[int, str, str]] = []
            for email, full_name in DEMO_CUSTOMERS:
                row = conn.execute(
                    "SELECT id, full_name, email FROM users WHERE lower(email) = ?;",
                    (email.lower(),),
                ).fetchone()
                if row is None:
                    cur = conn.execute(
                        """
                        INSERT INTO users (email, full_name, password_hash, role, created_at)
                        VALUES (?, ?, ?, 'user', ?);
                        """,
                        (
                            email.lower(),
                            full_name,
                            hash_password("User123!"),
                            now.strftime("%Y-%m-%d %H:%M:%S UTC"),
                        ),
                    )
                    customer_rows.append((int(cur.lastrowid), full_name, email.lower()))
                else:
                    customer_rows.append((int(row["id"]), row["full_name"], row["email"]))

            products = conn.execute(
                "SELECT id, name, price FROM products WHERE is_archived = 0;"
            ).fetchall()
            if not products:
                raise RuntimeError("No active products found to seed orders.")

            next_seq = int(
                conn.execute("SELECT COALESCE(MAX(id), 0) + 1001 FROM orders;").fetchone()[0]
            )

            created_count = 0
            for idx in range(count):
                days_ago = rng.randint(0, 44)
                hour = rng.randint(8, 22)
                minute = rng.randint(0, 59)
                order_dt = (now - timedelta(days=days_ago)).replace(
                    hour=hour, minute=minute, second=0, microsecond=0
                )
                created_at = order_dt.strftime("%Y-%m-%d %H:%M:%S UTC")

                uid, cname, cemail = rng.choice(customer_rows)
                num_items = rng.randint(1, min(3, len(products)))
                chosen = rng.sample(products, k=num_items)

                line_items: list[tuple[int, str, float, int, float]] = []
                total_amount = 0.0
                for prod in chosen:
                    qty = rng.randint(1, 3)
                    unit_price = float(prod["price"])
                    line_total = round(unit_price * qty, 2)
                    total_amount += line_total
                    line_items.append((int(prod["id"]), prod["name"], unit_price, qty, line_total))

                total_amount = round(total_amount, 2)
                order_code = f"ORD-{next_seq + idx}"
                idem_key = f"seed-demo-{uuid.uuid4()}"

                cur = conn.execute(
                    """
                    INSERT INTO orders
                        (order_code, user_id, customer_name, customer_email, total_amount, status, idempotency_key, created_at)
                    VALUES (?, ?, ?, ?, ?, 'Completed', ?, ?);
                    """,
                    (order_code, uid, cname, cemail, total_amount, idem_key, created_at),
                )
                order_id = int(cur.lastrowid)

                for pid, pname, uprice, qty, ltotal in line_items:
                    conn.execute(
                        """
                        INSERT INTO order_items
                            (order_id, product_id, product_name, unit_price, quantity, line_total)
                        VALUES (?, ?, ?, ?, ?, ?);
                        """,
                        (order_id, pid, pname, uprice, qty, ltotal),
                    )
                created_count += 1

            conn.execute("COMMIT;")
            return created_count
        except Exception:
            conn.execute("ROLLBACK;")
            raise


if __name__ == "__main__":
    inserted = seed_demo_orders(80)
    print(f"Seeded {inserted} demo Completed orders over the last 45 days.")
