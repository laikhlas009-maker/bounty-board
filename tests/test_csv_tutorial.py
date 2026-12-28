import unittest
from csv_tutorial import reconcile_turnstile_counts

class TestCsvTutorial(unittest.TestCase):
    def test_reconcile_turnstile_counts_dict(self):
        data = [
            {"station": "A", "count": "10"},
            {"station": "A", "count": 5},
            {"station": "B", "count": "20"}
        ]
        result = reconcile_turnstile_counts(data)
        self.assertEqual(result, {"A": 15, "B": 20})

    def test_reconcile_turnstile_counts_list(self):
        data = [
            ("A", 10),
            ("A", "5" ),
            ("B", 20)
        ]
        result = reconcile_turnstile_counts(data)
        self.assertEqual(result, {"A": 15, "B": 20})

    def test_invalid_counts(self):
        data = [
            {"station": "A", "count": "invalid"},
            ("B", None)
        ]
        result = reconcile_turnstile_counts(data)
        self.assertEqual(result, {"A": 0, "B": 0})

if __name__ == "__main__":
    unittest.main()
