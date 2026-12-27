# benchmarks/benchmark_sprinkler.py
"""Benchmark the sprinkler coverage implementation.

The repository provides a solution for the "sprinkler coverage along a garden bed"
problem in ``solve.py``.  This script measures the performance of the current
implementation against a simple baseline (a naïve O(n²) approach) using the
standard library's :mod:`timeit` module.

The benchmark is deliberately lightweight – it does not require external
dependencies such as ``pytest-benchmark`` – so it can run in the CI environment
used by the bounty‑board project.

Running the script prints a table with the average execution time (in
milliseconds) for each implementation over a configurable number of runs.
"""

import timeit
from typing import Callable, List, Tuple

# Import the solution implementation from the repository.
# ``solve`` is expected to expose a function ``sprinkler_coverage`` that takes a
# list of sprinkler positions and the garden length, returning the total
# covered length.
from solve import sprinkler_coverage


def baseline_sprinkler_coverage(sprinklers: List[int], length: int) -> int:
    """Naïve O(n²) baseline implementation.

    For each unit of the garden we check whether any sprinkler covers it.
    This is intentionally inefficient but serves as a reference point for
    measuring the optimized solution.
    """
    covered = 0
    for pos in range(length):
        if any(abs(pos - s) <= 1 for s in sprinklers):  # assume radius 1
            covered += 1
    return covered


def run_benchmark(
    func: Callable[[List[int], int], int],
    sprinklers: List[int],
    length: int,
    number: int = 10_000,
) -> float:
    """Return the average execution time in milliseconds.

    Parameters
    ----------
    func:
        The function to benchmark.
    sprinklers:
        List of sprinkler positions.
    length:
        Length of the garden bed.
    number:
        Number of repetitions for ``timeit``.  The default is chosen to give
        sub‑second total runtime on typical CI hardware.
    """
    timer = timeit.Timer(lambda: func(sprinklers, length))
    total = timer.timeit(number=number)
    return (total / number) * 1_000  # convert to milliseconds


def generate_test_cases() -> List[Tuple[List[int], int]]:
    """Create a set of representative test cases.

    The cases increase in size to illustrate how the optimized solution scales
    compared to the baseline.
    """
    return [
        (list(range(0, 100, 10)), 200),   # small, sparse sprinklers
        (list(range(0, 500, 5)), 1000),   # medium density
        (list(range(0, 1000, 2)), 2000),  # larger, denser
        (list(range(0, 2000, 1)), 4000),  # stress case – many sprinklers
    ]


def main() -> None:
    cases = generate_test_cases()
    print("Benchmarking sprinkler_coverage (optimized) vs baseline")
    print("{:<12} {:>12} {:>12}".format("Case", "Optimized", "Baseline"))
    print("-" * 38)
    for idx, (sprinklers, length) in enumerate(cases, start=1):
        opt_time = run_benchmark(sprinkler_coverage, sprinklers, length)
        base_time = run_benchmark(baseline_sprinkler_coverage, sprinklers, length)
        print(
            f"Case {idx:<6} {opt_time:>10.3f} ms {base_time:>10.3f} ms"
        )


if __name__ == "__main__":
    main()
