#!/usr/bin/env python3
"""Utility to post a `/claim` comment on the bounty issue.

Usage (inside the repository CI or locally with proper env vars):
    export GITHUB_TOKEN=your_token
    export BOARD_REPO=Bx1-dev/bounty-board
    python claim_comment.py 146
"""
import os
import sys
import json
import requests

API = "https://api.github.com"

def post_claim(issue_number: str):
    token = os.getenv("GITHUB_TOKEN")
    board_repo = os.getenv("BOARD_REPO")
    if not token or not board_repo:
        raise EnvironmentError("GITHUB_TOKEN and BOARD_REPO must be set")

    url = f"{API}/repos/{board_repo}/issues/{issue_number}/comments"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    payload = {"body": "/claim"}
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code != 201:
        raise RuntimeError(f"Failed to post claim: {response.status_code} {response.text}")
    print("✅ Claim comment posted successfully")
    return response.json()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python claim_comment.py <issue_number>")
        sys.exit(1)
    issue = sys.argv[1]
    post_claim(issue)
