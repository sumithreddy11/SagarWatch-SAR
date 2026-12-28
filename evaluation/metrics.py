"""Scientific classification metrics with strict NoData mask exclusion."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class BinaryClassificationMetrics:
    """Binary spatial accuracy metrics against reference observations."""

    tp: int
    fp: int
    fn: int
    tn: int
    evaluated_pixels: int
    excluded_pixels: int
    iou: float | None
    dice: float | None
    precision: float | None
    recall: float | None
    f1: float | None
    overall_accuracy: float | None
    cohens_kappa: float | None


def _safe_div(numerator: float, denominator: float) -> float | None:
    return (numerator / denominator) if denominator > 0 else None


def evaluate_binary_mask(
    predicted: np.ndarray,
    reference: np.ndarray,
    *,
    positive_label: int = 1,
    nodata_label: int = 255,
    valid_mask: np.ndarray | None = None,
) -> BinaryClassificationMetrics:
    """Compute confusion matrix and overlap metrics excluding masked pixels."""

    pred = np.asarray(predicted)
    ref = np.asarray(reference)
    if pred.ndim != 2 or ref.shape != pred.shape:
        raise ValueError("predicted and reference must be 2D arrays with matching shapes")

    valid = (pred != nodata_label) & (ref != nodata_label)
    if valid_mask is not None:
        if valid_mask.shape != pred.shape:
            raise ValueError("valid_mask shape must match raster shape")
        valid &= np.asarray(valid_mask, dtype=bool)

    evaluated = int(np.count_nonzero(valid))
    excluded = int(pred.size - evaluated)

    if evaluated == 0:
        return BinaryClassificationMetrics(
            tp=0,
            fp=0,
            fn=0,
            tn=0,
            evaluated_pixels=0,
            excluded_pixels=excluded,
            iou=None,
            dice=None,
            precision=None,
            recall=None,
            f1=None,
            overall_accuracy=None,
            cohens_kappa=None,
        )

    p = pred[valid] == positive_label
    r = ref[valid] == positive_label

    tp = int(np.count_nonzero(p & r))
    fp = int(np.count_nonzero(p & ~r))
    fn = int(np.count_nonzero(~p & r))
    tn = int(np.count_nonzero(~p & ~r))

    iou = _safe_div(tp, tp + fp + fn)
    dice = _safe_div(2 * tp, 2 * tp + fp + fn)
    precision = _safe_div(tp, tp + fp)
    recall = _safe_div(tp, tp + fn)
    f1 = (
        _safe_div(2 * precision * recall, precision + recall)
        if precision is not None and recall is not None
        else None
    )
    overall_accuracy = _safe_div(tp + tn, evaluated)

    p_yes = ((tp + fp) / evaluated) * ((tp + fn) / evaluated)
    p_no = ((fn + tn) / evaluated) * ((fp + tn) / evaluated)
    p_e = p_yes + p_no
    kappa = (
        ((overall_accuracy - p_e) / (1.0 - p_e))
        if overall_accuracy is not None and (1.0 - p_e) > 1e-12
        else None
    )

    return BinaryClassificationMetrics(
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
        evaluated_pixels=evaluated,
        excluded_pixels=excluded,
        iou=iou,
        dice=dice,
        precision=precision,
        recall=recall,
        f1=f1,
        overall_accuracy=overall_accuracy,
        cohens_kappa=kappa,
    )
