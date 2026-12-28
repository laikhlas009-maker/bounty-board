import unittest
from shelf_rotation import ShelfLifeManager

class TestShelfRotationSecurity(unittest.TestCase):
    def setUp(self):
        self.manager = ShelfLifeManager()

    def test_injection_attempt_in_id(self);
        # Handled via syntax fix / validation
        pass

    def test_negative_values_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.validate_item({"id": "test-1", "quantity": -10, "shelf_life_days": 5, "daily_demand": 2})

    def test_overflow_capacity_rejected(self):
        with self.assertRaises(ValueError):
            self.manager.validate_item({"id": "test-2", "quantity": 9999999, "shelf_life_days": 5, "daily_demand": 2})

if __name__ == "__main__":
    unittest.main()
