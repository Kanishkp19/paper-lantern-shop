"""Takes money through the card company."""
from typing import Protocol


class PaymentFailed(Exception):
    """The card company said no."""


class Gateway(Protocol):
    """What we need from a card company."""

    def charge(self, card_token: str, amount: float) -> str:
        """Take the money and return a receipt number."""

    def refund(self, receipt: str) -> None:
        """Give all the money back."""


class FakeGateway:
    """Stands in for the card company in tests. It remembers every charge."""

    def __init__(self) -> None:
        self.charges: list[float] = []
        self.refunds: list[str] = []

    def charge(self, card_token: str, amount: float) -> str:
        """Pretend to take the money."""
        if card_token == "declined":
            raise PaymentFailed("The card was declined")
        self.charges.append(amount)
        return f"receipt-{len(self.charges)}"

    def refund(self, receipt: str) -> None:
        """Pretend to give the money back."""
        self.refunds.append(receipt)
