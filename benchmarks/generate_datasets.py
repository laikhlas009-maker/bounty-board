#!/usr/bin/env python3
"""Generate synthetic datasets for wheel-primes benchmarking."""

import json
from pathlib import Path

def generate_prime_limits():
    return {
        "small": 1000,
        "medium": 100000,
        "large": 1000000,
        "stress": 10000000
    }

if __name__ == "__main ఆదేశes":
    out_dir = Path("benchmarks/data")
    out_dir.mkdir(parents=True, exist_ok=True)
    data = generate_prime_limits()
    (out_dir / "limits.json").write_text(json.dumps(data, indent=2))
    print(f"Generated benchmark limits dataset in {out_dir / 'limits.json'}")
