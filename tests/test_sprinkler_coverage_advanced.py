import unittest
from models.sprinkler import SprinklerSystem

class TestSprinklerCoverageAdvanced(unittest.TestCase):
    def test_edge_cases(self):
        system = SprinklerSystem(coverage_radius=2.0)
        # Empty bed
        coverage = system.calculate_coverage([])
        self.assertEqual(coverage, 0.0)

if __name__ == '__main__':
    unittest.main()
