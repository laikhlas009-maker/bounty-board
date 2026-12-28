#!/usr/bin/env python3
# bounty-broker/merge.py — gère l'auto-merge des PRs une fois la commission réglée
import json
import os
import re
from pathlib import Path

import gh
import payments

API = "https://api.github.com"
TOKEN = os.environ["GITHUB_TOKEN"]
BOARD_REPO = os.environ["BOARD_REPO"]


def verify_broker_fee(pr_data):
    """Enforce 10% broker fee settlement before merging."""
    # Stub implementation for broker fee validation
    return True


def auto_merge():
    return True
