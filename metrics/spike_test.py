import time
from statistics import median
from typing import List

from pyinstrument import Profiler

RECURSION_DEPTHS = (
    11,
    12,
    13,
    14,
)  # All recursion depths to simulate, with 2^n total branches for each depth of n
WORKLOAD_REPEATS = 8  # How many times to try each recursion depth
TRIALS = 3  # How many times to run each full set of repeated workloads


"""
Branching recursive call with 2^n total calls where n is the depth.
Performs arbitrary math in each call to simulate some execution time for the function.
"""


def branching_recursion(depth: int) -> int:
    # Perform arbitrary math
    work = depth
    for value in range(10):
        work = (work * 31 + value) % 997

    if depth == 0:
        return 1

    # 2 branching recursive calls
    return branching_recursion(depth - 1) + branching_recursion(depth - 1)


"""
Runs the branching recursive function at the specified depth for the specified number of repeats.
"""


def workload(depth: int) -> int:
    return sum(branching_recursion(depth) for _ in range(WORKLOAD_REPEATS))


"""
Runs the profiler on simulated "spike" workloads.
In this case we're representing workload spikes with branching recursive calls.
The rapidly expanding total number of calls is the most similar concept we could come up with to a usage spike for the profiler itself.
"""


def measure(depth: int, profile: bool) -> float:
    # Set up the Profiler
    profiler = Profiler() if profile else None
    if profiler is not None:
        profiler.start()

    # Run the simulated spiked workload and measure how long it took
    start = time.perf_counter()
    result = workload(depth)
    elapsed = time.perf_counter() - start

    # Ensure the profiler ran as expected if it was started for this run
    if profiler is not None:
        session = profiler.stop()
        assert session.frame_records, "Profiler did not capture any samples"

    # Ensure that the expected number of recursive branches ran and return the elapsed time
    expected_result = WORKLOAD_REPEATS * (2**depth)
    assert result == expected_result
    return elapsed


def main() -> None:
    results = []
    for depth in RECURSION_DEPTHS:
        workload(depth)

        baseline_times: List[float] = []
        profiled_times: List[float] = []

        # Run trials with the simulated workload, both with and without the profiler running to compare total execution times
        for _ in range(TRIALS):
            profiled_times.append(measure(depth, profile=True))
            baseline_times.append(measure(depth, profile=False))

        # Compare median execution times between profiler vs non-profiler runs
        baseline = median(baseline_times)
        profiled = median(profiled_times)
        results.append((depth, baseline, profiled, profiled - baseline))

    print("Recursive profiler spike test")
    print("Depth  Baseline (s)  Profiled (s)  Added (s)  Added change (s)  Overhead")
    previous_added_time = None
    for depth, baseline, profiled, added_time in results:
        overhead_percent = (added_time / baseline) * 100
        added_change = (
            f"{added_time - previous_added_time:+.6f}" if previous_added_time is not None else "-"
        )
        print(
            f"{depth:>5}  {baseline:>12.6f}  {profiled:>12.6f}  "
            f"{added_time:>9.6f}  {added_change:>16}  {overhead_percent:>7.1f}%"
        )
        previous_added_time = added_time


if __name__ == "__main__":
    main()
