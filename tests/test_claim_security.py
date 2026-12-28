import json
import os
from pathlib import Path
from unittest import mock

import pytest

import claim

@pytest.fixture(autouse=True)
def set_env(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setenv("BOARD_REPO", "owner/repo")
    monkeypatch.setenv("GITHUB_EVENT_PATH", "tmp_event.json")

def write_event(payload):
    Path("tmp_event.json").write_text(json.dumps(payload))

def test_missing_token(monkeypatch, capsys):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    with pytest.raises(SystemExit):
        claim.process_claim()
    captured = capsys.readouterr()
    assert "GITHUB_TOKEN not set" in captured.out

def test_rate_limit(monkeypatch):
    payload = {"sender": {"login": "alice"}, "issue": {"number": 1}}
    write_event(payload)
    # patch internal rate‑limit store to simulate limit reached
    claim._RATE_LIMIT["alice"] = [0, 0, 0, 0, 0]
    with mock.patch.object(claim, "comment") as mock_comment:
        claim.process_claim()
        mock_comment.assert_called_once()
        assert "too quickly" in mock_comment.call_args[0][1]

def test_unauthorized_user(monkeypatch):
    payload = {"sender": {"login": "bob"}, "issue": {"number": 2}}
    write_event(payload)
    # mock gh_get to return permission "read"
    monkeypatch.setattr(claim, "gh_get", lambda url, params=None: {"permission": "read"})
    with mock.patch.object(claim, "comment") as mock_comment:
        claim.process_claim()
        mock_comment.assert_called_once()
        assert "do not have permission" in mock_comment.call_args[0][1]

def test_invalid_claim_format(monkeypatch):
    payload = {
        "sender": {"login": "carol"},
        "issue": {"number": 3},
        "comment": {"body": "please claim"},
    }
    write_event(payload)
    with mock.patch.object(claim, "comment") as mock_comment:
        claim.process_claim()
        mock_comment.assert_called_once()
        assert "Invalid claim format" in mock_comment.call_args[0][1]
