#!/usr/bin/env python3
# bounty-broker/claim.py — gère /claim sur les issues du board (commentaire ou corps de PR)
import json
import os
import re
from pathlib import Path

import requests  # noqa: F401 — exposé pour les tests (monkeypatch claim.requests)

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
CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)")
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")

# ---------------------------------------------------------------------------
# Public helper: parse a /claim command from a comment or PR body.
# Returns the integer issue number if a valid command is found, otherwise None.
# ---------------------------------------------------------------------------

def parse_claim_command(text: str) -> int | None:
    """Extract the issue number from a ``/claim`` command.

    The function is tolerant to whitespace, optional leading ``#`` and case.
    It returns ``None`` when the pattern is not present or the extracted number
    is not a positive integer.

    Examples
    --------
    >>> parse_claim_command('/claim 123')
    123
    >>> parse_claim_command('Please /claim #456 now')
    456
    >>> parse_claim_command('no command here') is None
    True
    """
    if not isinstance(text, str):
        return None
    match = CLAIM_RX.search(text)
    if not match:
        return None
    try:
        number = int(match.group(1))
        return number if number > 0 else None
    except ValueError:
        return None


def comment(issue_number, body):
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url, params=None):
    return gh.get_json(url, HEADERS, params=params)


def assign(issue_number, user):
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number):
    return gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments")

# ---------------------------------------------------------------------------
# Core claim handling – this is a thin wrapper around the new parser.
# ---------------------------------------------------------------------------

def handle_claim(event_payload: dict) -> dict:
    """Process a GitHub webhook payload for a claim.

    Returns a dict with ``status`` and optional ``message`` for the caller.
    """
    # Extract the comment body – the payload shape differs for issue_comment
    # and pull_request_review_comment events.
    body = (
        event_payload.get("comment", {}).get("body")
        or event_payload.get("pull_request", {}).get("body")
        or ""
    )
    issue_number = parse_claim_command(body)
    if issue_number is None:
        return {"status": "ignored", "message": "No valid /claim command found"}

    # Basic validation: the issue must exist on the board repo.
    try:
        issue = gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}")
    except Exception as exc:
        return {"status": "error", "message": f"Failed to fetch issue: {exc}"}

    # Assign the claimant (the GitHub login is in the payload).
    user = event_payload.get("sender", {}).get("login")
    if not user:
        return {"status": "error", "message": "Unable to determine claimant"}
    assign(issue_number, user)

    # Post a confirmation comment.
    comment_body = f"✅ **@{user}** a réclamé cette prime (claimed this bounty)"
    comment(issue_number, comment_body)
    return {"status": "claimed", "issue": issue_number, "user": user}
