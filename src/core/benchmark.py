"""Pure-Python benchmarking utilities following Johnson (2002) and McGeoch (2012)."""

from __future__ import annotations

import statistics
import time
import tracemalloc
from dataclasses import dataclass
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class BenchmarkReport:
    median_ms: float
    min_ms: float
    max_ms: float
    peak_memory_kb: float
    measurements: int
    iterations_per_measurement: int


def benchmark_callable(
    fn: Callable[[], T],
    measurements: int = 5,
    iterations_per_measurement: int = 1,
) -> tuple[T, BenchmarkReport]:
    """Measure runtime using median over repeated timing loops and peak memory separately."""
    # Peak memory is tracked in an isolated run so tracemalloc does not skew runtime.
    tracemalloc.start()
    result = fn()
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    samples_ms: list[float] = []
    for _ in range(measurements):
        start = time.perf_counter()
        for _ in range(iterations_per_measurement):
            result = fn()
        elapsed_ms = (time.perf_counter() - start) * 1000.0 / iterations_per_measurement
        samples_ms.append(elapsed_ms)

    report = BenchmarkReport(
        median_ms=statistics.median(samples_ms),
        min_ms=min(samples_ms),
        max_ms=max(samples_ms),
        peak_memory_kb=peak_bytes / 1024.0,
        measurements=measurements,
        iterations_per_measurement=iterations_per_measurement,
    )
    return result, report
