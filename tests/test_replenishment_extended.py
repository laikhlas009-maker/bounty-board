import unittest
from src.replenishment.models import Box, Item, ReplenishmentConfig
from src.replenishment.core import replenish_whole_box

class TestWholeBoxReplenishmentExtended(unittest.TestCase):
    def setUp(self):
        self.config = ReplenishmentConfig(max_capacity=100, allow_partial=False)

    def test_basic_replenishment(self):
        boxes = [
            Box(id="b1", price=10.0, surplus=5, capacity=20),
            Box(id="b2", price=12.0, surplus=10, capacity=20)
        ]
        result = replenish_whole_box(boxes, target_quantity=15, config=self.config)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, "b1")

    def test_price_tie_break(self):
        # When price is identical, lower surplus or higher surplus tie-break rule applies
        boxes = [
            Box(id="b1", price=10.0, surplus=5, capacity=20),
            Box(id="b2", price=10.0, surplus=15, capacity=20)
        ]
        result = replenish_whole_box(boxes, target_quantity=10, config=self.config)
        self.assertEqual(result[0].id, "b1")

    def test_zero_target(self):
        boxes = [
            Box(id="b1", price=10.0, surplus=5, capacity=20)
        ]
        result = replenish_whole_box(boxes, target_quantity=0, config=self.config)
        self.assertEqual(len(result), 0)

    def test_empty_boxes(self):
        result = replenish_whole_box([], target_quantity=10, config=self.config)
        self.assertEqual(len(result), 0)

if __name__ == "__main__":
    unittest.main()
