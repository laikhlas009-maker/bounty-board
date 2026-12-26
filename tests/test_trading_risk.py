import unittest
from trading_risk import calculate_position_size, calculate_risk

class TestTradingRisk(unittest.TestCase):
    def test_calculate_risk(self):
        risk = calculate_risk(10000, 9500, 100)
        self.assertAlmostEqual(risk, 500.0)

    def test_calculate_position_size(self):
        size = calculate_position_size(10000, 0.02, 100, 95)
        self.assertGreater(size, 0)

if __name__ == '__main__':
    unittest.main()
