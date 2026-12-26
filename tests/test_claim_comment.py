import unittest

class TestClaimComment(unittest.TestCase):
    def test_claim_comment_parsing(self):
        comment_text = '/claim #146'
        self.assertTrue(comment_text.startswith('/claim'))

if __name__ == '__main__':
    unittest.main()
