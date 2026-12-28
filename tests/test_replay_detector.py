import unittest
from replay_detector import detect_replayed_rows

class TestReplayDetector(unittest.TestCase):
    def test_no_replay(self):
        rows = [
            {"id": "1", "timestamp": "2023-10-31T23:59:59Z", "amount": 100},
            {"id": "2", "timestamp": "2023-11-01T00:00:01Z", "amount": 150},
        ]
        replayed = detect_replayed_rows(rows)
        self.assertEqual(len(replayed), 0)

    def test_monthly_boundary_replay(self):
        rows = [
            {"id": "A", "timestamp": "2023-10-31T23:55:00Z", "amount": 500},
            {"id": "A", "timestamp": "2023-11-01T00:05:00Z", "amount": 500},
        ]
        replayed = detect_replayed_rows(rows)
        self.assertEqual(len(replayed), 1)
        self.assertEqual(replayed[0]["id"], "A")

if __name__ == "__main__":
    unittest.main()
