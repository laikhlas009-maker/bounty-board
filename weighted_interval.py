"""Weighted Interval Scheduling Algorithm.

This module implements the classic weighted interval scheduling problem,
which finds the maximum total weight of non-overlapping intervals.

The algorithm uses dynamic programming with binary search to achieve
O(n log n) time complexity.
"""

from bisect import bisect_right
from typing import List, Tuple


def max_weighted_interval(tasks: List[Tuple[float, float, float]]) -> float:
    """Find the maximum total weight of non-overlapping intervals.

    Args:
        tasks: A list of tuples (start, end, weight) where:
            - start: The start time of the interval
            - end: The end time of the interval
            - weight: The weight/value of the interval

    Returns:
        The maximum total weight achievable by selecting non-overlapping intervals.

    Raises:
        ValueError: If any task has invalid parameters (end < start or negative weight).

    Examples:
        >>> max_weighted_interval([(1, 3, 5), (2, 5, 6), (4, 6, 4)])
        9
        >>> max_weighted_interval([])
        0
        >>> max_weighted_interval([(1, 2, 10)])
        10
    """
    if not tasks:
        return 0.0

    # Validate inputs
    for start, end, weight in tasks:
        if end < start:
            raise ValueError(f"Invalid interval: end ({end}) < start ({start})")
        if weight < 0:
            raise ValueError(f"Invalid weight: {weight} (must be non-negative)")

    # Sort by end time
    sorted_tasks = sorted(tasks, key=lambda x: x[1])
    n = len(sorted_tasks)

    # Extract end times for binary search
    end_times = [task[1] for task in sorted_tasks]

    # dp[i] = maximum weight using first i intervals (1-indexed)
    dp = [0.0] * (n + 1)

    for i in range(1, n + 1):
        start, end, weight = sorted_tasks[i - 1]

        # Find the rightmost interval that ends before or at 'start'
        # bisect_right returns the insertion point, so we subtract 1
        j = bisect_right(end_times, start) - 1

        # Option 1: Don't include current interval
        dp[i] = dp[i - 1]

        # Option 2: Include current interval
        include_weight = weight + (dp[j + 1] if j >= 0 else 0.0)

        # Take the maximum
        if include_weight > dp[i]:
            dp[i] = include_weight

    return dp[n]
