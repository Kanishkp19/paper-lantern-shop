import unittest

from shop import catalog
from shop.storage import connect


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.lantern = catalog.add_product(self.db, "Red lantern", 1200, 2)

    def test_lists_only_products_in_stock(self):
        catalog.add_product(self.db, "Sold out lantern", 900, 0)
        self.assertEqual([p["name"] for p in catalog.list_products(self.db)], ["Red lantern"])

    def test_refuses_to_sell_more_than_we_have(self):
        with self.assertRaises(catalog.OutOfStock):
            catalog.take_stock(self.db, self.lantern, 3)


if __name__ == "__main__":
    unittest.main()
