"""Products and how many are left."""
import sqlite3


class OutOfStock(Exception):
    """There are not enough of this product left."""


def add_product(db: sqlite3.Connection, name: str, price_pennies: int, stock: int) -> int:
    """Add a product and return its id."""
    with db:
        return db.execute(
            "INSERT INTO products (name, price_pennies, stock) VALUES (?, ?, ?)", (name, price_pennies, stock)
        ).lastrowid


def list_products(db: sqlite3.Connection) -> list[dict]:
    """Return every product that can be bought now."""
    return [dict(row) for row in db.execute("SELECT * FROM products WHERE stock > 0 ORDER BY name")]


def get_product(db: sqlite3.Connection, product_id: int) -> dict:
    """Return one product. Raises KeyError if it does not exist."""
    row = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None:
        raise KeyError(f"No product {product_id}")
    return dict(row)


def take_stock(db: sqlite3.Connection, product_id: int, quantity: int) -> None:
    """Remove sold items from the shelf."""
    with db:
        taken = db.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?", (quantity, product_id, quantity)
        ).rowcount
    if not taken:
        raise OutOfStock(product_id)


def return_stock(db: sqlite3.Connection, product_id: int, quantity: int) -> None:
    """Put items back on the shelf."""
    with db:
        db.execute("UPDATE products SET stock = stock + ? WHERE id = ?", (quantity, product_id))
