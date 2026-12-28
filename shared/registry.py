"""File-backed environmental dataset registry with uniqueness and integrity checks."""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from shared.integrity import IntegrityCheckResult, verify_file_integrity
from shared.schemas import RasterDatasetMeta


class DatasetRegistryDocument(BaseModel):
    """Persistent registry of environmental raster dataset metadata."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"
    datasets: list[RasterDatasetMeta] = Field(default_factory=list)


class DatasetRegistryStore:
    """Manage dataset registration, uniqueness, lookup, and integrity verification."""

    def __init__(self, registry_path: str | Path) -> None:
        self.registry_path = Path(registry_path)
        self._datasets: dict[str, RasterDatasetMeta] = {}
        if self.registry_path.is_file():
            self.load()

    def load(self) -> list[RasterDatasetMeta]:
        raw = json.loads(self.registry_path.read_text(encoding="utf-8"))
        doc = DatasetRegistryDocument.model_validate(raw)
        seen: set[str] = set()
        self._datasets.clear()
        for item in doc.datasets:
            if item.dataset_id in seen:
                raise ValueError(
                    f"Duplicate dataset_id in registry: {item.dataset_id}"
                )
            seen.add(item.dataset_id)
            self._datasets[item.dataset_id] = item
        return self.list_datasets()

    def save(self) -> None:
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        doc = DatasetRegistryDocument(
            datasets=list(self._datasets.values())
        )
        tmp_path = self.registry_path.with_suffix(".tmp")
        tmp_path.write_text(
            doc.model_dump_json(indent=2),
            encoding="utf-8",
        )
        tmp_path.replace(self.registry_path)

    def register(
        self,
        metadata: RasterDatasetMeta,
        *,
        overwrite: bool = False,
    ) -> RasterDatasetMeta:
        if not overwrite and metadata.dataset_id in self._datasets:
            raise ValueError(
                f"Dataset already registered: {metadata.dataset_id}"
            )
        self._datasets[metadata.dataset_id] = metadata
        return metadata

    def get(self, dataset_id: str) -> RasterDatasetMeta:
        if dataset_id not in self._datasets:
            raise KeyError(f"Dataset not found: {dataset_id}")
        return self._datasets[dataset_id]

    def list_datasets(self) -> list[RasterDatasetMeta]:
        return list(self._datasets.values())

    def verify_integrity(
        self,
        dataset_id: str,
        *,
        base_dir: str | Path = ".",
    ) -> IntegrityCheckResult:
        meta = self.get(dataset_id)
        candidate = Path(meta.source_path)
        if not candidate.is_absolute():
            candidate = Path(base_dir) / candidate
        return verify_file_integrity(candidate, meta.provenance.sha256)
