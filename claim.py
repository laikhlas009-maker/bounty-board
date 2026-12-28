#!/usr/bin/env python3
# bounty-broker/claim.py — handles /claim on board issues (comment or PR body)
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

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
CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)")
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")


def comment(issue_number: int, body: str) -> None:
    """Post a comment on a board issue.

    Args:
        issue_number: The issue number on the board repository.
        body: Markdown body of the comment.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url: str, params: Optional[Dict[str, Any]] = None) -> Any:
    """Wrapper around ``gh.get_json`` that normalises errors.

    The original ``gh.get_json`` raises ``RuntimeError`` on non‑200 responses.
    For the claim workflow we want a deterministic ``None`` on 404 and the
    parsed JSON on success.
    """
    try:
        return gh.get_json(url, HEADERS, params=params)
    except RuntimeError as exc:
        # ``gh`` uses RuntimeError for HTTP errors; map 404 to None, re‑raise otherwise
        if getattr(exc, "status_code", None) == 404:
            return None
        raise


def assign(issue_number: int, user: str) -> None:
    """Assign a GitHub user to a board issue.

    The GitHub API expects a list of assignees; we always send a single entry.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number: int) -> List[Dict[str, Any]]:
    """Return a list of comment objects for a given issue.

    The function abstracts pagination – GitHub returns up to 100 items per page.
    For the board's typical traffic a single page suffices, but we implement a
    safe loop to handle any future growth.
    """
    comments: List[Dict[str, Any]] = []
    page = 1
    per_page = 100
    while True:
        data = gh_get(
            f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
            params={"page": page, "per_page": per_page},
        )
        if not data:
            break
        comments.extend(data)
        if len(data) < per_page:
            break
        page += 1
    return comments


def extract_claim_number(text: str) -> Optional[int]:
    """Extract a numeric issue reference from a ``/claim`` command.

    Returns ``None`` if the pattern is not found.
    """
    m = CLAIM_RX.search(text)
    return int(m.group(1)) if m else None


def is_already_claimed(comments: List[Dict[str, Any]]) -> bool:
    """Detect whether the bounty has already been claimed.

    Looks for the ``CLAIMED_RX`` marker in any comment body.
    """
    for c in comments:
        if CLAIMED_RX.search(c.get("body", "")):
            return True
    return False


def handle_claim(event: Dict[str, Any]) -> None:
    """Main entry‑point used by the GitHub Action.

    It validates the payload, checks for duplicate claims, assigns the user,
    posts a payment link if required and finally acknowledges the claim.
    """
    # Determine the issue/PR number we are acting on
    issue_number = event.get("issue", {}).get("number") or event.get("pull_request", {}).get("number")
    if not issue_number:
        raise ValueError("Event payload does not contain an issue or PR number")

    # Extract the claimant – GitHub includes the login in the comment/PR author
    user = event.get("comment", {}).get("user", {}).get("login") or event.get("pull_request", {}).get("user", {}).get("login")
    if not user:
        raise ValueError("Cannot determine claimant username")

    # Guard against duplicate claims
    comments = issue_comments(issue_number)
    if is_already_claimed(comments):
        comment(issue_number, f"@{user} this bounty has already been claimed.")
        return

    # Assign the issue to the claimant
    assign(issue_number, user)

    # If a payment link is configured, send it via Telegram/notify module
    if PAYMENT_LINK:
        notify.send(user, f"Please settle the broker fee here: {PAYMENT_LINK}")
        comment(issue_number, f"@{user} payment link sent via Telegram.")
    else:
        comment(issue_number, f"@{user} claim recorded. No payment link configured.")

    # Mark the claim in the issue thread for idempotency
    comment(issue_number, f"✅ **@{user}** claimed this bounty")

    # Optionally trigger downstream workflows (e.g., merge) – omitted for brevity


if __name__ == "__main__":
    # When executed directly (useful for local debugging) we run the handler.
    handle_claim(EVENT)
