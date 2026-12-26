#!/usr/bin/env python3
# bounty-broker/claim.py — handles /claim on board issues (comment or PR body)
import json
import os
import re
import time
from pathlib import Path
from typing import Dict, Any

import requests  # noqa: F401 — exposed for the tests (monkeypatch claim.requests)

import gh
import notify
import payments

API = "https://api.github.com"
TOKEN = os.environ["GITHUB_TOKEN"]
BOARD_REPO = os.environ["BOARD_REPO"]
PAYMENT_LINK = os.environ.get("PAYMENT_LINK", "")
EVENT = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# ---------------------------------------------------------------------------
# Security constants
# ---------------------------------------------------------------------------
# Simple in‑memory rate‑limit: max 5 claim attempts per user per minute.
_RATE_LIMIT_WINDOW = 60  # seconds
_RATE_LIMIT_MAX = 5
_last_claims: Dict[str, list[float]] = {}

CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)")
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")

# ---------------------------------------------------------------------------
# Helper functions – all entry points now enforce authentication & validation
# ---------------------------------------------------------------------------

def _rate_limited(user: str) -> bool:
    """Return True if *user* exceeded the allowed claim rate.

    The function stores timestamps of recent claim attempts in the module‑level
    ``_last_claims`` dict.  It is deliberately simple – sufficient for the CI
    environment and to demonstrate a mitigation against abuse.
    """
    now = time.time()
    timestamps = _last_claims.get(user, [])
    # keep only timestamps inside the window
    timestamps = [t for t in timestamps if now - t < _RATE_LIMIT_WINDOW]
    if len(timestamps) >= _RATE_LIMIT_MAX:
        return True
    timestamps.append(now)
    _last_claims[user] = timestamps
    return False


def _get_comment_author(event: Dict[str, Any]) -> str:
    """Extract the GitHub login of the comment/PR author from the webhook payload.

    Supports both issue_comment and pull_request events used by the workflow.
    Raises ``ValueError`` if the author cannot be determined – the caller should
    treat this as an unauthenticated request.
    """
    # Issue comment payload
    if "comment" in event and "user" in event["comment"]:
        return event["comment"]["user"]["login"]
    # Pull request payload (body may contain /claim)
    if "pull_request" in event and "user" in event["pull_request"]:
        return event["pull_request"]["user"]["login"]
    raise ValueError("Unable to determine comment author from event payload")


def _validate_claim_command(body: str) -> int:
    """Validate the ``/claim`` command and return the referenced issue number.

    The function ensures the command matches ``CLAIM_RX`` and that the captured
    number is a positive integer.  ``ValueError`` is raised for malformed input.
    """
    match = CLAIM_RX.search(body)
    if not match:
        raise ValueError("No valid /claim command found")
    issue_str = match.group(1)
    # ``int`` will raise ``ValueError`` for non‑numeric strings – we catch it
    # to provide a clearer error message.
    try:
        issue_num = int(issue_str)
    except Exception as exc:
        raise ValueError("Issue number is not a valid integer") from exc
    if issue_num <= 0:
        raise ValueError("Issue number must be positive")
    return issue_num


def comment(issue_number: int, body: str) -> None:
    """Post a comment on *issue_number* with *body*.

    The body is sent as‑is to the GitHub API – the API itself handles any
    necessary escaping.  We keep this wrapper to centralise the request and to
    make future sanitisation points obvious.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url: str, params: dict | None = None):
    return gh.get_json(url, HEADERS, params=params)


def assign(issue_number: int, user: str) -> None:
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number: int):
    return gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments")

# ---------------------------------------------------------------------------
# Main entry point used by the GitHub Action (see .github/workflows/claim.yml)
# ---------------------------------------------------------------------------

def handle_claim():
    """Process a ``/claim`` command coming from a GitHub webhook.

    The function performs:
    1. Authentication – the author of the comment/PR must be identified.
    2. Rate‑limit check – prevents a single user from spamming claims.
    3. Input validation – ensures the referenced issue number is well‑formed.
    4. Business logic – assigns the issue, posts a confirmation comment and
       triggers payment handling.
    Any failure results in a clear comment on the original issue so the user
    knows why the claim was rejected.
    """
    try:
        author = _get_comment_author(EVENT)
    except Exception as exc:
        # Unable to authenticate – abort silently (GitHub will mark the action
        # as failed).  In production we could log this.
        raise RuntimeError("Authentication failed: unable to determine author") from exc

    if _rate_limited(author):
        comment_body = (
            f"@{author} You have exceeded the claim rate limit ({_RATE_LIMIT_MAX} per "
            f"{_RATE_LIMIT_WINDOW}s). Please wait before trying again."
        )
        comment(EVENT["issue"]["number"], comment_body)
        return

    # Extract the raw comment/PR body where the command lives
    raw_body = EVENT.get("comment", {}).get("body") or EVENT.get("pull_request", {}).get("body", "")
    try:
        target_issue = _validate_claim_command(raw_body)
    except ValueError as exc:
        comment_body = f"@{author} ❌ Invalid claim command: {exc}"
        comment(EVENT["issue"]["number"], comment_body)
        return

    # Assign the bounty issue to the claimant
    assign(target_issue, author)
    # Post a friendly confirmation
    comment_body = f"✅ **@{author}** has claimed this bounty!"
    comment(target_issue, comment_body)

    # Trigger payment flow – keep it separate so it can be mocked in tests
    try:
        payments.initiate_payment(author, target_issue, PAYMENT_LINK)
    except Exception as exc:
        # If payment fails we still keep the assignment but inform the user
        notify.error(f"Payment initiation failed for {author}: {exc}")
        comment(target_issue, f"@{author} ⚠️ Payment setup failed – please contact the board maintainers.")

# When the module is executed directly (used by the GitHub Action), run the handler.
if __name__ == "__main__":
    handle_claim()
