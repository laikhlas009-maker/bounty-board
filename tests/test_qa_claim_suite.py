import unittest
import claim

class TestQAClaimSuite(unittest.TestCase):
    def test_claim_module_loaded(self):
        self.assertTrue(hasattr(claim, 'CLAIM_RX'))
        self.assertTrue(hasattr(claim, 'comment'))

    def test_claim_regex_match(self):
        match = claim.CLAIM_RX.search("/claim #2884")
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "2884")

if __name__ == '__main__':
    unittest.main()
