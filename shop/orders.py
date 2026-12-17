"""Turns a basket into a paid order."""
import sqlite3

from shop.basket import Basket
from shop.catalog import OutOfStock, return_stock, take_stock
from shop.payments import Gateway, PaymentFailed
from shop.pricing import basket_total


def place_order(
    db: sqlite3.Connection, gateway: Gateway, customer_id: int, basket: Basket, card_token: str, order_key: str
) -> int:
    """Charge the customer, save the order and return its id.

    The same order_key always returns the same order, so pressing Pay twice is safe.
    """
    earlier = db.execute(
        "SELECT id FROM orders WHERE order_key = ? AND customer_id = ?", (order_key, customer_id)
    ).fetchone()
    if earlier:
        return earlier["id"]
    if not basket.items:
        raise ValueError("The basket is empty")
    total = basket_total(db, basket)
    taken: dict[int, int] = {}
    try:
        for product_id, quantity in basket.items.items():
            take_stock(db, product_id, quantity)
            taken[product_id] = quantity
        receipt = gateway.charge(card_token, total)
    except (OutOfStock, PaymentFailed):
        for product_id, quantity in taken.items():
            return_stock(db, product_id, quantity)
        raise
    with db:
        order_id = db.execute(
            "INSERT INTO orders (customer_id, total_pennies, receipt, order_key) VALUES (?, ?, ?, ?)",
            (customer_id, total, receipt, order_key),
        ).lastrowid
        db.executemany(
            "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
            [(order_id, product_id, quantity) for product_id, quantity in basket.items.items()],
        )
    return order_id


def refund_order(db: sqlite3.Connection, gateway: Gateway, order_id: int) -> None:
    """Give the money back and return the items to the shelf."""
    order = get_order(db, order_id)
    if order["refunded"]:
        raise ValueError("This order was already refunded")
    gateway.refund(order["receipt"])
    with db:
        db.execute("UPDATE orders SET refunded = 1 WHERE id = ?", (order_id,))
    for item in db.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)).fetchall():
        return_stock(db, item["product_id"], item["quantity"])


def get_order(db: sqlite3.Connection, order_id: int) -> dict:
    """Return one order. Raises KeyError if it does not exist."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        raise KeyError(f"No order {order_id}")
    return dict(row)
