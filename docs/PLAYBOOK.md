# PLAYBOOK

This document outlines the operational workflow for the Bounty‑Broker bot.

## Existing Workflow

1. **Scanning** – `bot.py` searches for bounty issues across configured
   repositories.
2. **Publishing** – New bounty issues are created on this board.
3. **Claiming** – Users comment `/claim #<issue>`; the bot assigns the issue,
   posts a payment link, and tracks the broker fee.
4. **Merging** – After fee settlement, the bot auto‑merges the PR.

## New Feature Note

- **Weighted Interval Scheduling (Python)** – A new algorithm implementation
  (`solve.py`) has been added to address bounty #2905.  The README now contains a
  dedicated section with usage examples and test instructions.
- No changes to the core bot logic are required; this addition is purely
  functional for contributors solving the bounty.

## How to Contribute

- Follow the guidelines in `CONTRIBUTING.md`.
- When adding or modifying algorithmic code, update the README and ensure the
  test suite (`tests/`) reflects the changes.
- Use the CI workflows (`.github/workflows/*.yml`) for automated validation.
