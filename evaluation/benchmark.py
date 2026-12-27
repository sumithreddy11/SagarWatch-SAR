"""Execution time and memory measurement helper."""

import time
import tracemalloc
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

import psutil


T = TypeVar("T")


@dataclass(frozen=True)
class BenchmarkResult:
    """Measured wall-clock latency and Python heap peak memory."""

    elapsed_seconds: float
    peak_python_memory_mb: float
    process_rss_mb: float


def measure_call(func: Callable[[], T]) -> tuple[T, BenchmarkResult]:
    """Execute a callable and record measured latency and memory usage."""

    process = psutil.Process()
    tracemalloc.start()
    start = time.perf_counter()
    try:
        result = func()
    finally:
        elapsed = time.perf_counter() - start
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    rss_mb = process.memory_info().rss / (1024 * 1024)
    return result, BenchmarkResult(
        elapsed_seconds=float(elapsed),
        peak_python_memory_mb=float(peak_bytes / (1024 * 1024)),
        process_rss_mb=float(rss_mb),
    )
