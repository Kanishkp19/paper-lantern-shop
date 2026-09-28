import unittest

from shop import auth
from shop.storage import connect


class AuthTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.customer = auth.create_account(self.db, "Mia@sample.invalid", "paper-moon")

    def test_logs_in_with_the_right_password(self):
        token = auth.log_in(self.db, "mia@sample.invalid", "paper-moon")
        self.assertEqual(auth.current_customer(self.db, token), self.customer)

    def test_refuses_a_wrong_password(self):
        with self.assertRaises(auth.NotLoggedIn):
            auth.log_in(self.db, "mia@sample.invalid", "wrong")


if __name__ == "__main__":
    unittest.main()
