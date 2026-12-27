
import pytest
from pydantic import ValidationError

from shared.schemas import SarSceneMeta, SensorType


@pytest.fixture
def scene_data():
    return {
        "scene_id": "TEST_SCENE_001",
        "sensor": "EOS-04",
        "acquisition_time": "2025-01-01T06:00:00Z",
        "source_path": "data/raw/test.tif",
        "crs": "EPSG:32643",
        "width_px": 1000,
        "height_px": 1000,
        "pixel_spacing_x_m": 25.0,
        "pixel_spacing_y_m": 25.0,
    }


def test_valid_scene(scene_data):
    scene = SarSceneMeta(**scene_data)

    assert scene.sensor == SensorType.EOS_04
    assert scene.width_px == 1000


def test_invalid_width(scene_data):
    scene_data["width_px"] = -100

    with pytest.raises(ValidationError):
        SarSceneMeta(**scene_data)


def test_invalid_sensor(scene_data):
    scene_data["sensor"] = "Unknown"

    with pytest.raises(ValidationError):
        SarSceneMeta(**scene_data)


def test_missing_timezone(scene_data):
    scene_data["acquisition_time"] = "2025-01-01T06:00:00"

    with pytest.raises(ValidationError):
        SarSceneMeta(**scene_data)


def test_unexpected_field(scene_data):
    scene_data["unknown_field"] = True

    with pytest.raises(ValidationError):
        SarSceneMeta(**scene_data)

from shared.schemas import BoundingBox


def test_valid_bounding_box():
    box = BoundingBox(
        x_min=100,
        y_min=50,
        x_max=300,
        y_max=200,
    )

    assert box.width == 200
    assert box.height == 150
    assert box.area == 30000


def test_invalid_bounding_box_width():
    with pytest.raises(ValidationError):
        BoundingBox(
            x_min=300,
            y_min=50,
            x_max=100,
            y_max=200,
        )


def test_invalid_bounding_box_height():
    with pytest.raises(ValidationError):
        BoundingBox(
            x_min=100,
            y_min=200,
            x_max=300,
            y_max=50,
        )


def test_negative_bounding_box_coordinate():
    with pytest.raises(ValidationError):
        BoundingBox(
            x_min=-10,
            y_min=50,
            x_max=300,
            y_max=200,
        )

from shared.schemas import RawDetection


@pytest.fixture
def detection_data():
    return {
        "detection_id": "DET_001",
        "scene_id": "TEST_SCENE_001",
        "method": "test_detector",
        "bbox": {
            "x_min": 100,
            "y_min": 50,
            "x_max": 300,
            "y_max": 200,
        },
        "confidence": 0.85,
    }


def test_valid_detection(detection_data):
    detection = RawDetection(**detection_data)

    assert detection.detection_id == "DET_001"
    assert detection.confidence == 0.85


def test_nested_bounding_box(detection_data):
    detection = RawDetection(**detection_data)

    assert isinstance(detection.bbox, BoundingBox)
    assert detection.bbox.area == 30000


@pytest.mark.parametrize("score", [-0.1, 1.1])
def test_invalid_confidence(detection_data, score):
    detection_data["confidence"] = score

    with pytest.raises(ValidationError):
        RawDetection(**detection_data)


def test_invalid_nested_bbox(detection_data):
    detection_data["bbox"]["x_max"] = 50

    with pytest.raises(ValidationError):
        RawDetection(**detection_data)


def test_optional_confidence(detection_data):
    del detection_data["confidence"]

    detection = RawDetection(**detection_data)

    assert detection.confidence is None


def test_detection_serialization(detection_data):
    detection = RawDetection(**detection_data)

    restored = RawDetection.model_validate_json(
        detection.model_dump_json()
    )

    assert restored == detection



from shared.schemas import EvidenceTrace, ReviewStatus


@pytest.fixture
def evidence_data():
    return {
        "trace_id": "TRACE_001",
        "detection_id": "DET_001",
        "created_at": "2025-01-01T06:30:00Z",
        "observations": [
            "Synthetic image detection recorded"
        ],
        "limitations": [
            "No real-world validation performed"
        ],
    }


def test_valid_evidence_trace(evidence_data):
    trace = EvidenceTrace(**evidence_data)

    assert trace.trace_id == "TRACE_001"
    assert trace.detection_id == "DET_001"
    assert len(trace.observations) == 1


def test_default_review_status(evidence_data):
    trace = EvidenceTrace(**evidence_data)

    assert trace.review_status == ReviewStatus.PENDING


def test_invalid_review_status(evidence_data):
    evidence_data["review_status"] = "unknown"

    with pytest.raises(ValidationError):
        EvidenceTrace(**evidence_data)


def test_evidence_missing_timezone(evidence_data):
    evidence_data["created_at"] = "2025-01-01T06:30:00"

    with pytest.raises(ValidationError):
        EvidenceTrace(**evidence_data)


def test_independent_default_lists(evidence_data):
    del evidence_data["observations"]

    trace_a = EvidenceTrace(**evidence_data)
    trace_b = EvidenceTrace(**evidence_data)

    trace_a.observations.append("Test observation")

    assert len(trace_a.observations) == 1
    assert trace_b.observations == []


def test_evidence_serialization(evidence_data):
    trace = EvidenceTrace(**evidence_data)

    restored = EvidenceTrace.model_validate_json(
        trace.model_dump_json()
    )

    assert restored == trace


def test_empty_trace_id(evidence_data):
    evidence_data["trace_id"] = ""

    with pytest.raises(ValidationError):
        EvidenceTrace(**evidence_data)
