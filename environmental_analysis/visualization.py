"""Headless Matplotlib visualization helpers for environmental rasters."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np


def save_sar_water_overview(
    sar_db: np.ndarray,
    water_mask: np.ndarray,
    output_path: str | Path,
    *,
    title: str = "SAR Backscatter & Surface Water Mask",
    vmin: float = -25.0,
    vmax: float = 5.0,
) -> Path:
    """Save side-by-side SAR dB raster and classified water mask PNG."""

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), constrained_layout=True)

    masked_sar = np.ma.masked_invalid(sar_db)
    im0 = axes[0].imshow(masked_sar, cmap="gray", vmin=vmin, vmax=vmax)
    axes[0].set_title("SAR Backscatter (dB)")
    axes[0].set_axis_off()
    fig.colorbar(im0, ax=axes[0], fraction=0.046, pad=0.04)

    display_mask = np.where(water_mask == 255, 2, water_mask)
    cmap = ListedColormap(["#c8b594", "#1f78b4", "#e0e0e0"])
    axes[1].imshow(display_mask, cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
    axes[1].set_title("Water Mask (Blue=Water, Tan=Land, Gray=NoData)")
    axes[1].set_axis_off()

    fig.suptitle(title, fontsize=12)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def save_rgb_quicklook(
    rgb_bands: np.ndarray,
    output_path: str | Path,
    *,
    valid_mask: np.ndarray | None = None,
    title: str = "Optical RGB Quicklook",
) -> Path:
    """Save a 3-band (3, H, W) optical raster quicklook PNG."""

    if rgb_bands.ndim != 3 or rgb_bands.shape[0] != 3:
        raise ValueError(f"Expected (3, H, W) RGB array, got {rgb_bands.shape}")

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    rgb = np.transpose(rgb_bands.astype(np.float32), (1, 2, 0))
    if rgb.max() > 1.0:
        rgb = np.clip(rgb / 255.0, 0.0, 1.0)
    if valid_mask is not None:
        alpha = np.where(valid_mask, 1.0, 0.15).astype(np.float32)
        rgba = np.dstack([rgb, alpha])
        display = rgba
    else:
        display = rgb

    fig, ax = plt.subplots(figsize=(6.5, 5.5), constrained_layout=True)
    ax.imshow(display)
    ax.set_title(title)
    ax.set_axis_off()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def save_change_map(
    change_code: np.ndarray,
    output_path: str | Path,
    *,
    title: str = "Temporal Surface Water Change",
) -> Path:
    """Save temporal surface water change map (0=land, 1=water, 2=gain, 3=loss, 255=nodata)."""

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    display = np.where(change_code == 255, 4, change_code)
    cmap = ListedColormap(["#d9d0be", "#1f78b4", "#2ca02c", "#d62728", "#efefef"])

    fig, ax = plt.subplots(figsize=(6.8, 5.4), constrained_layout=True)
    ax.imshow(display, cmap=cmap, vmin=0, vmax=4, interpolation="nearest")
    ax.set_title(f"{title}\n(Blue=Persistent, Green=Gain, Red=Loss, Gray=NoData)")
    ax.set_axis_off()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
