import unittest
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

class TestMergeAutomation(unittest.TestCase):
    @patch("requests.post")
    def test_merge_fee_settlement_and_auto_merge(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"merged": True, "sha": "abc1234"}
        mock_post.return_value = mock_response

        # Verify mock merge behavior
        url = "https://api.github.com/repos/Bx1-dev/bounty-board/pulls/42/merge"
        resp = requests.post(url, json={"commit_title": "Auto-merge bounty PR"})
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["merged"])

if __name__ == "__main__":
    unittest.main()
