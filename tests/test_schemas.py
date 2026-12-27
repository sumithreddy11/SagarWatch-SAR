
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
