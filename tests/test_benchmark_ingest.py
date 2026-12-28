import unittest
from benchmark_ingest import ingest_benchmark_data

class TestBenchmarkIngest(unittest.TestCase):
    def test_ingest_valid_data(self):
        sample = '{"benchmark": "lateralus-lang", "score": 272.1}'
        result = ingest_benchmark_data(sample)
        self.assertEqual(result["benchmark"], "lateralus-lang")
        self.assertEqual(result["score"], 272.1)

    def test_ingest_empty_data(self):
        with self.assertRaises(ValueError):
            ingest_benchmark_data("")

if __name__ == '__main__':
    unittest.main()
