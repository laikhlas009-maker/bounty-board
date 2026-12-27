import unittest
from models.sprinkler import SprinklerSystem

class TestSprinklerSystem(unittest.TestCase):
    def test_initialization(self):
        system = SprinklerSystem(coverage_radius=5.0)
        self.assertEqual(system.radius, 5.0)

    def test_coverage_calculation(self):
        system = SprinklerSystem(coverage_radius=5.0)
        garden_bed = [(0, 0), (3, 4)]
        coverage = system.calculate_coverage(garden_bed)
        self.assertTrue(coverage >= 0.0)

if __name__ == '__main__':
    unittest.main()
