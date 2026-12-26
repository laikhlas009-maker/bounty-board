import builtins
import json
from unittest import mock

import claim

# Helper to build a minimal GitHub event payload
def make_event(user, body, issue_number=1):
    return {
        "comment": {
            "user": {"login": user},
            "body": body,
        },
        "issue": {"number": issue_number},
    }

# Mock response for open PRs
def mock_prs(pr_list):
    def _mock_get(url, headers, params=None):
        # Only intercept the pulls endpoint
        if "/pulls" in url:
            return pr_list
        raise AssertionError(f"Unexpected URL in mock: {url}")
    return _mock_get

@mock.patch.object(claim, "gh_get")
def test_validate_claim_success(mock_gh_get):
    # PR that references issue #42 and is not a draft
    pr = {
        "title": "Fix #42",
        "body": "Implements the feature",
        "user": {"login": "alice"},
        "draft": False,
    }
    mock_gh_get.side_effect = mock_prs([pr])

    event = make_event("alice", "https://github.com/example/repo/issues/42")
    assert claim.validate_claim(event) is True

@mock.patch.object(claim, "gh_get")
def test_validate_claim_no_pr(mock_gh_get):
    mock_gh_get.side_effect = mock_prs([])
    event = make_event("bob", "https://github.com/example/repo/issues/99")
    assert claim.validate_claim(event) is False

@mock.patch.object(claim, "gh_get")
def test_validate_claim_wrong_author(mock_gh_get):
    pr = {
        "title": "Fix #10",
        "body": "",
        "user": {"login": "charlie"},
        "draft": False,
    }
    mock_gh_get.side_effect = mock_prs([pr])
    event = make_event("dave", "https://github.com/example/repo/issues/10")
    assert claim.validate_claim(event) is False

@mock.patch.object(claim, "gh_get")
def test_validate_claim_draft_pr(mock_gh_get):
    pr = {
        "title": "Fix #5",
        "body": "",
        "user": {"login": "eve"},
        "draft": True,
    }
    mock_gh_get.side_effect = mock_prs([pr])
    event = make_event("eve", "https://github.com/example/repo/issues/5")
    assert claim.validate_claim(event) is False
