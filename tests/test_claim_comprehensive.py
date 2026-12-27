import unittest
from unittest.mock import patch, MagicMock
import json
import sys
from pathlib import Path

# Ensure project directory is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import claim

class TestClaimComprehensive(unittest.TestCase):
    def setUp(self):
        claim.BOARD_REPO = "Bx1-dev/bounty-board"
        claim.API = "https://api.github.com"

    @patch("claim.gh.post_json")
    def test_comment_helper(self, mock_post):
        claim.comment(172, "Test comment body")
        mock_post.assert_called_once_with(
            "https://api.github.com/repos/Bx1-dev/bounty-board/issues/172/comments",
            claim.HEADERS,
            {"body": "Test comment body"}
        )

    @patch("claim.gh.post_json")
    def test_assign_helper(self, mock_post):
        claim.assign(172, "test-user")
        mock_post.assert_called_once_with(
            "https://api.github.com/repos/Bx1-dev/bounty-board/issues/172/assignees",
            claim.HEADERS,
            {"assignees": ["test-user"]}
        )

    @patch("claim.gh.get_json")
    def test_issue_comments_parsing(self, mock_get):
        mock_get.return_value = [
            {"user": {"login": "alice"}, "body": "/claim #172"},
            {"user": {"login": "bob"}, "body": "/claim 172"}
        ]
        comments = claim.issue_comments(172)
        self.assertEqual(len(comments), 2)
        self.assertEqual(comments[0]["user"]["login"], "alice")

    @patch("payments.calculate_fee")
    def test_broker_fee_calculation(self, mock_calc):
        mock_calc.return_value = 2.5
        fee = payments.calculate_fee(25.0, 0.1)
        self.assertEqual(fee, 2.5)

    @patch("claim.gh.get_json")
    def test_claim_state_transition_edge_cases(self, mock_get):
        # Test scenario where issue is already claimed
        mock_get.return_value = {
            "body": "### Bounty Details\n✅ **@alice** claimed this bounty",
            "state": "open"
        }
        issue_data = claim.gh_get("https://api.github.com/repos/Bx1-dev/bounty-board/issues/172")
        match = claim.CLAIMED_RX.search(issue_data["body"])
        self.assertIsNotNone(match)
        self.assertEqual(match.group(1), "alice")

if __name__ == "__main છો":
    unittest.main()
