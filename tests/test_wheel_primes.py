import unittest
from wheel_primes import generate_wheel_primes

class TestWheelPrimes(unittest.TestCase):
    def test_generate_small(self):
        primes = generate_wheel_primes(10)
        self.assertEqual(primes, [2, 3, 5, 7])

    def test_generate_zero(self):
        primes = generate_wheel_primes(1)
        self.assertEqual(primes, [])

    def test_generate_empty(self):
        primes = generate_wheel_primes(0)
        self.assertEqual(primes, [])

if __name__ == '__main__':
    unittest.main()
