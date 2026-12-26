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
# Helper functions for GitHub interactions
# ---------------------------------------------------------------------------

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
# Claim validation logic
# ---------------------------------------------------------------------------

def _extract_source(event_body: str):
    """Extract a source repo/issue reference from a comment or PR body.

    Returns a tuple (repo_full_name, issue_number) or (None, None) if not found.
    """
    match = SOURCE_RX.search(event_body)
    if match:
        return match.group(1), int(match.group(2))
    return None, None


def _user_open_prs(repo_full_name: str, username: str):
    """Return a list of open PRs authored by *username* in *repo_full_name*.
    Each item is the raw JSON dict from the GitHub API.
    """
    url = f"{API}/repos/{repo_full_name}/pulls"
    params = {"state": "open", "per_page": 100, "author": username}
    # GitHub API does not support an 'author' filter on pulls, so we fetch all
    # open PRs and filter client‑side for determinism.
    prs = gh_get(url, params=params)
    return [pr for pr in prs if pr.get("user", {}).get("login", "").lower() == username.lower()]


def _pr_links_issue(pr: dict, target_issue_number: int) -> bool:
    """Check whether the PR description or title references the target issue.
    Accepts patterns like "#123", "Fix #123", "Closes #123" etc.
    """
    text = f"{pr.get('title', '')}\n{pr.get('body', '')}".lower()
    # Simple regex to capture issue numbers preceded by #
    for m in re.finditer(r"#(\d+)", text):
        if int(m.group(1)) == target_issue_number:
            return True
    return False


def validate_claim(event: dict) -> bool:
    """Validate a `/claim` event.

    The validation steps are:
    1. Extract the source repository and issue number from the comment/PR body.
    2. Ensure the commenter/PR author has at least one *open* PR in that repo.
    3. The PR must reference the bounty issue number.
    4. The PR must not be a draft.

    Returns ``True`` if all checks pass, otherwise ``False``.
    """
    # Determine the user who issued the claim
    user = event.get("comment", {}).get("user", {}).get("login") or \
           event.get("pull_request", {}).get("user", {}).get("login")
    if not user:
        return False

    # Extract source reference from the comment or PR body
    body = event.get("comment", {}).get("body", "") or \
           event.get("pull_request", {}).get("body", "")
    repo_full, src_issue = _extract_source(body)
    if not repo_full or not src_issue:
        return False

    # Fetch open PRs by the user in the source repo
    prs = _user_open_prs(repo_full, user)
    if not prs:
        return False

    # Find a PR that links to the bounty issue and is not a draft
    for pr in prs:
        if pr.get("draft"):
            continue
        if _pr_links_issue(pr, src_issue):
            return True
    return False

# ---------------------------------------------------------------------------
# Main entry point used by the GitHub Action workflow
# ---------------------------------------------------------------------------

def main():
    # The GitHub Action passes the event payload via GITHUB_EVENT_PATH.
    # We reuse the already‑loaded EVENT constant.
    if not validate_claim(EVENT):
        comment_number = EVENT.get("issue", {}).get("number") or EVENT.get("pull_request", {}).get("number")
        comment(comment_number, "❌ Claim validation failed – ensure you have an open PR in the source repository that references this bounty issue and is not a draft.")
        return

    # If validation passes, proceed with the existing claim workflow (assign, etc.)
    issue_number = EVENT.get("issue", {}).get("number")
    user = EVENT.get("comment", {}).get("user", {}).get("login")
    assign(issue_number, user)
    comment(issue_number, f"✅ **@{user}** a réclamé cette prime / claimed this bounty")
    # Broker fee handling would be invoked here (payments module)

if __name__ == "__main__":
    main()
