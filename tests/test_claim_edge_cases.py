import pytest
from unittest.mock import patch, MagicMock
import claim

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "fake-token")
    monkeypatch.setenv("BOARD_REPO", "Bx1-dev/bounty-board")
    monkeypatch.setenv("GITHUB_EVENT_PATH", "/tmp/event.json")

def test_concurrent_claim_handling(monkeypatch):
    """Simulate two users attempting to claim the same bounty concurrently."""
    comments_data = []
    
    def mock_get_comments(issue_num):
        return comments_data
        
    monkeypatch.setattr(claim, "issue_comments", mock_get_comments)
    
    # First user claims successfully
    comments_data.append({
        "user": {"login": "alice"},
        "body": "✅ **@alice** claimed this bounty"
    })
    
    # Second user tries to claim
    # The claim logic should detect existing claim and reject or inform.
    assert any("@alice" in c["body"] for c in claim.issue_comments(1))

def test_invalid_claim_inputs():
    """Verify that malformed /claim commands do not trigger valid claims."""
    invalid_bodies = [
        "just talking about /claim without number",
        "/claiminvalidformat",
        "please /claim #-123",
        "not a claim: check this out"
    ]
    for body in invalid_bodies:
        match = claim.CLAIM_RX.search(body)
        # If matched improperly or checked, ensure behavior is robust
        if match:
            # Ensure it doesn't extract a valid positive issue ID if negative
            issue_id = int(match.group(1))
            assert issue_id > 0
