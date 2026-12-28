import json
from pathlib import Path
from unittest import mock

import pytest

import claim

# Helper to build a minimal GitHub event payload
def make_event(issue_number=42, user="alice"):
    return {
        "issue": {"number": issue_number},
        "comment": {"user": {"login": user}, "body": "/claim"},
    }

@pytest.fixture(autouse=True)
def patch_env(monkeypatch, tmp_path):
    monkeypatch.setenv("GITHUB_TOKEN", "test-token")
    monkeypatch.setenv("BOARD_REPO", "org/repo")
    monkeypatch.setenv("GITHUB_EVENT_PATH", str(tmp_path / "event.json"))
    # write a dummy event file – will be overwritten by each test if needed
    Path(monkeypatch.getenv("GITHUB_EVENT_PATH")).write_text(json.dumps({}))
    yield

def test_extract_claim_number():
    assert claim.extract_claim_number("/claim #123") == 123
    assert claim.extract_claim_number("please /claim 456 now") == 456
    assert claim.extract_claim_number("no command") is None

def test_is_already_claimed_false():
    comments = [{"body": "some comment"}, {"body": "another"}]
    assert not claim.is_already_claimed(comments)

def test_is_already_claimed_true():
    comments = [{"body": "✅ **@bob** claimed this bounty"}]
    assert claim.is_already_claimed(comments)

def test_handle_claim_assigns_and_comments(monkeypatch):
    event = make_event()
    # write event to the path expected by claim.py
    Path(monkeypatch.getenv("GITHUB_EVENT_PATH")).write_text(json.dumps(event))

    # Mock external calls
    mock_post = mock.Mock()
    mock_get = mock.Mock(return_value=[])
    monkeypatch.setattr(claim, "gh", mock.Mock(post_json=mock_post, get_json=mock_get))
    monkeypatch.setattr(claim, "notify", mock.Mock(send=mock.Mock()))

    claim.handle_claim(event)

    # Verify assign called once with correct args
    assign_call = mock_post.call_args_list[0]
    assert "assignees" in assign_call[0][2]
    assert assign_call[0][2]["assignees"] == ["alice"]

    # Verify two comment calls: payment notice (none) and claim marker
    assert mock_post.call_count == 3  # assign + two comments
    comment_calls = [c for c in mock_post.call_args_list if "comments" in c[0][0]]
    assert len(comment_calls) == 2
    assert "claimed this bounty" in comment_calls[1][0][2]["body"]

def test_handle_claim_duplicate(monkeypatch):
    event = make_event()
    Path(monkeypatch.getenv("GITHUB_EVENT_PATH")).write_text(json.dumps(event))

    # Simulate an existing claim marker in comments
    existing_comments = [{"body": "✅ **@bob** claimed this bounty"}]
    mock_post = mock.Mock()
    mock_get = mock.Mock(return_value=existing_comments)
    monkeypatch.setattr(claim, "gh", mock.Mock(post_json=mock_post, get_json=mock_get))
    monkeypatch.setattr(claim, "notify", mock.Mock())

    claim.handle_claim(event)

    # Should only post a duplicate warning comment, no assign
    assert mock_post.call_count == 1
    args = mock_post.call_args[0]
    assert "already been claimed" in args[2]["body"]
