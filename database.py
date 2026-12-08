
import os
import sqlite3
from contextlib import contextmanager

DATABASE_PATH = os.getenv("DATABASE_PATH", "prime_web.db")


@contextmanager
def get_db():
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_user_id INTEGER,
                customer_name TEXT,
                tier TEXT NOT NULL,
                functionality TEXT NOT NULL,
                colors TEXT,
                design TEXT NOT NULL,
                extra TEXT,
                contact TEXT NOT NULL,
                price INTEGER NOT NULL,
                prepayment INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def create_order(
    telegram_user_id, customer_name, tier, functionality,
    colors, design, extra, contact, price, prepayment
):
    with get_db() as db:
        cursor = db.execute("""
            INSERT INTO orders (
                telegram_user_id, customer_name, tier,
                functionality, colors, design, extra,
                contact, price, prepayment
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            telegram_user_id, customer_name, tier,
            functionality, colors, design, extra,
            contact, price, prepayment
        ))
        return cursor.lastrowid


def get_user_orders(telegram_user_id):
    with get_db() as db:
        return db.execute("""
            SELECT id, tier, price, prepayment, status, created_at
            FROM orders
            WHERE telegram_user_id = ?
            ORDER BY id DESC
        """, (telegram_user_id,)).fetchall()


def update_order_status(order_id, status):
    allowed_statuses = {
        "pending", "accepted", "rejected", "in_progress", "completed"
    }
    if status not in allowed_statuses:
        raise ValueError("Invalid order status")

    with get_db() as db:
        cursor = db.execute(
            "UPDATE orders SET status = ? WHERE id = ?",
            (status, order_id)
        )
        return cursor.rowcount > 0


init_db()
