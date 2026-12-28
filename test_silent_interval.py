import unittest
import struct
from silent_interval import SilenceDetector


class TestSilenceDetector(unittest.TestCase):
    def test_heuristic_detection(self):
        # Create 16-bit PCM: 1000 samples of silence (0) followed by 1000 samples of tone (10000)
        silent_chunk = struct.pack("1000h", *([0] * 1000))
        tone_chunk = struct.pack("1000h", *([10000] * 1000))
        pcm_data = silent_chunk + tone_chunk

        detector = SilenceDetector(sample_rate=8000, threshold=0.01, mode="heuristic")
        intervals = detector.detect(pcm_data, chunk_size=2000)
        
        self.assertEqual(len(intervals), 1)
        self.assertEqual(intervals[0], (0, 1000))

    def test_ml_detection(self):
        silent_chunk = struct.pack("1000h", *([0] * 1000))
        tone_chunk = struct.pack(
            "1000h", *([5000 if i % 2 == 0 else -5000 for i in range(1000)])
        )
        pcm_data = silent_chunk + tone_chunk

        detector = SilenceDetector(sample_rate=8000, threshold=0.01, mode="ml")
        intervals = detector.detect(pcm_data, chunk_size=2000)
        
        self.assertEqual(len(intervals), 1)
        self.assertEqual(intervals[0], (0, 1000))


if __name__ == "__main__":
    unittest.main()
