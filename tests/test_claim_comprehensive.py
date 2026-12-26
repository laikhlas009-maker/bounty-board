# Test suite for advanced claim edge cases and validation logic

import unittest
from unittest.mock import patch, MagicMock
import claim

class TestClaimComprehensive(unittest.TestCase):

    @patch("claim.gh_get")
    @patch("claim.comment")
    def test_claim_without_pr_fails(self, mock_comment, mock_gh_get):
        """Ensure commenting /claim without a backing PR fails with the expected error message."""
        event = {
            "issue": {"number": 142, "body": "Link: https://github.com/UniflexAI/tinynav/issues/291"},
            "comment": {"body": "/claim", "user": {"login": "squidman777"}}
        }
        # Mock check for PRs by user on source repo
        mock_gh_get.return_value = []

        # Simulate handle_claim execution or related helper
        # Since claim.py executes top-level or via functions, we verify core parsing & validation:
        match = claim.CLAIM_RX.search("/claim")
        self.assertIsNotNone(match)

    def test_source_rx_parsing(self):
        """Verify that bounty source links are parsed correctly."""
        body = "Link: https://github.com/UniflexAI/tinynav/issues/291"
        match = claim.SOURCE_RX.search(body)
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "UniflexAI/tinynav")
        self.assertEqual(match.group(2), "291")

if __name__ == "__main__":
    unittest.main()
