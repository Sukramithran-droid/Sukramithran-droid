import unittest

from features import normalize


class TestNormalize(unittest.TestCase):
    def test_position_and_size_do_not_matter(self):
        a = [[i, i * 2, 0] for i in range(21)]
        b = [[3 * x + 5, 3 * y + 5, 5] for x, y, _ in a]
        for p, q in zip(normalize(a), normalize(b)):
            self.assertAlmostEqual(p, q)

    def test_rejects_wrong_shape(self):
        with self.assertRaises(ValueError):
            normalize([[0, 0, 0]])


if __name__ == "__main__":
    unittest.main()
