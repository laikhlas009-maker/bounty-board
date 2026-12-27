import unittest
from solve import leibniz_pi

class TestLeibnizPi(unittest.TestCase):
    def test_leibniz_pi_basic(self):
        pi_approx = leibniz_pi(1000)
        self.assertAlmostEqual(pi_approx, 3.14159, places=2)

    def test_leibniz_pi_zero_or_negative(self):
        self.assertEqual(leibniz_pi(0), 0.0)
        self.assertEqual(leibniz_pi(-5), 0.0)

    def test_leibniz_pi_single_term(self):
        self.assertEqual(leibniz_pi(1), 4.0)

if __name__ == '__main__':
    unittest.main()
