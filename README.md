# BOUNTY-BROKER

[![tests](https://github.com/Bx1-dev/bounty-board/actions/workflows/tests.yml/badge.svg)](https://github.com/Bx1-dev/bounty-board/actions/workflows/tests.yml)
[![bounty-scan](https://github.com/Bx1-dev/bounty-board/actions/workflows/bounty.yml/badge.svg)](https://github.com/Bx1-dev/bounty-board/actions/workflows/bounty.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An autonomous open-source bounty board. It scans GitHub for fresh bounties in Python, Rust, Go, TypeScript and JavaScript, scores them, publishes the best ones as issues on this board, handles `/claim` comments and pull requests, tracks the 10% broker fee and auto-merges the claimant's pull request once the fee is settled. Everything runs on GitHub Actions — no server.

## Trading Risk & Position Size Calculator

This repository includes the Python port for the Trading Risk and Position Size Calculator (`solve.py`).

### Usage

```bash
python3 solve.py --balance 10000 --risk 2.0 --entry 150.0 --stop-loss 145.0
```
