import unittest
from speed_estimator import SpeedEstimator

class TestSpeedEstimator(unittest.TestCase):
    def setUp(self):
        self.estimator = SpeedEstimator()

    def test_speed_estimate_pairs(self):
        # Test speed estimation when odometry arrives in pairs
        self.estimator.update(0.0, 0.0)
        speed = self.estimator.update(1.0, 1.0)
        self.assertIsNotNone(speed)
        self.assertGreater(speed, 0.0)

if __name__ == '__main__':
    unittest.main()
