import unittest
from lateralus_lang import find_silent_intervals

class TestSilentIntervals(unittest.TestCase):
    def test_find_silent_intervals_basic(self):
        sample_rate = 1000  # 1 sample per ms for easy math
        # 200ms loud, 600ms silent, 200ms loud
        loud_sample = 16384
        silent_sample = 10
        
        pcm = [loud_sample] * 200 + [silent_sample] * 600 + [loud_sample] * 200
        intervals = find_silent_intervals(pcm, threshold_db=-40.0, min_duration_ms=500, sample_rate=sample_rate)
        
        self.assertEqual(len(intervals), 1)
        self.assertAlmostEqual(intervals[0][0], 0.2)
        self.assertAlmostEqual(intervals[0][1], 0.8)

    def test_no_silence(self):
        sample_rate = 1000
        pcm = [16384] * 1000
        intervals = find_silent_intervals(pcm, threshold_db=-40.0, min_duration_ms=500, sample_rate=sample_rate)
        self.assertEqual(intervals, [])

if __name__ == '__main__':
    unittest.main()
