import unittest
from weighted_interval import weighted_interval_scheduling

class TestWeightedIntervalScheduling(unittest.TestCase):
    def test_basic_scheduling(self):
        # jobs: (start, finish, weight)
        jobs = [(1, 4, 5), (3, 5, 1), (0, 6, 8), (4, 7, 4), (3, 8, 6), (5, 9, 2), (6, 10, 2), (8, 11, 4)]
        max_weight, selected = weighted_interval_scheduling(jobs)
        self.assertEqual(max_weight, 18)

    def test_empty_jobs(self):
        max_weight, selected = weighted_interval_scheduling([])
        self.assertEqual(max_weight, 0)
        self.assertEqual(selected, [])

if __name__ == '__main__':
    unittest.main()
