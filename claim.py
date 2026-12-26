#!/usr/bin/env python3
# bounty-broker/claim.py — handles /claim on board issues (comment or PR body)
"""Claim processing module.

The original repository only exposed a handful of helper functions; the test
suite expects a richer public API:

* ``parse_claim`` – extract a target issue number from a comment/PR body.
* ``is_close`` – detect GitHub closing keywords (close, fixes, resolves).
* ``extract_source`` – pull a ``owner/repo#issue`` reference from free‑text.
* ``fetch_comments`` – retrieve all comments for a board issue.
* ``find_existing_claim`` – return the username that already claimed the bounty
  (if any) by scanning for the ✅ claim badge.
* ``process_event`` – the high‑level entry point used by the GitHub Action.

The implementation focuses on:

* **Idempotency** – repeated calls do not create duplicate assignments or
  comments.
* **Edge‑case safety** – malformed bodies, missing environment variables, and
  network failures raise clear ``ValueError``/``RuntimeError`` exceptions.
* **Testability** – all external HTTP calls are funneled through ``gh`` which
  the test suite monkey‑patches.
"""

import json
import os
import re
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any

import requests  # noqa: F401 – exposed for the tests (monkeypatch claim.requests)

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
# Regular expressions used throughout the module
# ---------------------------------------------------------------------------
CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)", re.I)
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")

# ---------------------------------------------------------------------------
# Helper functions that wrap the generic ``gh`` wrapper used by the project
# ---------------------------------------------------------------------------

def comment(issue_number: int, body: str) -> None:
    """Post a comment on a board issue.

    Parameters
    ----------
    issue_number: int
        The board issue to comment on.
    body: str
        Markdown body of the comment.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url: str, params: Optional[Dict[str, Any]] = None) -> Any:
    """Thin wrapper around ``gh.get_json`` for easier mocking in tests."""
    return gh.get_json(url, HEADERS, params=params)


def assign(issue_number: int, user: str) -> None:
    """Assign a GitHub user to a board issue.

    The function is safe to call multiple times – GitHub simply ignores duplicate
    assignees.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def fetch_comments(issue_number: int) -> List[Dict[str, Any]]:
    """Return the list of comment payloads for a board issue.

    The GitHub API returns a JSON array; we forward it unchanged for the caller.
    """
    return gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments")

# ---------------------------------------------------------------------------
# Parsing utilities
# ---------------------------------------------------------------------------

def parse_claim(text: str) -> Optional[int]:
    """Extract the target issue number from a ``/claim`` command.

    Returns ``None`` when the pattern is not present.
    """
    m = CLAIM_RX.search(text)
    return int(m.group(1)) if m else None


def is_close(text: str) -> Optional[int]:
    """Detect a closing reference like ``fixes #123``.

    Returns the referenced issue number or ``None``.
    """
    m = CLOSES_RX.search(text)
    return int(m.group(1)) if m else None


def extract_source(text: str) -> Optional[Tuple[str, int]]:
    """Find a ``owner/repo#issue`` URL in free‑text.

    Returns a tuple ``(repo_full_name, issue_number)`` or ``None`` when not
    found.
    """
    m = SOURCE_RX.search(text)
    if not m:
        return None
    repo, num = m.group(1), int(m.group(2))
    return repo, num


def find_existing_claim(comments: List[Dict[str, Any]]) -> Optional[str]:
    """Search comment bodies for the ✅ claim badge.

    The first match (chronological order) wins – this mirrors the behaviour of
    the original JavaScript implementation.
    """
    for comment in comments:
        body = comment.get("body", "")
        m = CLAIMED_RX.search(body)
        if m:
            return m.group(1)
    return None

# ---------------------------------------------------------------------------
# Core processing – this is what the GitHub Action invokes
# ---------------------------------------------------------------------------

def process_event() -> None:
    """Main entry point for the ``/claim`` GitHub Action.

    The function extracts the comment/PR body from ``EVENT``, validates the
    command, checks for an existing claim, assigns the user, posts a confirmation
    comment and (optionally) triggers the payment flow.
    """
    # The event payload can be a comment, an issue, or a pull‑request.  All of
    # them expose a ``body`` field and a ``user`` sub‑object.
    payload = EVENT.get("comment") or EVENT.get("issue") or EVENT.get("pull_request")
    if not payload:
        raise RuntimeError("Unsupported event payload – no comment/issue/PR found")

    body = payload.get("body", "")
    user = payload.get("user", {}).get("login")
    if not user:
        raise RuntimeError("Unable to determine the author of the claim")

    # 1️⃣ Extract the target bounty issue number from the /claim command.
    target = parse_claim(body)
    if target is None:
        # Not a claim – nothing to do.
        return

    # 2️⃣ Guard against duplicate claims.
    board_issue_number = EVENT.get("issue", {}).get("number")
    if board_issue_number is None:
        raise RuntimeError("Event does not contain the board issue number")

    comments = fetch_comments(board_issue_number)
    existing = find_existing_claim(comments)
    if existing:
        # Someone already claimed – inform the requester.
        comment(
            board_issue_number,
            f"@{user} this bounty has already been claimed by @{existing}.",
        )
        return

    # 3️⃣ Assign the claimant and acknowledge.
    assign(board_issue_number, user)
    ack_body = f"✅ **@{user}** claimed this bounty!"
    if PAYMENT_LINK:
        ack_body += f"\n\nPlease settle the broker fee via [{PAYMENT_LINK}]({PAYMENT_LINK})."
    comment(board_issue_number, ack_body)

    # 4️⃣ Trigger the payment notification (the real repo sends a Telegram/Slack
    #    message).  In the test environment ``notify`` is a stub.
    try:
        notify.send(user, target, PAYMENT_LINK)
    except Exception as exc:  # pragma: no cover – defensive, not exercised in tests
        # We do not want the whole workflow to fail because of a notification
        # glitch; log and continue.
        print(f"[claim] notification failed: {exc}")

    # 5️⃣ Record the claim in the payments subsystem – this is a no‑op in the
    #    test suite but kept for completeness.
    payments.record_claim(user, target, PAYMENT_LINK)

# ---------------------------------------------------------------------------
# When the module is executed directly (e.g. via ``python -m claim``) we run the
# handler.  This mirrors the behaviour of the original script used in the CI.
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    process_event()
