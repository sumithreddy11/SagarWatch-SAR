"""File-backed environmental analysis results store."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


_RUN_ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,80}$")


class AnalysisRunRecord(BaseModel):
    """Persisted record for a completed environmental analysis run."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,80}$")
    created_at: str
    mode: str
    is_synthetic: bool
    summary: dict[str, Any]
    metrics: dict[str, Any] = Field(default_factory=dict)
    artifacts: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class ResultsStore:
    """Atomic JSON storage for environmental analysis run records."""

    def __init__(self, root_dir: str | Path) -> None:
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def _record_path(self, run_id: str) -> Path:
        if not _RUN_ID_PATTERN.match(run_id):
            raise ValueError(f"Invalid run_id format: {run_id!r}")
        return self.root_dir / f"{run_id}.json"

    def save_run(
        self,
        run_id: str,
        *,
        mode: str,
        is_synthetic: bool,
        summary: dict[str, Any],
        metrics: dict[str, Any] | None = None,
        artifacts: list[str] | None = None,
        limitations: list[str] | None = None,
    ) -> AnalysisRunRecord:
        record = AnalysisRunRecord(
            run_id=run_id,
            created_at=datetime.now(timezone.utc).isoformat(),
            mode=mode,
            is_synthetic=is_synthetic,
            summary=summary,
            metrics=metrics or {},
            artifacts=artifacts or [],
            limitations=limitations or [],
        )
        target = self._record_path(run_id)
        tmp = target.with_suffix(".tmp")
        tmp.write_text(record.model_dump_json(indent=2), encoding="utf-8")
        tmp.replace(target)
        return record

    def get_run(self, run_id: str) -> AnalysisRunRecord:
        target = self._record_path(run_id)
        if not target.is_file():
            raise KeyError(f"Run not found: {run_id}")
        return AnalysisRunRecord.model_validate_json(
            target.read_text(encoding="utf-8")
        )

    def list_runs(self) -> list[AnalysisRunRecord]:
        records: list[AnalysisRunRecord] = []
        for path in sorted(self.root_dir.glob("*.json")):
            records.append(
                AnalysisRunRecord.model_validate_json(
                    path.read_text(encoding="utf-8")
                )
            )
        return records
