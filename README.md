# BOUNTY-BROKER

[![tests](https://github.com/Bx1-dev/bounty-board/actions/workflows/tests.yml/badge.svg)](https://github.com/Bx1-dev/bounty-board/actions/workflows/tests.yml)
[![bounty-scan](https://github.com/Bx1-dev/bounty-board/actions/workflows/bounty.yml/badge.svg)](https://github.com/Bx1-dev/bounty-board/actions/workflows/bounty.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An autonomous open-source bounty board. It scans GitHub for fresh bounties in
Python, Rust, Go, TypeScript and JavaScript, scores them, publishes the best ones
as issues on this board, handles `/claim` comments and pull requests, tracks the 10% broker fee and auto‑merges the claimant's pull request once the fee is settled. Everything runs on GitHub Actions — no server.

## Documentation

- English: [README.md](README.md)
- Indonesian: [README.id.md](README.id.md)

## Pipeline

1. **Scan** (`bot.py`) — searches open issues labelled `bounty`, `💎 Bounty`,
   `bounty-available`, plus the extra queries in `config.json`
   (e.g. `org:tenstorrent label:bounty`). Filters by niche (`languages`),
   `min_amount` and `max_age_days`, then scores
   `amount / (1 + competitors) × freshness × trust`.
2. **Publish** — opens an issue on this board (`bounty`, `lang:<x>`, `open`)

... (rest of original README unchanged) ...