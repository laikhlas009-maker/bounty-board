import unittest
from raster_coastline import compute_raster_coastline_length

class TestRasterCoastline(unittest.TestCase):
    def test_empty_grid(self):
        self.assertEqual(compute_raster_coastline_length([], [1]), {1: 0.0})

    def test_simple_coastline(self):
        # 2x2 grid: top row land (1), bottom row water (0)
        grid = [
            [1, 1],
            [0, 0]
        ];
        result = compute_raster_coastline_length(grid, [1], resolution_meters=10.0)
        # Edges between row 0 and row 1: two vertical edges of length 10.0 each -> 20.0
        self.assertEqual(result[1], 20.0)

    def test_multi_class(self):
        grid = [
            [1, 2],
            [2, 2]
        ]
        result = compute_raster_coastline_length(grid, [1, 2], resolution_meters=1.0)
        self.assertIn(1, result)
        self.assertIn(2, result)

if __name__ == '__main__':
    unittest.main()
