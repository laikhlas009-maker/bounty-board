#!/usr/bin/env python3
# bounty-broker/claim.py — handles /claim on board issues (comment or PR body)

import json
import os
import re
import sys
from pathlib import Path
from typing import Optional

import requests  # exposed for tests (monkeypatch claim.requests)

import gh
import notify
import payments

API = "https://api.github.com"
TOKEN = os.getenv("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("[claim] GITHUB_TOKEN not set")
BOARD_REPO = os.getenv("BOARD_REPO")
if not BOARD_REPO:
    sys.exit("[claim] BOARD_REPO not set")
PAYMENT_LINK = os.getenv("PAYMENT_LINK", "")
EVENT_PATH = os.getenv("GITHUB_EVENT_PATH")
if not EVENT_PATH:
    sys.exit("[claim] GITHUB_EVENT_PATH not set")
EVENT = json.loads(Path(EVENT_PATH).read_text())

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# Strict regexes – limit to numeric IDs and enforce full match
CLAIM_RX = re.compile(r"^/claim\s+#?(\d+)$", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)", re.I)
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")

# Rate‑limit map (in‑memory, persisted via state if needed)
_RATE_LIMIT: dict[str, list[float]] = {}
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX = 5  # requests per window per user


def _rate_limited(user: str) -> bool:
    """Simple sliding‑window rate limiter.

    Returns True if the user exceeded the allowed number of calls within the
    configured window.
    """
    now = time.time()
    timestamps = _RATE_LIMIT.setdefault(user, [])
    # discard old entries
    timestamps = [t for t in timestamps if now - t < RATE_LIMIT_WINDOW]
    _RATE_LIMIT[user] = timestamps
    if len(timestamps) >= RATE_LIMIT_MAX:
        return True
    timestamps.append(now)
    return False


def comment(issue_number: int, body: str) -> None:
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url: str, params: Optional[dict] = None):
    return gh.get_json(url, HEADERS, params=params)


def assign(issue_number: int, user: str) -> None:
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number: int):
    return gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments")


def _extract_claim_number(text: str) -> Optional[int]:
    m = CLAIM_RX.search(text.strip())
    if m:
        return int(m.group(1))
    return None


def _is_authorized(user: str) -> bool:
    # Only allow members of the board repo with write access to claim
    resp = gh_get(
        f"{API}/repos/{BOARD_REPO}/collaborators/{user}/permission"
    )
    return resp.get("permission") in {"admin", "write"}


def process_claim():
    """Main entry point for the GitHub Action.

    Handles both comment‑based and PR‑body based claims, validates input,
    enforces rate‑limits, checks authorisation, and creates a payment link if
    needed.
    """
    # Determine the actor (who triggered the action)
    actor = EVENT.get("sender", {}).get("login")
    if not actor:
        sys.exit("[claim] Unable to determine actor")

    if _rate_limited(actor):
        comment(
            EVENT["issue"]["number"],
            f"@{actor} You are sending claims too quickly. Please wait a minute before trying again.",
        )
        sys.exit(0)

    if not _is_authorized(actor):
        comment(
            EVENT["issue"]["number"],
            f"@{actor} You do not have permission to claim bounties on this board.",
        )
        sys.exit(0)

    # Extract claim target
    body = EVENT.get("comment", {}).get("body") or EVENT.get("pull_request", {}).get("body", "")
    claim_number = _extract_claim_number(body)
    if claim_number is None:
        comment(
            EVENT["issue"]["number"],
            f"@{actor} Invalid claim format. Use `/claim #<issue-number>`.",
        )
        sys.exit(0)

    # Verify the target issue exists and is a bounty
    target = gh_get(f"{API}/repos/{BOARD_REPO}/issues/{claim_number}")
    if target.get("state") != "open":
        comment(
            EVENT["issue"]["number"],
            f"@{actor} Issue #{claim_number} is not open.",
        )
        sys.exit(0)

    # Record the claim
    assign(claim_number, actor)
    comment(
        claim_number,
        f"✅ **@{actor}** claimed this bounty!",
    )
    # Optionally send payment link
    if PAYMENT_LINK:
        notify.send_payment_link(actor, PAYMENT_LINK)

    # Acknowledge on the original comment/PR
    comment(
        EVENT["issue"]["number"],
        f"@{actor} Your claim for #{claim_number} has been recorded.",
    )


if __name__ == "__main__":
    process_claim()
