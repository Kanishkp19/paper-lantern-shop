"""Works out what a basket costs."""
import sqlite3

from shop.basket import Basket
from shop.catalog import get_product
from shop.config import DELIVERY_PRICE, FREE_DELIVERY_FROM


def basket_total(db: sqlite3.Connection, basket: Basket) -> int:
    """Return the full price in pennies, with delivery."""
    goods = sum(get_product(db, product_id)["price_pennies"] * count for product_id, count in basket.items.items())
    return goods if goods >= FREE_DELIVERY_FROM else goods + DELIVERY_PRICE
