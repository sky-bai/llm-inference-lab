import unittest

from weights import weight_sizes


class WeightSizesTest(unittest.TestCase):
    def test_70b(self):
        for bits, expected in [(16, 140), (8, 70), (4, 35)]:
            with self.subTest(bits=bits):
                self.assertEqual(weight_sizes(70, bits)[0], expected)

    def test_binary_units(self):
        self.assertAlmostEqual(weight_sizes(70, 4)[1], 32.59629, places=5)

    def test_fractional_billions(self):
        self.assertEqual(weight_sizes(1.5, 16)[0], 3)

    def test_invalid_input(self):
        for n in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                weight_sizes(n, 16)
