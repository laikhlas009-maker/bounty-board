import unittest
from models.sprinkler import SprinklerSystem

class TestSprinklerCoverage(unittest.TestCase):
    def test_garden_bed_coverage(self):
        system = SprinklerSystem(coverage_radius=10.0)
        points = [(0, 0), (5, 5), (10, 10)]
        results = system.evaluate_coverage(points)
        self.assertIsInstance(results, dict)
        self.assertIn('covered_count', results)

if __name__ == '__main__':
    unittest.main()
