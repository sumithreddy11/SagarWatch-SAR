"""Reproducible spatial-block ML water segmentation (NumPy + SciPy, JSON export)."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter


@dataclass(frozen=True)
class SpatialBlockSplit:
    """Non-overlapping spatial train/val/test masks to prevent data leakage."""

    train_mask: np.ndarray
    val_mask: np.ndarray
    test_mask: np.ndarray


def build_spatial_block_split(
    shape: tuple[int, int],
    *,
    train_fraction: float = 0.6,
    val_fraction: float = 0.2,
    axis: str = "cols",
) -> SpatialBlockSplit:
    """Split a 2D raster along non-overlapping row or column blocks."""

    if axis not in ("rows", "cols"):
        raise ValueError("axis must be 'rows' or 'cols'")
    dim = shape[0] if axis == "rows" else shape[1]
    if len(shape) != 2 or shape[0] <= 0 or shape[1] <= 0 or dim < 3:
        raise ValueError("Raster shape must be 2D with at least 3 pixels along split axis")
    if train_fraction <= 0 or val_fraction <= 0 or (train_fraction + val_fraction) >= 1.0:
        raise ValueError("Split fractions must be positive and sum to less than 1.0")

    train_end = max(1, int(round(dim * train_fraction)))
    val_end = min(dim - 1, max(train_end + 1, int(round(dim * (train_fraction + val_fraction)))))

    train_mask = np.zeros(shape, dtype=bool)
    val_mask = np.zeros(shape, dtype=bool)
    test_mask = np.zeros(shape, dtype=bool)

    if axis == "rows":
        train_mask[:train_end, :] = True
        val_mask[train_end:val_end, :] = True
        test_mask[val_end:, :] = True
    else:
        train_mask[:, :train_end] = True
        val_mask[:, train_end:val_end] = True
        test_mask[:, val_end:] = True
    return SpatialBlockSplit(train_mask=train_mask, val_mask=val_mask, test_mask=test_mask)


def extract_sar_features(
    sar_db: np.ndarray,
    *,
    valid_mask: np.ndarray | None = None,
    window_size: int = 3,
) -> tuple[np.ndarray, np.ndarray]:
    """Build per-pixel features: [raw_db, local_mean_db, local_std_db].

    Uses valid-pixel normalized convolution so NoData pixels do not contaminate
    neighboring spatial means or standard deviations.
    """

    arr = np.asarray(sar_db, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D SAR raster, got shape {arr.shape}")
    if window_size < 1 or window_size % 2 == 0:
        raise ValueError("window_size must be a positive odd integer")

    valid = np.isfinite(arr)
    if valid_mask is not None:
        if valid_mask.shape != arr.shape:
            raise ValueError("valid_mask shape must match raster shape")
        valid &= np.asarray(valid_mask, dtype=bool)

    filled = np.where(valid, arr, 0.0)
    weights = valid.astype(np.float64)
    w_sum = uniform_filter(weights, size=window_size, mode="nearest")
    safe_w = np.where(w_sum > 1e-12, w_sum, 1.0)

    local_mean = uniform_filter(filled, size=window_size, mode="nearest") / safe_w
    local_sq = uniform_filter(filled * filled, size=window_size, mode="nearest") / safe_w
    local_var = np.maximum(local_sq - local_mean * local_mean, 0.0)
    local_std = np.sqrt(local_var)

    features = np.stack([filled, local_mean, local_std], axis=-1)
    return features, valid


class LogisticWaterSegmenter:
    """Deterministic L2-regularized logistic regression water segmenter with JSON export."""

    def __init__(
        self,
        *,
        weights: np.ndarray | None = None,
        bias: float = 0.0,
        feature_mean: np.ndarray | None = None,
        feature_std: np.ndarray | None = None,
        threshold: float = 0.5,
    ) -> None:
        self.weights = weights
        self.bias = float(bias)
        self.feature_mean = feature_mean
        self.feature_std = feature_std
        self.threshold = float(threshold)

    @staticmethod
    def _sigmoid(z: np.ndarray) -> np.ndarray:
        clipped = np.clip(z, -40.0, 40.0)
        return 1.0 / (1.0 + np.exp(-clipped))

    def fit(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        train_mask: np.ndarray,
        *,
        learning_rate: float = 0.2,
        l2_reg: float = 1e-3,
        epochs: int = 250,
    ) -> dict[str, float]:
        if features.ndim != 3:
            raise ValueError("features must have shape (H, W, F)")
        if labels.shape != features.shape[:2] or train_mask.shape != features.shape[:2]:
            raise ValueError("labels and train_mask must match feature spatial shape")

        valid_train = train_mask & (labels != 255) & np.all(np.isfinite(features), axis=-1)
        X = features[valid_train]
        y = (labels[valid_train] == 1).astype(np.float64)
        if X.shape[0] == 0:
            raise ValueError("No valid training pixels available")

        mean = X.mean(axis=0)
        std = X.std(axis=0)
        std = np.where(std > 1e-8, std, 1.0)
        Xn = (X - mean) / std

        w = np.zeros(Xn.shape[1], dtype=np.float64)
        b = 0.0
        n = float(Xn.shape[0])

        for _ in range(epochs):
            probs = self._sigmoid(Xn @ w + b)
            err = probs - y
            grad_w = (Xn.T @ err) / n + l2_reg * w
            grad_b = float(err.mean())
            w -= learning_rate * grad_w
            b -= learning_rate * grad_b

        probs = self._sigmoid(Xn @ w + b)
        eps = 1e-12
        bce = -float(np.mean(y * np.log(probs + eps) + (1.0 - y) * np.log(1.0 - probs + eps)))

        self.weights = w
        self.bias = b
        self.feature_mean = mean
        self.feature_std = std
        return {"train_pixels": float(n), "train_bce_loss": bce}

    def predict_proba(self, features: np.ndarray) -> np.ndarray:
        if self.weights is None or self.feature_mean is None or self.feature_std is None:
            raise RuntimeError("Model must be fitted or loaded before inference")
        flat = features.reshape(-1, features.shape[-1])
        normed = (flat - self.feature_mean) / self.feature_std
        probs = self._sigmoid(normed @ self.weights + self.bias)
        return probs.reshape(features.shape[:2])

    def predict(
        self,
        features: np.ndarray,
        *,
        valid_mask: np.ndarray | None = None,
    ) -> np.ndarray:
        probs = self.predict_proba(features)
        valid = np.all(np.isfinite(features), axis=-1)
        if valid_mask is not None:
            valid &= np.asarray(valid_mask, dtype=bool)
        mask = np.full(probs.shape, 255, dtype=np.uint8)
        mask[valid & (probs < self.threshold)] = 0
        mask[valid & (probs >= self.threshold)] = 1
        return mask

    def export_json(self, output_path: str | Path) -> Path:
        if self.weights is None or self.feature_mean is None or self.feature_std is None:
            raise RuntimeError("Cannot export an unfitted model")
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "model_type": "logistic_water_segmenter",
            "schema_version": "1.0",
            "weights": self.weights.tolist(),
            "bias": self.bias,
            "feature_mean": self.feature_mean.tolist(),
            "feature_std": self.feature_std.tolist(),
            "threshold": self.threshold,
        }
        out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return out

    @classmethod
    def load_json(cls, path: str | Path) -> "LogisticWaterSegmenter":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if payload.get("model_type") != "logistic_water_segmenter":
            raise ValueError("Unsupported exported model type")
        return cls(
            weights=np.asarray(payload["weights"], dtype=np.float64),
            bias=float(payload["bias"]),
            feature_mean=np.asarray(payload["feature_mean"], dtype=np.float64),
            feature_std=np.asarray(payload["feature_std"], dtype=np.float64),
            threshold=float(payload["threshold"]),
        )
