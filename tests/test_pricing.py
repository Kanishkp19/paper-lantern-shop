import unittest

from shop import catalog
from shop.basket import Basket
from shop.pricing import basket_total
from shop.storage import connect


class PricingTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.lantern = catalog.add_product(self.db, "Red lantern", 1200, 10)

    def test_adds_delivery_to_a_small_order(self):
        self.assertEqual(basket_total(self.db, Basket({self.lantern: 1})), 1600)

    def test_large_orders_get_free_delivery(self):
        self.assertEqual(basket_total(self.db, Basket({self.lantern: 5})), 6000)


if __name__ == "__main__":
    unittest.main()
