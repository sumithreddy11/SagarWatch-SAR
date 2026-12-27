"""Streaming file integrity verification helpers."""

import hashlib
import re
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


DEFAULT_CHUNK_SIZE_BYTES = 8 * 1024 * 1024
_SHA256_PATTERN = re.compile(r"^[0-9a-fA-F]{64}$")


class IntegrityCheckResult(BaseModel):
    """Structured result of verifying a local file against SHA-256."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    file_path: str = Field(min_length=1)
    exists: bool
    expected_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    actual_sha256: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{64}$",
    )
    size_bytes: int | None = Field(default=None, ge=0)
    matches: bool
    reason: str = Field(min_length=1)


def compute_sha256(
    path: str | Path,
    chunk_size: int = DEFAULT_CHUNK_SIZE_BYTES,
) -> str:
    """Compute lowercase hexadecimal SHA-256 digest using bounded memory."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")

    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)

    return digest.hexdigest()


def verify_file_integrity(
    path: str | Path,
    expected_sha256: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE_BYTES,
) -> IntegrityCheckResult:
    """Verify a local file against an expected SHA-256 digest."""

    if not _SHA256_PATTERN.match(expected_sha256):
        raise ValueError(
            "expected_sha256 must be a 64-character hexadecimal SHA-256 digest"
        )

    normalized_expected = expected_sha256.lower()
    file_path = Path(path)

    if not file_path.is_file():
        return IntegrityCheckResult(
            file_path=str(file_path),
            exists=False,
            expected_sha256=normalized_expected,
            actual_sha256=None,
            size_bytes=None,
            matches=False,
            reason="missing_file",
        )

    actual_digest = compute_sha256(file_path, chunk_size=chunk_size)
    size_bytes = file_path.stat().st_size
    matches = actual_digest == normalized_expected

    return IntegrityCheckResult(
        file_path=str(file_path),
        exists=True,
        expected_sha256=normalized_expected,
        actual_sha256=actual_digest,
        size_bytes=size_bytes,
        matches=matches,
        reason="ok" if matches else "checksum_mismatch",
    )
