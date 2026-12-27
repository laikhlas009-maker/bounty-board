#!/usr/bin/env python3
"""sprinkler_coverage.py

Solution for the "sprinkler coverage along a garden bed" problem.
Given a list of sprinkler positions and their radii, compute the total
length of a 1‑dimensional garden bed that receives water.

The garden bed is represented as the interval [0, L] where L is the
maximum coordinate among all sprinklers plus their radii. Sprinklers may
overlap; overlapping intervals must not be double‑counted.

The implementation provides a single public function:

    total_coverage(sprinklers: List[Tuple[float, float]]) -> float

where each tuple is (position, radius). The function returns the total
covered length as a float.

Edge cases handled:
- Empty input returns 0.0.
- Negative radii are treated as 0 (invalid input).
- Sprinklers extending beyond the garden bounds are clipped.
- Overlapping intervals are merged efficiently using a sweep line.

The algorithm runs in O(n log n) time due to sorting and O(1) extra
space besides the output list.
"""

from __future__ import annotations

from typing import List, Tuple

def _merge_intervals(intervals: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """Merge a list of possibly overlapping intervals.

    Intervals are assumed to be (start, end) with start <= end.
    Returns a new list of disjoint, sorted intervals.
    """
    if not intervals:
        return []
    # Sort by start coordinate
    intervals.sort(key=lambda x: x[0])
    merged: List[Tuple[float, float]] = []
    cur_start, cur_end = intervals[0]
    for start, end in intervals[1:]:
        if start <= cur_end:  # overlap or touch
            cur_end = max(cur_end, end)
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end
    merged.append((cur_start, cur_end))
    return merged


def total_coverage(sprinklers: List[Tuple[float, float]]) -> float:
    """Return the total length of the garden bed covered by the sprinklers.

    Parameters
    ----------
    sprinklers: List[Tuple[float, float]]
        Each tuple contains (position, radius). Positions may be any real
        number; radii must be non‑negative. Negative radii are ignored.

    Returns
    -------
    float
        Total covered length. If no sprinklers are provided, returns 0.0.
    """
    if not sprinklers:
        return 0.0

    intervals: List[Tuple[float, float]] = []
    for pos, rad in sprinklers:
        if rad <= 0:
            # Skip invalid or zero‑radius sprinklers
            continue
        start = pos - rad
        end = pos + rad
        # Clip to non‑negative garden start (0). The garden is assumed to start at 0.
        if end <= 0:
            continue
        start = max(start, 0.0)
        intervals.append((start, end))

    merged = _merge_intervals(intervals)
    total = sum(end - start for start, end in merged)
    return total


if __name__ == "__main__":
    # Simple CLI for manual testing
    import json, sys
    if len(sys.argv) != 2:
        print("Usage: python sprinkler_coverage.py '<json list>'")
        sys.exit(1)
    data = json.loads(sys.argv[1])
    print(total_coverage(data))
