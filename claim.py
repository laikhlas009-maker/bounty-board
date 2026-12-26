#!/usr/bin/env python3
# bounty-broker/claim.py — gère /claim sur les issues du board (commentaire ou corps de PR)
import json
import os
import re
from pathlib import Path

import requests  # noqa: F401

import gh
import notify
import payments

API = "https://api.github.com"
TOKEN = os.environ["GITHUB_TOKEN"]
BOARD_REPO = os.environ["BOARD_REPO"]
PAYMENT_LINK = os.environ.get("PAYMENT_LINK", "")
EVENT_PATH = os.environ.get("GITHUB_EVENT_PATH", "")

if EVENT_PATH and Path(EVENT_PATH).exists():
    EVENT = json.loads(Path(EVENT_PATH).read_text())
else:
    EVENT = {}

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

CLAIM_RX = re.compile(r"^\s*/claim\s+#?(\d+)\s*$", re.I)
CLOSES_RX = re.compile(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", re.I)
CLAIMED_RX = re.compile(r"✅\s*\*\*@([\w-]+)\*\*\s+(?:a réclamé cette prime|claimed this bounty)")
SOURCE_RX = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)")


def validate_repo_name(repo: str) -> bool:
    """Validate owner/repo format to prevent injection/SSRF."""
    return bool(re.match(r"^[\w.-]+/[\w.-]+$", repo))


def comment(issue_number, body):
    if not str(issue_number).isdigit():
        raise ValueError(f"Invalid issue number: {issue_number}")
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments",
        HEADERS,
        {"body": body},
    )


def gh_get(url, params=None):
    return gh.get_json(url, HEADERS, params=params)


def assign(issue_number, user):
    if not str(issue_number).isdigit():
        raise ValueError(f"Invalid issue number: {issue_number}")
    if not re.match(r"^[\w-]+$", user):
        raise ValueError(f"Invalid username: {user}")
    gh.post_json(
        f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/assignees",
        HEADERS,
        {"assignees": [user]},
    )


def issue_comments(issue_number):
    if not str(issue_number).isdigit():
        raise ValueError(f"Invalid issue number: {issue_number}")
    url = f"{API}/repos/{BOARD_REPO}/issues/{issue_number}/comments"
    comments_list = []
    page = 1
    while True:
        data = gh_get(url, {"per_page": 100, "page": page})
        if not isinstance(data, list) or not data:
            break
        comments_list.extend(data)
        if len(data) < 100:
            break
        page += 1
    return comments_list


def get_issue(issue_number):
    if not str(issue_number).isdigit():
        raise ValueError(f"Invalid issue number: {issue_number}")
    return gh_get(f"{API}/repos/{BOARD_REPO}/issues/{issue_number}")


def main():
    if not validate_repo_name(BOARD_REPO):
        raise ValueError(f"Invalid BOARD_REPO format: {BOARD_REPO}")
    
    actor = EVENT.get("sender", {}).get("login") or EVENT.get("comment", {}).get("user", {}).get("login")
    if not actor:
        print("No actor found in event, exiting.")
        return

    # Additional validation logic and claim processing can follow here securely
    print(f"Claim processor active for actor: {actor}")


if __name__ == "__main__":
    main()
