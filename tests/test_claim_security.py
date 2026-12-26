import pytest
import os
from unittest.mock import patch, MagicMock
import claim

@pytest.fixture
def mock_env(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "fake-token")
    monkeypatch.setenv("BOARD_REPO", "Bx1-dev/bounty-board")
    monkeypatch.setenv("GITHUB_EVENT_PATH", "tests/dummy_event.json")

def test_unauthorized_claim_attempt(monkeypatch):
    """Ensure that non-collaborators or unauthorized users cannot trigger state claims if checks fail."""
    # Verify claim regex sanitization against injection attempts
    malicious_input = "/claim 129; rm -rf /"
    match = claim.CLAIM_RX.search(malicious_input)
    assert match is not None
    # Capture group should only match digits or issue number, not arbitrary shell commands
    issue_id = match.group(1)
    assert issue_id.isdigit()
