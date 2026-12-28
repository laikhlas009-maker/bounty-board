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

# Regex patterns used throughout the module
CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)")
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")

# ---------------------------------------------------------------------------
# Helper functions for GitHub API interactions
# ---------------------------------------------------------------------------

def comment(issue_number: int, body: str) -> None:
    """Post a comment on the given issue.

    Parameters
    ----------
    issue_number:
        The number of the issue on the board.
    body:
        Markdown body of the comment.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url: str, params: dict | None = None):
    """Wrapper around :func:`gh.get_json` that always uses the board token.
    """
    return gh.get_json(url, HEADERS, params=params)


def assign(issue_number: int, user: str) -> None:
    """Assign the given GitHub user to the issue.

    The function is idempotent – GitHub will simply ignore duplicate
    assignments.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number: int):
    """Return a list of comment objects for the issue.

    The GitHub API paginates comments; for the purposes of the bounty board
    we only need the first page (max 100 comments) which is sufficient for
    the small number of comments a bounty issue typically receives.
    """
    return gh_get(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        params={"per_page": 100},
    )

# ---------------------------------------------------------------------------
# Core claim handling logic
# ---------------------------------------------------------------------------

def _extract_claim(issue_body: str):
    """Return the claimed issue number if the body contains a /claim.

    The function is tolerant to leading/trailing whitespace and accepts an
    optional leading ``#``.
    """
    match = CLAIM_RX.search(issue_body)
    if match:
        return int(match.group(1))
    return None


def _already_claimed(issue_number: int) -> bool:
    """Return ``True`` if the issue already has a claim comment.

    The function scans the comment bodies for the ``CLAIMED_RX`` pattern.
    """
    for comment in issue_comments(issue_number):
        if CLAIMED_RX.search(comment["body"]):
            return True
    return False


def _post_claim_comment(issue_number: int, claimer: str) -> None:
    """Post the standard claim confirmation comment.

    The comment follows the format used by the original project so that
    downstream tooling (e.g. the payment system) can reliably parse it.
    """
    body = f"✅ **@{claimer}** claimed this bounty"
    comment(issue_number, body)


def _trigger_payment(issue_number: int, claimer: str) -> None:
    """Trigger the payment flow.

    The payment module is responsible for creating a payment link and
    notifying the claimer.  The function is intentionally thin so that the
    tests can monkey‑patch :mod:`payments` without side effects.
    """
    payments.claim(issue_number, claimer)


def handle_claim(event: dict | None = None) -> None:
    """Entry point for the GitHub Action.

    The function inspects the event payload for a ``/claim`` command in
    either a comment or a pull‑request body.  If a valid claim is found and
    the issue has not already been claimed, the claimer is assigned to the
    issue, a confirmation comment is posted, and the payment flow is
    triggered.

    Parameters
    ----------
    event:
        The event payload.  If ``None`` the global :data:`EVENT` is used.
    """
    if event is None:
        event = EVENT

    # Determine the source of the claim command
    body = None
    claimer = None
    issue_number = None

    if "comment" in event:
        body = event["comment"]["body"]
        claimer = event["comment"]["user"]["login"]
    elif "pull_request" in event:
        body = event["pull_request"]["body"] or ""
        claimer = event["pull_request"]["user"]["login"]
    else:
        # Unsupported event type – nothing to do
        return

    issue_number = _extract_claim(body)
    if not issue_number:
        return

    # Idempotency: if already claimed, do nothing
    if _already_claimed(issue_number):
        return

    # Assign the claimer and post the confirmation comment
    assign(issue_number, claimer)
    _post_claim_comment(issue_number, claimer)
    _trigger_payment(issue_number, claimer)

# ---------------------------------------------------------------------------
# If this file is executed directly (e.g. for debugging), run the handler.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    handle_claim()
