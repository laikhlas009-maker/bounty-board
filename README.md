# BOUNTY-BROKER

[![tests](https://github.com/Bx1-dev/bounty-board/actions/workflows/tests.yml/badge.svg)](https://github.com/Bx1-dev/bounty-board/actions/workflows/tests.yml)
[![bounty-scan](https://github.com/Bx1-dev/bounty-board/actions/workflows/bounty.yml/badge.svg)](https://github.com/Bx1-dev/bounty-board/actions/workflows/bounty.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An autonomous open‑source bounty board. It scans GitHub for fresh bounties in
Python, Rust, Go, TypeScript and JavaScript, scores them, publishes the best ones
as issues on this board, handles `/claim` comments and pull requests, tracks the
10% broker fee and auto‑merges the claimant's pull request once the fee is
settled. Everything runs on GitHub Actions — no server.

## Pipeline

1. **Scan** (`bot.py`) — searches open issues labelled `bounty`, `💎 Bounty`,
   `bounty-available`, plus the extra queries in `config.json`
   (e.g. `org:tenstorrent label:bounty`). Filters by niche (`languages`),
   `min_amount` and `max_age_days`, then scores
   `amount / (1 + competitors) × freshness × trust`.
2. **Publish** — opens an issue on this board (`bounty`, `lang:<x>`, `open`).
3. **Claim** — users comment `/claim #<issue>` or include the command in a PR
   description. The bot validates the claim, assigns the issue, posts a payment
   link and waits for the 10% fee.
4. **Merge** — once the fee is settled, the bot auto‑merges the PR.

## Usage Examples

### Claiming a bounty via comment
```text
# On a bounty issue on the board
/comment /claim #1520
```
The bot will:
- Verify the issue number exists and is still open.
- Assign the commenter to the issue.
- Post a payment link (if `PAYMENT_LINK` is configured).
- Add a ✅ reaction once the claim is recorded.

### Claiming via Pull Request description
```markdown
## Fix: Implement dict_encoding tutorial filter

This PR adds a per‑label mask to filter shipment rows as requested in
[#3214](https://github.com/bad-antics/lateralus-lang/issues/3214).

/claim #3214
```
The same validation flow runs, but the bot also links the PR to the original
bounty issue.

### Checking claim status
Visit the issue on the board; a comment like:
```
✅ **@username** claimed this bounty
```
indicates a successful claim.

## Configuration

All configurable values live in `config.json`. Common keys:
- `languages`: list of languages to consider.
- `min_amount`: minimum bounty amount to surface.
- `max_age_days`: maximum age of a bounty to be eligible.
- `extra_queries`: additional GitHub search strings.

Environment variables (set in GitHub Actions):
- `GITHUB_TOKEN` – GitHub PAT with repo access.
- `BOARD_REPO` – `<owner>/<repo>` of the bounty board.
- `PAYMENT_LINK` – optional URL shown to claimants.
- `CLAIM_TOKEN` – optional token for claim actions (defaults to `GITHUB_TOKEN`).

For a full list see the source files `bot.py`, `claim.py`, `merge.py`.

## Contributing

See `CONTRIBUTING.md` for guidelines, coding style (`ruff`), and how to run
tests locally (`pytest`).
