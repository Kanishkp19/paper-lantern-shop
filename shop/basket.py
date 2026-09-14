"""What a customer is about to buy."""
from dataclasses import dataclass, field

MAX_PER_PRODUCT = 20


@dataclass
class Basket:
    """Product ids and how many of each."""

    items: dict[int, int] = field(default_factory=dict)

    def add(self, product_id: int, quantity: int = 1) -> None:
        """Put more of a product in the basket."""
        total = self.items.get(product_id, 0) + quantity
        if quantity < 1 or total > MAX_PER_PRODUCT:
            raise ValueError(f"Choose between 1 and {MAX_PER_PRODUCT}")
        self.items[product_id] = total

    def remove(self, product_id: int) -> None:
        """Take a product out of the basket."""
        self.items.pop(product_id, None)
