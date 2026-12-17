import unittest

from shop import auth, catalog, orders
from shop.basket import Basket
from shop.catalog import OutOfStock
from shop.payments import FakeGateway, PaymentFailed
from shop.storage import connect


class OrdersTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.gateway = FakeGateway()
        self.customer = auth.create_account(self.db, "mia@sample.invalid", "paper-moon")
        self.lantern = catalog.add_product(self.db, "Red lantern", 1200, 3)

    def stock(self):
        return catalog.get_product(self.db, self.lantern)["stock"]

    def test_charges_the_card_and_takes_the_stock(self):
        order = orders.place_order(self.db, self.gateway, self.customer, Basket({self.lantern: 2}), "card", "key-1")
        self.assertEqual(orders.get_order(self.db, order)["total_pennies"], 2800)
        self.assertEqual(self.gateway.charges, [2800])
        self.assertEqual(self.stock(), 1)

    def test_keeps_the_stock_when_the_card_is_declined(self):
        with self.assertRaises(PaymentFailed):
            orders.place_order(self.db, self.gateway, self.customer, Basket({self.lantern: 2}), "declined", "key-1")
        self.assertEqual(self.stock(), 3)

    def test_a_refund_returns_the_stock_only_once(self):
        order = orders.place_order(self.db, self.gateway, self.customer, Basket({self.lantern: 2}), "card", "key-1")
        orders.refund_order(self.db, self.gateway, order)
        self.assertEqual(self.stock(), 3)
        with self.assertRaises(ValueError):
            orders.refund_order(self.db, self.gateway, order)

    def test_pressing_pay_twice_charges_once(self):
        first, second = (
            orders.place_order(self.db, self.gateway, self.customer, Basket({self.lantern: 1}), "card", "key-1")
            for _ in range(2)
        )
        self.assertEqual(first, second)
        self.assertEqual(self.gateway.charges, [1600])

    def test_nobody_pays_for_an_item_that_is_gone(self):
        with self.assertRaises(OutOfStock):
            orders.place_order(self.db, self.gateway, self.customer, Basket({self.lantern: 4}), "card", "key-1")
        self.assertEqual(self.gateway.charges, [])


if __name__ == "__main__":
    unittest.main()
