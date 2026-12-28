"""Tests for results store, REST API router, and scientific reports."""

from pathlib import Path

import pytest

from api.reporting import write_reports
from api.service import ApiService
from api.store import ResultsStore


def test_results_store_and_api_endpoints(tmp_path: Path):
    store = ResultsStore(tmp_path / "results")
    record = store.save_run(
        "run-001",
        mode="sar-demo",
        is_synthetic=True,
        summary={"water_area_km2": 1.25},
        metrics={"iou": 0.99},
        limitations=["Synthetic test data only."],
    )
    assert store.get_run("run-001").run_id == "run-001"

    service = ApiService(
        results_store=store,
        sensor_profiles_path=Path("configs/environmental_sensor_profiles.yaml"),
    )
    assert service.handle_get("/health")[0] == 200
    status, sensors = service.handle_get("/api/v1/sensors")
    assert status == 200 and "sentinel_2" in sensors["sensors"]
    status, runs = service.handle_get("/api/v1/results")
    assert status == 200 and runs["count"] == 1
    status, single = service.handle_get("/api/v1/results/run-001")
    assert status == 200 and single["run_id"] == "run-001"
    assert service.handle_get("/api/v1/results/missing")[0] == 404
    assert service.handle_get("/api/v1/results/..%2Fsecret")[0] == 400
    assert service.handle_get("/unknown")[0] == 404

    md_path, html_path = write_reports(record, tmp_path / "reports", image_rel_paths=["img.png"])
    assert "synthetic software verification" in md_path.read_text(encoding="utf-8")
    assert "SYNTHETIC SOFTWARE VERIFICATION" in html_path.read_text(encoding="utf-8")


def test_results_store_rejects_invalid_run_id(tmp_path: Path):
    store = ResultsStore(tmp_path / "results")
    with pytest.raises(ValueError, match="run_id"):
        store.save_run("../bad", mode="test", is_synthetic=True, summary={})
