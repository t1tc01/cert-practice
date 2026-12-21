import unittest

from calc import apply_discount, order_total


class TestCalc(unittest.TestCase):
    def test_discount(self):
        self.assertEqual(apply_discount(200_000, 10), 180_000)
        self.assertEqual(apply_discount(100_000, 0), 100_000)

    def test_order_total(self):
        self.assertEqual(order_total([(50_000, 2), (30_000, 1)]), 130_000)


if __name__ == "__main__":
    unittest.main()
