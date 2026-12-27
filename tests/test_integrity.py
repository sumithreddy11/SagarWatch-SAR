"""Tests for streaming SHA-256 file integrity verification."""

import hashlib
from pathlib import Path

import pytest

from shared.integrity import (
    IntegrityCheckResult,
    compute_sha256,
    verify_file_integrity,
)


def test_compute_sha256_matches_stdlib_single_and_multi_chunk(tmp_path: Path):
    payload = b"SagarWatch-SAR" * 5000
    target = tmp_path / "sample.bin"
    target.write_bytes(payload)

    expected = hashlib.sha256(payload).hexdigest()
    assert compute_sha256(target) == expected
    assert compute_sha256(target, chunk_size=1024) == expected


def test_compute_sha256_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        compute_sha256(tmp_path / "does_not_exist.tif")


def test_compute_sha256_rejects_non_positive_chunk_size(tmp_path: Path):
    target = tmp_path / "sample.bin"
    target.write_bytes(b"abc")
    with pytest.raises(ValueError, match="chunk_size"):
        compute_sha256(target, chunk_size=0)


def test_verify_file_integrity_match(tmp_path: Path):
    payload = b"coastal-water-test"
    target = tmp_path / "scene.tif"
    target.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest().upper()

    result = verify_file_integrity(target, digest)
    assert isinstance(result, IntegrityCheckResult)
    assert result.exists is True
    assert result.matches is True
    assert result.reason == "ok"
    assert result.expected_sha256 == digest.lower()
    assert result.actual_sha256 == digest.lower()
    assert result.size_bytes == len(payload)


def test_verify_file_integrity_mismatch(tmp_path: Path):
    target = tmp_path / "scene.tif"
    target.write_bytes(b"actual-content")
    wrong_digest = "0" * 64

    result = verify_file_integrity(target, wrong_digest)
    assert result.exists is True
    assert result.matches is False
    assert result.reason == "checksum_mismatch"
    assert result.actual_sha256 != wrong_digest
    assert result.size_bytes == len(b"actual-content")


def test_verify_file_integrity_missing_file(tmp_path: Path):
    missing = tmp_path / "missing.tif"
    expected = "a" * 64

    result = verify_file_integrity(missing, expected)
    assert result.exists is False
    assert result.matches is False
    assert result.reason == "missing_file"
    assert result.actual_sha256 is None
    assert result.size_bytes is None


def test_verify_file_integrity_rejects_invalid_expected_digest(tmp_path: Path):
    target = tmp_path / "scene.tif"
    target.write_bytes(b"abc")
    with pytest.raises(ValueError, match="SHA-256"):
        verify_file_integrity(target, "not-a-valid-hash")
