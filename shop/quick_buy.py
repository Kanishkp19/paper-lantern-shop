"""An experiment: buy one product with a single click."""
import secrets
import sqlite3

from shop.basket import Basket
from shop.orders import place_order
from shop.payments import Gateway


def buy_now(db: sqlite3.Connection, gateway: Gateway, customer_id: int, product_id: int, saved_card: str) -> int:
    """Buy one product at once with the customer's saved card."""
    return place_order(db, gateway, customer_id, Basket({product_id: 1}), saved_card, secrets.token_hex(8))
