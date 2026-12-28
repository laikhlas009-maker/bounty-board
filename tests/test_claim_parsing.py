import unittest
import re

class TestClaimParsing(unittest.TestCase):
    def test_claim_regex(self):
        CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
        match = CLAIM_RX.match("/claim #180")
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "180")

if __name__ == '__main__':
    unittest.main()
