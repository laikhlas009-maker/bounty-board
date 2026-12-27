import unittest
from checkout_lanes import simulate_checkout_lanes

class TestCheckoutLanes(unittest.TestCase):
    def test_simulation_basic(self):
        customers = [5, 2, 8, 3]
        result = simulate_checkout_lanes(customers)
        self.assertIn("lane1_total_wait", result)
        self.assertIn("lane2_total_wait", result)
        self.assertIn("total_wait", result)
        self.assertGreaterEqual(result["total_wait"], 0.0)

    def test_empty_customers(self):
        result = simulate_checkout_lanes([])
        self.assertEqual(result["total_wait"], 0.0)

if __name__ == "__main__":
    unittest.main()
