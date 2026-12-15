import time
import unittest
from unittest.mock import patch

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

    def test_a_session_ends_after_30_minutes(self):
        token = auth.log_in(self.db, "mia@sample.invalid", "paper-moon")
        with patch("shop.auth.time.time", return_value=time.time() + 31 * 60), self.assertRaises(auth.NotLoggedIn):
            auth.current_customer(self.db, token)


if __name__ == "__main__":
    unittest.main()
