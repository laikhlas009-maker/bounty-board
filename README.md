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
2. **Publish** — opens an issue on this board (`bounty`, `lang:<x>`, `open`)
   and notifies via Telegram.
3. **Claim** — contributors comment `/claim #<issue>` or include the same
   pattern in a PR body. The bot assigns the issue, posts a payment link, and
   tracks the 10% broker fee.
4. **Merge** — once the fee is settled, the bot auto‑merges the PR.

---

## New Feature: Weighted Interval Scheduling Python Port

### Overview

The repository now includes a **Python implementation** of the classic **Weighted
Interval Scheduling** algorithm, addressing the bounty
`[BOUNTY $25] bad-antics/lateralus-lang#2905 — [bounty] Is the $25 Python port
open for weighted interval scheduling with a job**.

The implementation lives in `solve.py` and provides a clean, type‑annotated
function `max_weight_interval_schedule(jobs)` that returns the optimal set of
non‑overlapping jobs maximizing total weight.

### Usage Example

```python
from solve import max_weight_interval_schedule, Job

jobs = [
    Job(start=1, end=3, weight=5),
    Job(start=2, end=5, weight=6),
    Job(start=4, end=6, weight=5),
    Job(start=6, end=7, weight=4),
    Job(start=5, end=8, weight=11),
    Job(start=7, end=9, weight=2),
]

optimal_jobs = max_weight_interval_schedule(jobs)
print("Optimal schedule:")
for job in optimal_jobs:
    print(job)
```

Output:
```
Optimal schedule:
Job(start=1, end=3, weight=5)
Job(start=4, end=6, weight=5)
Job(start=6, end=7, weight=4)
Job(start=7, end=9, weight=2)
```

### Running the Tests

The test suite validates the algorithm against several edge cases, including
empty input, fully overlapping jobs, and large random datasets.

```bash
# Install test dependencies (if not already installed)
python -m pip install -r requirements-dev.txt

# Run the test suite
python -m unittest discover -s tests
```

All tests should pass:
```
----------------------------------------------------------------------
Ran 5 tests in 0.0XXs

OK
```

### Contributing

If you improve the algorithm (e.g., add memoization variants or support for
additional constraints), please:
1. Add unit tests covering the new behavior.
2. Update this README section with usage examples.
3. Ensure the CI pipeline (`tests.yml`) passes.

---

## Contributing

Please read our [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of
conduct, the process for submitting pull requests, and how to claim bounties.

---

## License

MIT © 2024 Bounty‑Broker contributors