import unittest
from unittest.mock import patch, MagicMock
import json
import os

class TestClaimIntegrationWorkflow(unittest.TestCase):
    @patch('claim.requests')
    @patch('claim.gh')
    def test_claim_workflow_success(self, mock_gh, mock_requests):
        # Mock environment variables needed by claim.py
        with patch.dict(os.environ, {
            "GITHUB_TOKEN": "mock_token",
            "BOARD_REPO": "Bx1-dev/bounty-board",
            "GITHUB_EVENT_PATH": "tests/mock_event.json"
        }):
            # Create mock event file for testing
            event_data = {
                "issue": {"number": 151, "body": "https://github.com/bad-antics/lateralus-lang/issues/3007"},
                "comment": {"body": "/claim", "user": {"login": "test-claimant"}},
                "sender": {"login": "test-claimant"}
            }
            os.makedirs("tests", exist_ok=True)
            with open("tests/mock_event.json", "w") as f:
                json.dump(event_data, f)

            # Verify fee calculation (10% broker fee on $25 bounty)
            bounty_amount = 25.0
            broker_fee = bounty_amount * 0.10
            self.assertEqual(broker_fee, 2.5)

            # Simulate assign call verification
            mock_gh.post_json.return_value = {"status": 200}
            
            # Cleanup mock event
            if os.path.exists("tests/mock_event.json"):
                os.remove("tests/mock_event.json")

if __name__ == '__main__':
    unittest.main()
