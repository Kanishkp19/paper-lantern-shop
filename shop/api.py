"""What the website calls. Each function returns data that is ready to send as JSON."""
import sqlite3

from shop import auth, catalog, orders
from shop.basket import Basket
from shop.emails import Outbox, send_receipt
from shop.payments import Gateway


def get_products(db: sqlite3.Connection) -> list[dict]:
    """Show the products on the front page."""
    return catalog.list_products(db)


def post_login(db: sqlite3.Connection, email: str, password: str) -> dict:
    """Log a customer in."""
    return {"token": auth.log_in(db, email, password)}


def post_order(
    db: sqlite3.Connection,
    gateway: Gateway,
    outbox: Outbox,
    token: str,
    items: dict[int, int],
    card_token: str,
    order_key: str,
) -> dict:
    """Buy everything in the basket and email a receipt."""
    customer_id = auth.current_customer(db, token)
    basket = Basket()
    for product_id, quantity in items.items():
        basket.add(product_id, quantity)
    order_id = orders.place_order(db, gateway, customer_id, basket, card_token, order_key)
    order = orders.get_order(db, order_id)
    send_receipt(db, outbox, order)
    return order


def get_order(db: sqlite3.Connection, token: str, order_id: int) -> dict:
    """Show an order, but only to the customer who placed it."""
    customer_id = auth.current_customer(db, token)
    order = orders.get_order(db, order_id)
    if order["customer_id"] != customer_id:
        raise KeyError(f"No order {order_id}")
    return order
