import json
import os
from pathlib import Path
from unittest import mock

import pytest

# Import the function under test
from claim import handle_claim, comment, assign, parse_claim_command

# Helper to create a minimal webhook payload
def make_payload(body: str, user: str = "alice"):
    return {
        "comment": {"body": body},
        "sender": {"login": user},
    }

# Mock gh module functions used inside claim.py
@pytest.fixture(autouse=True)
def mock_gh(monkeypatch):
    class DummyResponse(dict):
        pass

    def fake_get_json(url, headers, params=None):
        # Simulate a successful issue fetch for any numeric ID
        if "issues" in url:
            return {"number": int(url.rstrip("/").split("/")[-1]), "title": "Dummy"}
        raise RuntimeError("Unexpected GET URL: " + url)

    posted = []
    def fake_post_json(url, headers, json_body):
        posted.append((url, json_body))
        return {"status": "ok"}

    monkeypatch.setattr("gh.get_json", fake_get_json)
    monkeypatch.setattr("gh.post_json", fake_post_json)
    yield posted

def test_handle_claim_success(mock_gh):
    payload = make_payload("/claim 99", "bob")
    result = handle_claim(payload)
    assert result["status"] == "claimed"
    assert result["issue"] == 99
    assert result["user"] == "bob"
    # Verify that assign and comment were called (two POSTs)
    assert len(mock_gh) == 2
    assign_url, assign_body = mock_gh[0]
    comment_url, comment_body = mock_gh[1]
    assert "assignees" in assign_body
    assert assign_body["assignees"] == ["bob"]
    assert "✅ **@bob**" in comment_body["body"]

def test_handle_claim_no_command(mock_gh):
    payload = make_payload("no command here")
    result = handle_claim(payload)
    assert result["status"] == "ignored"
    assert len(mock_gh) == 0

def test_parse_claim_edge_cases():
    # Directly test the parser for robustness
    assert parse_claim_command("/claim   #   123") is None  # spaces between # and number not allowed
    assert parse_claim_command("/claim #001") == 1
