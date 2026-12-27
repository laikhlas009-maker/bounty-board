#!/usr/bin/env python3
# bounty-broker/claim.py — handles /claim on board issues (comment or PR body)

import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests  # exposed for tests (monkeypatch claim.requests)

import gh
import notify
import payments

API = "https://api.github.com"

# ---- Environment validation -------------------------------------------------
def _require_env(var_name: str) -> str:
    """Return the value of an environment variable or exit with a clear error.
    This prevents accidental None/empty values being used for authentication.
    """
    value = os.getenv(var_name)
    if not value:
        sys.stderr.write(f"[claim] Missing required environment variable: {var_name}\n")
        sys.exit(1)
    return value

TOKEN = _require_env("GITHUB_TOKEN")
BOARD_REPO = _require_env("BOARD_REPO")
PAYMENT_LINK = os.getenv("PAYMENT_LINK", "")
EVENT_PATH = _require_env("GITHUB_EVENT_PATH")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# ---- Regex patterns ----------------------------------------------------------
CLAIM_RX = re.compile(r"/claim\s+#?(\d+)", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)")
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")

# ---- Helper functions --------------------------------------------------------

def _load_event() -> Dict[str, Any]:
    """Load the GitHub event JSON safely, raising a clear error on failure."""
    try:
        return json.loads(Path(EVENT_PATH).read_text())
    except Exception as exc:
        sys.stderr.write(f"[claim] Failed to read GITHUB_EVENT_PATH: {exc}\n")
        sys.exit(1)

EVENT = _load_event()

def _safe_int(value: str) -> Optional[int]:
    """Convert a string to int, returning None if not a valid positive integer."""
    if value.isdigit():
        return int(value)
    return None

def _sanitize_body(body: str) -> str:
    """Very light sanitisation for comment bodies.
    Currently we strip control characters that could break markdown rendering.
    """
    return "".join(ch for ch in body if ch.isprintable())

# ---- GitHub interaction wrappers --------------------------------------------

def comment(issue_number: int, body: str) -> None:
    """Post a comment on a board issue.
    Uses a short timeout and sanitises the body to avoid injection of control
    sequences.
    """
    safe_body = _sanitize_body(body)
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": safe_body},
        timeout=10,
    )


def gh_get(url: str, params: Optional[Dict[str, Any]] = None) -> Any:
    """Wrapper around gh.get_json with a timeout.
    This prevents hanging requests in CI.
    """
    return gh.get_json(url, HEADERS, params=params, timeout=10)


def assign(issue_number: int, user: str) -> None:
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
        timeout=10,
    )


def issue_comments(issue_number: int) -> List[Dict[str, Any]]:
    return gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments")

# ---- Core claim handling -----------------------------------------------------

def extract_claim_number(text: str) -> Optional[int]:
    """Extract a claim issue number from a comment or PR body.
    Returns None if no valid pattern is found.
    """
    match = CLAIM_RX.search(text)
    if match:
        return _safe_int(match.group(1))
    return None

def process_claim():
    """Main entry point for the GitHub Action.
    Validates the incoming event, ensures the comment contains a proper /claim
    reference, and assigns the issue to the claimant after payment verification.
    """
    # Basic validation of expected fields
    comment_body = EVENT.get("comment", {}).get("body", "")
    if not comment_body:
        sys.stderr.write("[claim] No comment body found in event.\n")
        sys.exit(1)

    claim_issue = extract_claim_number(comment_body)
    if claim_issue is None:
        sys.stderr.write("[claim] No valid /claim reference found.\n")
        sys.exit(1)

    # Verify payment (placeholder – real logic lives in payments module)
    if not payments.is_paid(claim_issue):
        comment(claim_issue, "⚠️ Payment not received yet. Please settle the broker fee.")
        sys.exit(0)

    # Assign the bounty issue to the commenter
    user = EVENT.get("comment", {}).get("user", {}).get("login")
    if not user:
        sys.stderr.write("[claim] Unable to determine commenting user.\n")
        sys.exit(1)

    assign(claim_issue, user)
    comment(claim_issue, f"✅ **@{user}** has claimed this bounty!")

if __name__ == "__main__":
    process_claim()
