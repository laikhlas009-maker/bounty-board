import unittest
from photo_utils import calculate_print_sizing, check_crop_boundaries

class TestPhotoUtils(unittest.TestCase):
    def test_calculate_print_sizing(self):
        # Test aspect ratio and dimension calculations for batch photo prints
        width, height = 3000, 2000
        target_w, target_h = 6.0, 4.0
        res = calculate_print_sizing(width, height, target_w, target_h)
        self.assertIsNotNone(res)
        self.assertEqual(res["scale"], 500.0)

    def test_check_crop_boundaries(self):
        # Test crop limits and safe zones
        crop_box = (100, 100, 1900, 1400)
        image_dims = (2000, 1500)
        valid = check_crop_boundaries(crop_box, image_dims)
        self.assertTrue(valid)

        invalid_crop = (-10, 100, 1900, 1400)
        self.assertFalse(check_crop_boundaries(invalid_crop, image_dims))

if __name__ == "__main":
    unittest.main()
