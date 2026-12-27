"""Tests for Phase 3 ML segmentation and Phase 4 temporal change analysis."""

from pathlib import Path

import numpy as np
import pytest

from environmental_analysis.change import (
    CHANGE_NODATA,
    CHANGE_PERSISTENT_NON_WATER,
    CHANGE_PERSISTENT_WATER,
    CHANGE_WATER_GAIN,
    CHANGE_WATER_LOSS,
    compute_water_change,
    validate_spatial_compatibility,
)
from evaluation.metrics import evaluate_binary_mask
from models.segmentation import (
    LogisticWaterSegmenter,
    build_spatial_block_split,
    extract_sar_features,
)


def test_spatial_block_split_has_no_overlap():
    split = build_spatial_block_split((20, 30), train_fraction=0.6, val_fraction=0.2)
    assert not np.any(split.train_mask & split.val_mask)
    assert not np.any(split.train_mask & split.test_mask)
    assert not np.any(split.val_mask & split.test_mask)
    assert np.all(split.train_mask | split.val_mask | split.test_mask)


def test_logistic_segmenter_fit_export_reload_and_predict(tmp_path: Path):
    rng = np.random.default_rng(7)
    h, w = 40, 60
    labels = np.zeros((h, w), dtype=np.uint8)
    labels[:20, :] = 1
    sar_db = np.where(labels == 1, -19.0, -8.0) + rng.normal(0.0, 1.0, size=(h, w))
    sar_db[0, 0] = np.nan
    labels[0, 0] = 255

    features, valid = extract_sar_features(sar_db, window_size=3)
    split = build_spatial_block_split((h, w))
    model = LogisticWaterSegmenter()
    stats = model.fit(features, labels, split.train_mask)
    assert stats["train_pixels"] > 0

    exported = model.export_json(tmp_path / "model.json")
    reloaded = LogisticWaterSegmenter.load_json(exported)
    pred = reloaded.predict(features, valid_mask=valid)
    assert pred[0, 0] == 255

    metrics = evaluate_binary_mask(pred, labels, valid_mask=split.test_mask)
    assert metrics.iou is not None and metrics.iou > 0.95


def test_validate_spatial_compatibility_detects_mismatches():
    t = (10.0, 0.0, 0.0, 0.0, -10.0, 100.0)
    validate_spatial_compatibility((10, 10), "EPSG:32645", t, (10, 10), "EPSG:32645", t)

    with pytest.raises(ValueError, match="shapes"):
        validate_spatial_compatibility((10, 10), "EPSG:32645", t, (10, 11), "EPSG:32645", t)
    with pytest.raises(ValueError, match="CRS"):
        validate_spatial_compatibility((10, 10), "EPSG:32645", t, (10, 10), "EPSG:32618", t)


def test_compute_water_change_codes_and_area():
    t1 = np.array([[0, 1, 0, 1, 255]], dtype=np.uint8)
    t2 = np.array([[0, 1, 1, 0, 1]], dtype=np.uint8)
    transform = (100.0, 0.0, 0.0, 0.0, -100.0, 100.0)

    res = compute_water_change(t1, t2, transform=transform, crs="EPSG:32645")
    assert res.change_map[0, 0] == CHANGE_PERSISTENT_NON_WATER
    assert res.change_map[0, 1] == CHANGE_PERSISTENT_WATER
    assert res.change_map[0, 2] == CHANGE_WATER_GAIN
    assert res.change_map[0, 3] == CHANGE_WATER_LOSS
    assert res.change_map[0, 4] == CHANGE_NODATA
    assert res.net_change_pixels == 0
    assert res.water_gain_km2 == pytest.approx(0.01)
    assert res.water_loss_km2 == pytest.approx(0.01)
