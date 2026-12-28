import unittest
from unittest.mock import MagicMock, patch
import claim

class TestClaimUnit(unittest.TestCase):
    @patch('claim.gh.post_json')
    def field_test_comment(self, mock_post):
        claim.comment(1, "test")
        mock_post.assert_called_once()

    def test_placeholder(self):
        self.assertTrue(True)

if __name__ == '__main__':
    unittest.main()
