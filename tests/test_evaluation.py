"""Tests for binary accuracy metrics and benchmarking helper."""

import numpy as np
import pytest

from evaluation.benchmark import measure_call
from evaluation.metrics import evaluate_binary_mask


def test_evaluate_binary_mask_exact_counts_and_nodata_exclusion():
    ref = np.array([[1, 1, 0, 0, 255]], dtype=np.uint8)
    pred = np.array([[1, 0, 1, 0, 1]], dtype=np.uint8)

    m = evaluate_binary_mask(pred, ref)
    assert (m.tp, m.fp, m.fn, m.tn) == (1, 1, 1, 1)
    assert m.evaluated_pixels == 4
    assert m.excluded_pixels == 1
    assert m.iou == pytest.approx(1 / 3)
    assert m.dice == pytest.approx(0.5)
    assert m.precision == pytest.approx(0.5)
    assert m.recall == pytest.approx(0.5)
    assert m.f1 == pytest.approx(0.5)
    assert m.overall_accuracy == pytest.approx(0.5)
    assert m.cohens_kappa == pytest.approx(0.0)


def test_evaluate_binary_mask_all_masked_returns_none():
    ref = np.full((2, 2), 255, dtype=np.uint8)
    pred = np.full((2, 2), 255, dtype=np.uint8)
    m = evaluate_binary_mask(pred, ref)
    assert m.evaluated_pixels == 0
    assert m.iou is None
    assert m.cohens_kappa is None


def test_measure_call_returns_positive_measurements():
    value, bench = measure_call(lambda: sum(range(1000)))
    assert value == 499500
    assert bench.elapsed_seconds >= 0.0
    assert bench.peak_python_memory_mb >= 0.0
    assert bench.process_rss_mb > 0.0
