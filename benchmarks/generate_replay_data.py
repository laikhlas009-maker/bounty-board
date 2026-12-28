#!/usr/bin/env python3
"""Synthetic dataset generator and benchmarking suite for replay detection at monthly export boundaries."""

import csv
import random
import time
import statistics
from pathlib import Path
from datetime import datetime, timedelta

import sys
# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from replay_detector import ReplayDetector


def generate_dataset(num_rows: int, duplicate_ratio: float = 0.05) -> list[dict]:
    """Generates synthetic transaction/export rows with controlled boundary duplicates."""
    start_date = datetime(2023, 1, 1)
    rows = []
    
    # Generate base rows
    for i in range(num_rows):
        tx_id = f"tx_{i:08d}"
        # Cluster timestamps around month boundaries (e.g. 28th to 3rd of next month)
        day_offset = random.choice([
            random.randint(27, 31),
            random.randint(1, 3),
            random.randint(4, 26)
        ])
        month = random.randint(1, 12)
        year = random.choice([2023, 2024])
        try:
            dt = datetime(year, month, day_offset, random.randint(0, 23), random.randint(0, 59))
        except ValueError:
            dt = datetime(year, month, 28, 12, 0)
            
        row = {
            "transaction_id": tx_id,
            "timestamp": dt.isoformat(),
            "account_id": f"acc_{random.randint(1000, 9999)}",
            "amount": round(random.uniform(10.0, 5000.0), 2),
            "boundary_month": dt.strftime("%Y-%m")
        }
        rows.append(row)
        
    # Inject replayed rows (duplicates from previous boundary periods)
    num_duplicates = int(num_rows * duplicate_ratio)
    if num_rows > 0 and num_duplicates > 0:
        for _ in range(num_duplicates):
            original = random.choice(rows)
            # Replay with same transaction ID but slightly modified export metadata or exact duplicate
            replayed_row = original.copy()
            rows.append(replayed_row)
            
    # Shuffle to simulate out-of-order exports
    random.shuffle(rows)
    return rows


def run_benchmark(scale_name: str, num_rows: int, duplicate_ratio: float = 0.03) -> dict:
    print(f"[*] Running benchmark: {scale_name} ({num_rows:,} rows, {duplicate_ratio*100}% dupes)...")
    dataset = generate_dataset(num_rows, duplicate_ratio)
    
    detector = ReplayDetector()
    
    start_time = time.perf_counter()
    replays_detected = 0
    processed_count = 0
    
    for row in dataset:
        is_replayed = detector.check_and_register(
            row["transaction_id"],
            row["timestamp"],
            row["account_id"]
        )
        processed_count += 1
        if is_replayed:
            replays_detected += 1
            
    elapsed = time.perf_counter() - start_time
    throughput = processed_count / elapsed if elapsed > 0 else 0
    
    result = {
        "scale": scale_name,
        "total_rows": processed_count,
        "replays_detected": replays_detected,
        "elapsed_seconds": round(elapsed, 4),
        "throughput_rows_per_sec": round(throughput, 2)
    }
    print(f"    -> Completed in {elapsed:.4f}s ({throughput:,.2f} rows/sec). Replays found: {replays_detected}")
    return result


if __name__ == "__main__":
    scales = [
        ("Small", 10_000),
        ("Medium", 100_000),
        ("Large", 500_000),
    ]
    
    results = []
    for name, count in scales:
        res = run_benchmark(name, count)
        results.append(res)
        
    output_path = Path("benchmarks/benchmark_results.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(results, indent=2))
    print(f"\n[+] Benchmark results successfully saved to {output_path}")
