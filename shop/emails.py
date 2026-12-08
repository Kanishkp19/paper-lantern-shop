"""Emails that the shop sends to customers."""
import sqlite3
from typing import Protocol


class Outbox(Protocol):
    """Anything that can send an email."""

    def send(self, to: str, subject: str, body: str) -> None:
        """Send one email."""


class FakeOutbox:
    """Keeps emails in a list, for tests."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def send(self, to: str, subject: str, body: str) -> None:
        """Remember the email."""
        self.sent.append((to, subject, body))


def _address(db: sqlite3.Connection, customer_id: int) -> str:
    return db.execute("SELECT email FROM customers WHERE id = ?", (customer_id,)).fetchone()["email"]


def send_receipt(db: sqlite3.Connection, outbox: Outbox, order: dict) -> None:
    """Thank the customer and say what they paid."""
    body = f"Thank you! You paid {order['total_pennies'] / 100:.2f}. Receipt: {order['receipt']}"
    outbox.send(_address(db, order["customer_id"]), f"Your order {order['id']}", body)
