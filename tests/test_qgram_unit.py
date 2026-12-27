import unittest
from qgram import qgram_score, analyze_qgram

class TestQGram(unittest.TestCase):
    def test_qgram_perfect_score_edge_case(self):
        # Verify handling when bigram score hides different strings
        s1 = "abc"
        s2 = "acb"
        score = qgram_score(s1, s2)
        self.assertIsNotNone(score)
        analysis = analyze_qgram(s1, s2)
        self.assertIn('match', analysis or {}) 

if __name__ == '__main__':
    unittest.main()
