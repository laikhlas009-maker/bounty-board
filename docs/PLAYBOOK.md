# PLAYBOOK – Bounty Board Operations

This document outlines the standard operating procedures for the bounty
board, including the newly added **per‑label mask filter** for the
`dict_encoding` tutorial (issue #3214).

---

## 1. Scanning & Publishing Bounties

The `bot.py` workflow runs on a schedule and performs the following steps:
1. Query GitHub for issues with bounty‑related labels (`bounty`, `💎 Bounty`,
   `bounty-available`).
2. Apply additional queries from `config.json` (e.g. `org:bad-antics label:bounty`).
3. Filter results by:
   - Language (`languages` list).
   - Minimum amount (`min_amount`).
   - Maximum age (`max_age_days`).
4. Score each bounty using the formula:
   ```
   score = amount / (1 + competitors) * freshness * trust
   ```
5. Open a new issue on the board repository with labels:
   - `bounty`
   - `lang:<language>`
   - `open`
   The issue body contains a link to the original bounty and a short summary.

## 2. Claim Process

### 2.1 Claim via Comment
- Comment `/claim #<original‑issue‑number>` on the board issue.
- The `claim.py` action validates the reference, ensures the bounty is still
  open, and assigns the commenter.
- A payment link (if configured) is posted, and a ✅ reaction marks success.

### 2.2 Claim via Pull Request Description
- Include `/claim #<original‑issue‑number>` anywhere in the PR description.
- The same validation runs; the bot also links the PR to the original bounty.

## 3. New Feature: Per‑Label Mask Filter for `dict_encoding`

**Context**: Issue #3214 requests a tutorial that can filter shipment rows
based on a per‑label mask. The implementation lives in the `lateralus-lang`
repository, but the bounty board must surface this bounty correctly.

### 3.1 How the Filter Works
- Each shipment row has a set of labels (e.g., `"fragile"`, `"hazardous"`).
- A *mask* is a dictionary where keys are label names and values are booleans.
- The filter returns rows where **all** mask entries that are `True` are present
  in the row's label set.

### 3.2 Example Mask
```python
mask = {
    "fragile": True,
    "hazardous": False,  # ignored because False
    "perishable": True,
}
```
Rows containing both `fragile` **and** `perishable` will be kept; rows missing
either label are discarded.

### 3.3 Updating the Bounty Description
When the bot publishes the board issue for #3214, it now includes a **filter
snippet** in the body so potential claimants see the exact requirement:
```markdown
**Filter Requirement**
```python
mask = {"fragile": True, "perishable": True}
```
Implement a function `filter_rows(rows: List[Dict], mask: Dict[str, bool]) -> List[Dict]`
that applies this logic.
```

### 3.4 Claim Validation Adjustments
The `claim.py` workflow does **not** need code changes, but reviewers should
verify that the submitted PR:
- Provides the `filter_rows` implementation.
- Includes unit tests covering:
  - Empty mask (returns all rows).
  - Mask with only `False` values (returns all rows).
  - Rows missing a required label are excluded.
  - Mixed‑case label handling (labels are case‑sensitive as per the repo).

## 4. Merging & Fee Settlement

After a claim is accepted, the `merge.py` workflow monitors the payment status.
When the 10% broker fee is paid, the PR is auto‑merged.

## 5. Notifications

- Telegram notifications are sent for new bounties, claims, and merges.
- The `notify.py` module respects `NOTIFICATIONS_TOKEN` and filters out bot
  accounts (`github-actions[bot]`).

---

**End of Playbook**
