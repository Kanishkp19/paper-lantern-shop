import unittest

from shop import api, auth, catalog
from shop.emails import FakeOutbox
from shop.payments import FakeGateway
from shop.storage import connect


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.gateway, self.outbox = FakeGateway(), FakeOutbox()
        self.lantern = catalog.add_product(self.db, "Red lantern", 1200, 3)
        self.token = self.log_in("mia@sample.invalid")

    def log_in(self, email):
        auth.create_account(self.db, email, "paper-moon")
        return api.post_login(self.db, email, "paper-moon")["token"]

    def buy(self, token):
        return api.post_order(self.db, self.gateway, self.outbox, token, {self.lantern: 1}, "card", "key-1")

    def test_buying_sends_a_receipt(self):
        self.buy(self.token)
        self.assertIn("You paid 16.00", self.outbox.sent[0][2])

    def test_visitors_cannot_buy(self):
        with self.assertRaises(auth.NotLoggedIn):
            self.buy("not-a-token")

    def test_customers_cannot_see_each_others_orders(self):
        order = self.buy(self.token)
        with self.assertRaises(KeyError):
            api.get_order(self.db, self.log_in("tom@sample.invalid"), order["id"])


if __name__ == "__main__":
    unittest.main()
