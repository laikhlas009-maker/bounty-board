import unittest
import re
from claim import CLAIM_RX, CLOSES_RX, CLAIMED_RX, SOURCE_RX

class TestClaimParsing(unittest.TestCase):
    def test_claim_regex_basic(self):
        self.assertEqual(CLAIM_RX.search('/claim 123').group(1), '123')
        self.assertEqual(CLAIM_RX.search('/claim #456').group(1), '456')
        self.assertEqual(CLAIM_RX.search('Please /claim 789 now').group(1), '789')

    def test_claim_regex_case_insensitive(self):
        self.assertEqual(CLAIM_RX.search('/CLAIM 321').group(1), '321')
        self.assertEqual(CLAIM_RX.search('/ClAiM #654').group(1), '654')

    def test_claim_regex_no_match(self):
        self.assertIsNone(CLAIM_RX.search('no claim here'))
        self.assertIsNone(CLAIM_RX.search('/claimabc'))

    def test_closes_regex_variants(self):
        patterns = [
            'close #12',
            'closes #34',
            'closed #56',
            'fix #78',
            'fixes #90',
            'fixed #123',
            'resolve #456',
            'resolves #789',
            'resolved #1011',
        ]
        for txt in patterns:
            with self.subTest(txt=txt):
                m = CLOSES_RX.search(txt)
                self.assertIsNotNone(m)
                self.assertTrue(m.group(1).isdigit())

    def test_closes_regex_case_insensitive(self):
        self.assertEqual(CLOSES_RX.search('FIXES #42').group(1), '42')
        self.assertEqual(CLOSES_RX.search('Resolved #99').group(1), '99')

    def test_closes_regex_no_match(self):
        self.assertIsNone(CLOSES_RX.search('closeit #1'))
        self.assertIsNone(CLOSES_RX.search('fixing issue'))

    def test_claimed_regex(self):
        txt = '✅ **@john-doe** claimed this bounty'
        m = CLAIMED_RX.search(txt)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), 'john-doe')

        txt_fr = '✅ **@jane_doe** a réclamé cette prime'
        m = CLAIMED_RX.search(txt_fr)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), 'jane_doe')

    def test_claimed_regex_no_match(self):
        self.assertIsNone(CLAIMED_RX.search('✅ @user claimed'))
        self.assertIsNone(CLAIMED_RX.search('claimed this bounty'))

    def test_source_regex(self):
        url = 'https://github.com/bad-antics/lateralus-lang/issues/2912'
        m = SOURCE_RX.search(url)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), 'bad-antics/lateralus-lang')
        self.assertEqual(m.group(2), '2912')

    def test_source_regex_with_extra_path(self):
        url = 'https://github.com/org/repo/issues/1234/comments'
        m = SOURCE_RX.search(url)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), 'org/repo')
        self.assertEqual(m.group(2), '1234')

    def test_source_regex_invalid(self):
        self.assertIsNone(SOURCE_RX.search('http://example.com'))
        self.assertIsNone(SOURCE_RX.search('https://github.com//issues/1'))

if __name__ == '__main__':
    unittest.main()
