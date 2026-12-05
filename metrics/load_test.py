import random
from statistics import median

from spike_test import TRIALS, branching_recursion

from pyinstrument import Profiler


def iterative_work(num_loops: int):
    value = 0
    for i in range(num_loops):
        value += i * 100 / 23
    return value


def branching_recursive_work(num_loops: int):
    value = 0
    for _ in range(num_loops):
        value += branching_recursion(10)
    return value


def recursive_work_factorial(depth: int):
    if depth == 0:
        return 1
    return depth * recursive_work_factorial(depth - 1)


def simulated_workload(num_iterations: int):
    for _ in range(num_iterations):
        iterative_work(2000)
        recursive_work_factorial(100)
        branching_recursive_work(5)


def measure(num_iterations: int, profile: bool):
    profiler = Profiler() if profile else None

    if profiler:
        profiler.start()

    simulated_workload(num_iterations)

    samples = None
    if profiler:
        session = profiler.stop()
        samples = len(session.frame_records)
        assert samples > 0, "Profiler did not capture samples"

    return samples if profile else 0


def main():
    iteration_counts = [50, 100, 300, 600, 1200]

    print("Pyinstrument Sustained Workload Test")
    print(
        f"{'Iterations':>12} {'Baseline':>12} {'Profiled':>12} "
        f"{'Added (s)':>12} {'Overhead':>10} {'Samples':>10}"
    )

    for num_iterations in iteration_counts:
        baseline_times = []
        profiled_times = []
        sample_counts = []

        # Warmup
        simulated_workload(5)

        for _ in range(TRIALS):
            runs = [True, False]
            random.shuffle(runs)

            for profile in runs:
                import time

                start = time.perf_counter()

                samples = measure(num_iterations, profile)

                elapsed = time.perf_counter() - start

                if profile:
                    profiled_times.append(elapsed)
                    sample_counts.append(samples)
                else:
                    baseline_times.append(elapsed)

        baseline = median(baseline_times)
        profiled = median(profiled_times)
        added = profiled - baseline
        overhead = (added / baseline) * 100

        print(
            f"{num_iterations:>12} "
            f"{baseline:>12.3f} "
            f"{profiled:>12.3f} "
            f"{added:>12.4f} "
            f"{overhead:>9.2f}% "
            f"{median(sample_counts):>10.0f}"
        )


if __name__ == "__main__":
    main()
