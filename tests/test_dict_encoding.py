import unittest
from dict_encoding import filter_shipment_rows

class TestDictEncoding(unittest.TestCase):
    def test_filter_shipment_rows_basic(self):
        rows = [
            {"id": 1, "label": "express", "weight": 5.2},
            {"id": 2, "label": "standard", "weight": 12.0},
            {"id": 3, "label": "express", "weight": 2.1},
        ]
        mask = [True, False, True]
        filtered = filter_shipment_rows(rows, mask)
        self.assertEqual(len(filtered), 2)
        self.assertEqual(filtered[0]["id"], 1)
        self.assertEqual(filtered[1]["id"], 3)

    def test_filter_shipment_rows_empty(self):
        self.assertEqual(filter_shipment_rows([], []), [])

if __name__ == "__main":
    unittest.main()
