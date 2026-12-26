import unittest
import time
from weighted_interval import weighted_interval_scheduling, Interval


class TestWeightedIntervalScheduling(unittest.TestCase):

    def test_empty_intervals(self):
        self.assertEqual(weighted_interval_scheduling([]), (0, []))

    def test_single_interval(self):
        intervals = [Interval(1, 3, 5)]
        max_weight, selected = weighted_interval_scheduling(intervals)
        self.assertEqual(max_weight, 5)
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0].weight, 5)

    def test_non_overlapping_intervals(self):
        intervals = [
            Interval(1, 2, 10),
            Interval(3, 4, 20),
            Interval(5, 6, 30)
        ]
        max_weight, selected = weighted_interval_scheduling(intervals)
        self.assertEqual(max_weight, 60)
        self.assertEqual(len(selected), 3)

    def test_overlapping_heavy_vs_multiple_light(self):
        # Interval 1: 0-10, weight 100
        # Intervals 2 & 3: 0-3 (w=40), 4-10 (w=70) -> total weight 110
        intervals = [
            Interval(0, 10, 100),
            Interval(0, 3, 40),
            Interval(4, 10, 70)
        ]
        max_weight, selected = weighted_interval_scheduling(intervals)
        self.assertEqual(max_weight, 110)
        self.assertEqual(len(selected), 2)
        self.assertEqual({i.weight for i in selected}, {40, 70})

    def test_zero_and_negative_weights(self):
        intervals = [
            Interval(0, 5, -10),
            Interval(5, 10, 0),
            Interval(10, 15, 15)
        ]
        max_weight, selected = weighted_interval_scheduling(intervals)
        # Should ideally pick positive weight, or handle gracefully
        self.assertGreaterEqual(max_weight, 0)

    def test_point_intervals_zero_duration(self):
        intervals = [
            Interval(2, 2, 5),
            Interval(2, 2, 10)
        ]
        max_weight, selected = weighted_interval_scheduling(intervals)
        self.assertGreaterEqual(max_weight, 0)

    def test_performance_large_dataset(self):
        # Generate 1000 intervals
        intervals = [Interval(i, i + 2, i + 1) for i in range(1000)]
        start_time = time.time()
        max_weight, selected = weighted_interval_scheduling(intervals)
        duration = time.time() - start_time
        self.assertGreater(max_weight, 0)
        self.assertLess(duration, 2.0, "Performance test took too long")


if __name__ == '__main__':
    unittest.main()
