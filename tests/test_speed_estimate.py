import unittest
import time
from unittest.mock import patch

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from speed_estimator import SpeedEstimator


class TestSpeedEstimator(unittest.TestCase):
    """Test suite for SpeedEstimator class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.estimator = SpeedEstimator(window_size=10, min_samples=2)
    
    def test_initial_state(self):
        """Test that estimator starts with no samples."""
        self.assertEqual(self.estimator.sample_count, 0)
        self.assertIsNone(self.estimator.estimate_speed())
    
    def test_single_sample_no_speed(self):
        """Test that a single sample returns None for speed."""
        self.estimator.add_sample(1.0, 0.0)
        self.assertIsNone(self.estimator.estimate_speed())
    
    def test_two_samples_basic_speed(self):
        """Test basic speed calculation with two samples."""
        self.estimator.add_sample(0.0, 0.0)
        self.estimator.add_sample(1.0, 5.0)
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, 5.0, places=5)
    
    def test_multiple_samples_average_speed(self):
        """Test speed calculation with multiple samples."""
        # Add samples at 1-second intervals, moving 2 units each second
        for i in range(5):
            self.estimator.add_sample(float(i), float(i * 2))
        
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, 2.0, places=5)
    
    def test_window_size_limit(self):
        """Test that window size is respected."""
        estimator = SpeedEstimator(window_size=3, min_samples=2)
        
        # Add more samples than window size
        for i in range(5):
            estimator.add_sample(float(i), float(i * 10))
        
        self.assertEqual(estimator.sample_count, 3)
        
        # Should use only the last 3 samples
        speed = estimator.estimate_speed()
        self.assertIsNotNone(speed)
        # Last 3 samples: (2,20), (3,30), (4,40) -> speed = (40-20)/(4-2) = 10
        self.assertAlmostEqual(speed, 10.0, places=5)
    
    def test_negative_speed(self):
        """Test negative speed (moving backwards)."""
        self.estimator.add_sample(0.0, 10.0)
        self.estimator.add_sample(1.0, 5.0)
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, -5.0, places=5)
    
    def test_zero_speed(self):
        """Test zero speed (stationary)."""
        self.estimator.add_sample(0.0, 5.0)
        self.estimator.add_sample(1.0, 5.0)
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, 0.0, places=5)
    
    def test_same_timestamp(self):
        """Test handling of same timestamp (should return None)."""
        self.estimator.add_sample(1.0, 0.0)
        self.estimator.add_sample(1.0, 5.0)
        self.assertIsNone(self.estimator.estimate_speed())
    
    def test_decreasing_timestamps(self):
        """Test handling of decreasing timestamps (should return None)."""
        self.estimator.add_sample(2.0, 0.0)
        self.estimator.add_sample(1.0, 5.0)
        self.assertIsNone(self.estimator.estimate_speed())
    
    def test_reset(self):
        """Test that reset clears all samples."""
        self.estimator.add_sample(0.0, 0.0)
        self.estimator.add_sample(1.0, 5.0)
        self.assertEqual(self.estimator.sample_count, 2)
        
        self.estimator.reset()
        self.assertEqual(self.estimator.sample_count, 0)
        self.assertIsNone(self.estimator.estimate_speed())
    
    def test_min_samples_configurable(self):
        """Test that min_samples is configurable."""
        estimator = SpeedEstimator(window_size=10, min_samples=3)
        
        estimator.add_sample(0.0, 0.0)
        estimator.add_sample(1.0, 5.0)
        self.assertIsNone(estimator.estimate_speed())
        
        estimator.add_sample(2.0, 10.0)
        speed = estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, 5.0, places=5)
    
    def test_large_time_delta(self):
        """Test with large time delta."""
        self.estimator.add_sample(0.0, 0.0)
        self.estimator.add_sample(1000.0, 100.0)
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, 0.1, places=5)
    
    def test_float_precision(self):
        """Test floating point precision handling."""
        self.estimator.add_sample(0.0, 0.0)
        self.estimator.add_sample(0.1, 0.5)
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        self.assertAlmostEqual(speed, 5.0, places=4)
    
    def test_odometry_pairs_arriving_in_sequence(self):
        """Test that odometry data arriving in pairs is handled correctly."""
        # Simulate odometry pairs arriving over time
        base_time = time.time()
        
        # First pair
        self.estimator.add_sample(base_time, 0.0)
        self.estimator.add_sample(base_time + 0.1, 1.0)
        speed1 = self.estimator.estimate_speed()
        self.assertIsNotNone(speed1)
        self.assertAlmostEqual(speed1, 10.0, places=4)
        
        # Second pair (continuing motion)
        self.estimator.add_sample(base_time + 0.2, 2.0)
        self.estimator.add_sample(base_time + 0.3, 3.0)
        speed2 = self.estimator.estimate_speed()
        self.assertIsNotNone(speed2)
        
        # Speed should still be approximately 10 units/sec
        self.assertAlmostEqual(speed2, 10.0, places=4)
    
    def test_inconsistent_speed(self):
        """Test with inconsistent speed changes."""
        self.estimator.add_sample(0.0, 0.0)
        self.estimator.add_sample(1.0, 10.0)  # 10 units/sec
        self.estimator.add_sample(2.0, 15.0)   # 5 units/sec
        
        speed = self.estimator.estimate_speed()
        self.assertIsNotNone(speed)
        # Average speed over the window: (15-0)/(2-0) = 7.5
        self.assertAlmostEqual(speed, 7.5, places=5)
    
    def test_empty_estimator(self):
        """Test estimator with no samples."""
        self.assertIsNone(self.estimator.estimate_speed())
    
    def test_sample_count_property(self):
        """Test sample_count property."""
        self.assertEqual(self.estimator.sample_count, 0)
        self.estimator.add_sample(0.0, 0.0)
        self.assertEqual(self.estimator.sample_count, 1)
        self.estimator.add_sample(1.0, 5.0)
        self.assertEqual(self.estimator.sample_count, 2)


if __name__ == '__main__':
    unittest.main()
