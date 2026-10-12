"""Turns a basket into a paid order."""
import sqlite3

from shop.basket import Basket
from shop.catalog import take_stock
from shop.payments import Gateway
from shop.pricing import basket_total


def place_order(db: sqlite3.Connection, gateway: Gateway, customer_id: int, basket: Basket, card_token: str) -> int:
    """Charge the customer, save the order and return its id."""
    if not basket.items:
        raise ValueError("The basket is empty")
    total = basket_total(db, basket)
    receipt = gateway.charge(card_token, total)
    for product_id, quantity in basket.items.items():
        take_stock(db, product_id, quantity)
    with db:
        return db.execute(
            "INSERT INTO orders (customer_id, total, receipt) VALUES (?, ?, ?)", (customer_id, total, receipt)
        ).lastrowid


def get_order(db: sqlite3.Connection, order_id: int) -> dict:
    """Return one order. Raises KeyError if it does not exist."""
    row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        raise KeyError(f"No order {order_id}")
    return dict(row)
