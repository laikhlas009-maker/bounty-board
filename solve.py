#!/usr/bin/env python3
"""solve.py – Weighted Interval Scheduling

This module provides a production‑grade implementation of the classic
*Weighted Interval Scheduling* (also known as *Maximum‑Weight Set of Non‑Overlapping
Intervals*) problem.

The core function :func:`max_weight_schedule` accepts an iterable of jobs where
each job is a mapping with the keys ``"start"``, ``"end"`` and ``"weight"``.  It
returns the maximum total weight of a subset of non‑overlapping jobs.

The script can also be executed directly from the command line:

    python solve.py --input jobs.json

The input file must contain a JSON array of job objects.  The result (an
integer) is printed to stdout.

The implementation is O(n log n) using binary search on a sorted list of jobs
and dynamic programming.  Edge‑cases such as empty input, malformed records, or
negative weights are handled gracefully with clear error messages.
"""

from __future__ import annotations

import argparse
import json
import sys
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence

__all__ = ["Job", "max_weight_schedule", "parse_jobs", "main"]


@dataclass(frozen=True, order=True)
class Job:
    """Immutable representation of a job.

    Attributes
    ----------
    start: int
        Inclusive start time of the job.
    end: int
        Exclusive end time of the job (must be > start).
    weight: int
        Non‑negative weight (reward) for completing the job.
    """

    start: int
    end: int
    weight: int

    def __post_init__(self) -> None:
        if self.end <= self.start:
            raise ValueError(f"Job end ({self.end}) must be greater than start ({self.start}).")
        if self.weight < 0:
            raise ValueError(f"Job weight ({self.weight}) must be non‑negative.")


def parse_jobs(data: Sequence[dict]) -> List[Job]:
    """Validate and convert raw JSON objects to :class:`Job` instances.

    Parameters
    ----------
    data:
        A sequence of dictionaries, each expected to contain ``"start"``,
        ``"end"`` and ``"weight"`` keys with integer values.

    Returns
    -------
    List[Job]
        A list of validated ``Job`` objects.

    Raises
    ------
    ValueError
        If any record is missing required fields or contains invalid types.
    """
    jobs: List[Job] = []
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"Job at index {idx} is not an object.")
        try:
            start = int(item["start"])
            end = int(item["end"])
            weight = int(item["weight"])
        except KeyError as exc:
            raise ValueError(f"Job at index {idx} missing key: {exc.args[0]}") from None
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Job at index {idx} has non‑integer fields.") from exc
        jobs.append(Job(start, end, weight))
    return jobs


def max_weight_schedule(jobs: Iterable[Job]) -> int:
    """Compute the maximum total weight of a non‑overlapping job subset.

    The algorithm works as follows:
    1. Sort jobs by their end time.
    2. For each job *i*, find the last job *j* that finishes **no later** than
       ``jobs[i].start`` using binary search.
    3. Use dynamic programming where ``dp[i]`` stores the optimal weight considering
       the first ``i`` jobs (1‑based indexing).  The recurrence is:

           dp[i] = max(dp[i-1], jobs[i-1].weight + dp[p[i]])

       where ``p[i]`` is the index of the compatible predecessor (0 if none).
    4. ``dp[-1]`` holds the answer.

    Parameters
    ----------
    jobs:
        An iterable of :class:`Job` objects.

    Returns
    -------
    int
        The maximum achievable weight.
    """
    # Convert to list and sort by end time for deterministic O(n log n) behavior.
    sorted_jobs = sorted(jobs, key=lambda j: j.end)
    n = len(sorted_jobs)
    if n == 0:
        return 0

    # Extract end times for binary search.
    ends = [job.end for job in sorted_jobs]
    # dp[i] = optimal weight for first i jobs (i from 0..n)
    dp = [0] * (n + 1)

    for i in range(1, n + 1):
        job = sorted_jobs[i - 1]
        # Find rightmost job that ends <= job.start
        # bisect_right returns insertion point, so subtract 1 for index.
        j = bisect_right(ends, job.start)  # number of jobs with end <= start
        # dp index aligns with number of jobs considered, so j is already correct.
        include_weight = job.weight + dp[j]
        dp[i] = max(dp[i - 1], include_weight)

    return dp[n]


def _load_input_file(path: Path) -> List[Job]:
    try:
        raw = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in input file '{path}': {exc.msg}") from exc
    if not isinstance(raw, list):
        raise ValueError("Input JSON must be an array of job objects.")
    return parse_jobs(raw)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Weighted Interval Scheduling solver")
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        help="Path to a JSON file containing an array of jobs (start, end, weight).",
    )
    args = parser.parse_args(argv)

    try:
        jobs = _load_input_file(args.input)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    result = max_weight_schedule(jobs)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
