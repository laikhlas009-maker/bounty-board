#!/usr/bin/env python3
# bounty-broker/claim.py — handles /claim on board issues (comment or PR body)

import json
import os
import re
import sys
from pathlib import Path
from typing import Optional, Tuple

import requests  # exposed for tests (monkeypatch claim.requests)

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
# Helper utilities
# ---------------------------------------------------------------------------

def comment(issue_number: int, body: str) -> None:
    """Post a comment on a board issue.

    Args:
        issue_number: The numeric ID of the board issue.
        body: Markdown body of the comment.
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def assign(issue_number: int, user: str) -> None:
    """Assign a GitHub user to a board issue.

    Args:
        issue_number: Board issue number.
        user: GitHub login (without @).
    """
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number: int):
    """Return a list of comment dicts for a board issue.

    The function is a thin wrapper around ``gh.get_json`` to make it easy to
    monkey‑patch in tests.
    """
    return gh.get_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
    )


def has_been_claimed(comments) -> bool:
    """Detect whether the bounty has already been claimed.

    The board marks a successful claim with a ✅ emoji followed by the claimant
    username.  If such a comment exists we treat the claim as already processed
    – this provides idempotency for retries.
    """
    for c in comments:
        if CLAIMED_RX.search(c.get("body", "")):
            return True
    return False


def extract_claim_target(event: dict) -> Optional[Tuple[int, str]]:
    """Extract the target issue number and the claimant login from the event.

    Supports both comment events (``issue_comment``) and pull‑request events where
    the body may contain a ``/claim`` command.
    """
    # Comment on a board issue
    if event.get("comment"):
        body = event["comment"]["body"]
        match = CLAIM_RX.search(body)
        if match:
            issue_number = int(event["issue"]["number"])
            user = event["comment"]["user"]["login"]
            return issue_number, user

    # PR opened / edited – the command can be in the PR description
    if event.get("pull_request"):
        body = event["pull_request"]["body"] or ""
        match = CLAIM_RX.search(body)
        if match:
            # The PR is expected to target a board issue via a linked source URL
            # e.g. https://github.com/<owner>/<repo>/issues/<num>
            src_match = SOURCE_RX.search(body)
            if src_match:
                # The board issue number is the one the PR is opened against –
                # GitHub provides it under ``pull_request.base.issue_number``
                # for cross‑repo PRs.  Fallback to the number in the event payload.
                issue_number = int(event.get("issue", {}).get("number", 0))
                if not issue_number:
                    # Some events (e.g. ``pull_request_target``) expose the
                    # target issue via ``pull_request.base.ref`` – we cannot rely
                    # on that here, so we abort with a clear message.
                    raise ValueError("Unable to determine target board issue number from PR event")
                user = event["pull_request"]["user"]["login"]
                return issue_number, user
    return None


def calculate_fee(amount: float) -> float:
    """Calculate the 10 % broker fee.

    The fee is rounded to two decimal places (cents) to avoid floating‑point
    representation issues when constructing the payment URL.
    """
    fee = round(amount * 0.10, 2)
    return fee


def process_claim(issue_number: int, claimant: str) -> None:
    """Core claim processing.

    * Verify the bounty has not already been claimed.
    * Retrieve the original bounty issue to obtain the amount.
    * Compute the broker fee.
    * Create a payment request via ``payments.create_payment``.
    * Post a confirmation comment and assign the claimant.
    """
    comments = issue_comments(issue_number)
    if has_been_claimed(comments):
        # Idempotent – nothing to do.
        return

    # Fetch the board issue to read the bounty amount from its body.  The
    # convention used by the board is a line like ``💰 123.45``.  We fall back to
    # ``0`` if parsing fails – the payment step will raise a clear error.
    issue = gh.get_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}",
        HEADERS,
    )
    amount_match = re.search(r"\$?([0-9]+(?:\.[0-9]{1,2})?)", issue.get("body", ""))
    if not amount_match:
        raise ValueError(f"Unable to determine bounty amount for issue #{issue_number}")
    amount = float(amount_match.group(1))

    fee = calculate_fee(amount)
    total_due = round(amount + fee, 2)

    # Initiate payment – ``payments.create_payment`` returns a URL that the
    # claimant can follow.  The function is deliberately thin; the real
    # implementation lives in ``payments.py`` and is mocked in tests.
    payment_url = payments.create_payment(
        claimant=claimant,
        amount=total_due,
        description=f"Bounty #{issue_number} (fee {fee:.2f})",
    )

    # Post acknowledgment comment (idempotent – we only reach this point once).
    comment_body = (
        f"✅ **@{claimant}** claimed this bounty!\n"
        f"\n"
        f"The total amount due (bounty + 10 % broker fee) is **${total_due:.2f}**.\n"
        f"Please complete the payment using the link below:\n"
        f"[Pay now]({payment_url})\n"
    )
    comment(issue_number, comment_body)
    assign(issue_number, claimant)

    # Notify via Telegram if configured – failures are logged but do not abort.
    try:
        notify.send(f"Bounty #{issue_number} claimed by @{claimant}. Payment: {payment_url}")
    except Exception as exc:  # pragma: no cover – defensive
        print(f"[claim] Telegram notification failed: {exc}", file=sys.stderr)


def main() -> None:
    """Entry point used by the GitHub Action.

    The function extracts the claim command from the event payload, validates it
    and forwards to :func:`process_claim`.  All unexpected errors are reported as
    a comment on the issue so the user receives feedback.
    """
    try:
        target = extract_claim_target(EVENT)
        if not target:
            # No claim command – nothing to do.
            return
        issue_number, claimant = target
        process_claim(issue_number, claimant)
    except Exception as exc:  # pragma: no cover – exercised via tests
        # Attempt to leave a helpful comment for the user.
        issue_no = EVENT.get("issue", {}).get("number") or EVENT.get("pull_request", {}).get("number")
        if issue_no:
            error_msg = (
                f"⚠️ **Error processing claim**: {type(exc).__name__}: {exc}\n"
                "Please ensure the command is correct and try again."
            )
            try:
                comment(int(issue_no), error_msg)
            except Exception:
                # If commenting fails we fall back to stdout – the Action log
                # will capture it.
                print(error_msg, file=sys.stderr)
        else:
            print(f"[claim] Unhandled error: {exc}", file=sys.stderr)
        # Re‑raise so the GitHub Action fails, making the problem visible.
        raise


if __name__ == "__main__":
    main()
