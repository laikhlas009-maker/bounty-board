import unittest
from src.replenishment.models import Box, Item
from src.replenishment.core import replenish_whole_box

class TestReplenishment(unittest.TestCase):
    def test_whole_box_replenishment_basic(self):
        inventory = [Box(id="b1", price=10.0, surplus=5, items=[Item(id="i1", size=2)])]
        demand = [Item(id="i1", size=2)]
        result = replenish_whole_box(inventory, demand)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, "b1")

    def test_tie_breaks_price_and_surplus(self):
        b1 = Box(id="b1", price=10.0, surplus=2, items=[Item(id="i1", size=1)])
        b2 = Box(id="b2", price=10.0, surplus=5, items=[Item(id="i1", size=1)])
        b3 = Box(id="b3", price=8.0, surplus=1, items=[Item(id="i1", size=1)])
        demand = [Item(id="i1", size=1)]
        # Lower price wins; if price ties, higher surplus wins
        result = replenish_whole_box([b1, b2, b3], demand)
        self.assertEqual(result[0].id, "b3")

        result_tie = replenish_whole_box([b1, b2], demand)
        self.assertEqual(result_tie[0].id, "b2")

if __name__ == "__main__":
    unittest.main()
