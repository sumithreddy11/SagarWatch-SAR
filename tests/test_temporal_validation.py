"""Tests for Phase 4 multi-temporal Sentinel-2 alignment, calibration, and change."""

from pathlib import Path

import numpy as np
import pytest

from environmental_analysis.temporal import (
    apply_radiometric_calibration,
    build_common_clear_mask,
    compare_bitemporal_observations,
    convert_sentinel2_dn_to_reflectance,
    run_reflectance_sensitivity_analysis,
    verify_raster_pair_alignment,
)


def test_apply_radiometric_calibration_tracks_negative_boa_water():
    dn = np.array([[0.0, 400.0, 1500.0]])
    res = apply_radiometric_calibration(dn, scale=0.0001, offset=-0.1)
    assert np.isnan(res.reflectance[0, 0])
    assert res.reflectance[0, 1] == pytest.approx(-0.06)
    assert res.reflectance[0, 2] == pytest.approx(0.05)
    assert res.negative_reflectance_pixels == 1
    assert res.negative_reflectance_fraction == pytest.approx(0.5)


def test_build_common_clear_mask_excludes_clouds_and_shadows_on_either_date():
    scl_1 = np.array([[6, 8, 4], [3, 5, 0]], dtype=np.uint8)
    scl_2 = np.array([[6, 6, 9], [4, 5, 5]], dtype=np.uint8)
    common = build_common_clear_mask(scl_1, scl_2)
    expected = np.array([[True, False, False], [False, True, False]])
    assert np.array_equal(common, expected)


def test_compare_bitemporal_observations_quantifies_gain_and_ndvi_delta():
    b_t1 = {
        "B02": np.full((4, 4), 400.0),
        "B03": np.array([[500.0, 500.0, 400.0, 400.0]] * 4),
        "B04": np.full((4, 4), 300.0),
        "B08": np.array([[200.0, 200.0, 800.0, 800.0]] * 4),
    }
    b_t2 = {
        "B02": np.full((4, 4), 400.0),
        "B03": np.array([[500.0, 500.0, 500.0, 400.0]] * 4),
        "B04": np.full((4, 4), 300.0),
        "B08": np.array([[200.0, 200.0, 200.0, 900.0]] * 4),
    }
    scl = np.full((4, 4), 4, dtype=np.uint8)
    transform = (10.0, 0.0, 0.0, 0.0, -10.0, 40.0)

    metrics, _, _, _, _, _ = compare_bitemporal_observations(
        b_t1, scl, b_t2, scl, transform=transform, crs="EPSG:32645"
    )
    assert metrics.water_change.water_gain_pixels == 4
    assert metrics.water_change.water_loss_pixels == 0
    assert metrics.water_change.net_change_km2 == pytest.approx(4 * 100.0 / 1_000_000.0)


def test_reflectance_sensitivity_captures_dark_water_sign_flip_and_zero_clip():
    # Offset NOT applied (raw PB 04.00+): B03=500, B08=300 -> BOA=(-0.05, -0.07)
    b03 = np.array([[500.0, 1400.0], [500.0, 1400.0]])
    b08 = np.array([[300.0, 2500.0], [300.0, 2500.0]])
    valid = np.ones((2, 2), dtype=bool)
    res = run_reflectance_sensitivity_analysis(
        b03,
        b08,
        valid_mask=valid,
        scale=0.0001,
        offset=-0.1,
        boa_offset_applied=False,
        transform=(10.0, 0.0, 0.0, 0.0, -10.0, 20.0),
        crs="EPSG:32645",
    )
    assert res.clipped_boa_zero_denom_pixels == 2
    assert res.unclipped_vs_dn_iou == 0.0


def test_convert_sentinel2_dn_to_reflectance_metadata_cases():
    dn = np.array([[0.0, 383.0, 1500.0]])
    valid = np.array([[True, True, False]])

    # 1. Offset already applied (earthsearch:boa_offset_applied=True) + NoData preserved
    r_applied = convert_sentinel2_dn_to_reflectance(
        dn, scale=0.0001, offset=0.0, boa_offset_applied=True, valid_mask=valid
    )
    assert np.isnan(r_applied.reflectance[0, 0])  # DN == 0 -> NaN
    assert np.isnan(r_applied.reflectance[0, 2])  # valid_mask=False -> NaN
    assert r_applied.reflectance[0, 1] == pytest.approx(0.0383)

    # 2. Offset not applied
    r_raw = convert_sentinel2_dn_to_reflectance(
        dn, scale=0.0001, offset=-0.1, boa_offset_applied=False
    )
    assert r_raw.reflectance[0, 1] == pytest.approx(-0.0617)

    # 3. Missing metadata
    with pytest.raises(ValueError, match="Missing radiometric metadata"):
        convert_sentinel2_dn_to_reflectance(dn, boa_offset_applied=None)

    # 4. Conflicting metadata
    with pytest.raises(ValueError, match="Conflicting radiometric metadata"):
        convert_sentinel2_dn_to_reflectance(dn, offset=-0.1, boa_offset_applied=True)


@pytest.mark.skipif(
    not Path("data/raw/environmental/S2A_45QTB_20240302_0_L2A/B03.tif").is_file()
    or not Path("data/raw/environmental/S2A_45QTB_20241227_0_L2A/B03.tif").is_file(),
    reason="Both local Sentinel-2 L2A dates required",
)
def test_local_chilika_dates_are_spatially_aligned():
    d1 = Path("data/raw/environmental/S2A_45QTB_20240302_0_L2A")
    d2 = Path("data/raw/environmental/S2A_45QTB_20241227_0_L2A")
    for band in ("B02", "B03", "B04", "B08", "SCL"):
        crs, _ = verify_raster_pair_alignment(d1 / f"{band}.tif", d2 / f"{band}.tif")
        assert crs == "EPSG:32645"
