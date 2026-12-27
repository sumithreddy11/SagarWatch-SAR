
"""Memory-efficient raster tiling for offline research."""

from dataclasses import dataclass
from pathlib import Path
from collections.abc import Iterator

import numpy as np
import rasterio

from affine import Affine
from rasterio.crs import CRS
from rasterio.windows import Window

from shared.config import TilingConfig


@dataclass
class RasterTile:
    """A raster window and its spatial metadata."""

    data: np.ma.MaskedArray
    window: Window
    transform: Affine
    crs: CRS | None


def axis_offsets(
    length: int,
    tile_size: int,
    stride: int,
) -> Iterator[int]:
    """Generate offsets while covering the full axis."""

    offset = 0

    while offset < length:
        yield offset

        if offset + tile_size >= length:
            break

        offset += stride


def generate_windows(
    width: int,
    height: int,
    config: TilingConfig,
) -> Iterator[Window]:
    """Generate overlapping windows across a raster."""

    if width <= 0 or height <= 0:
        raise ValueError(
            "Raster dimensions must be positive"
        )

    size = config.tile_size_px
    stride = config.stride_px

    for row in axis_offsets(height, size, stride):
        for col in axis_offsets(width, size, stride):

            window_width = min(size, width - col)
            window_height = min(size, height - row)

            yield Window(
                col_off=col,
                row_off=row,
                width=window_width,
                height=window_height,
            )


def iter_raster_tiles(
    path: str | Path,
    config: TilingConfig,
) -> Iterator[RasterTile]:
    """Read raster windows without loading the full image."""

    with rasterio.open(path) as dataset:

        for window in generate_windows(
            dataset.width,
            dataset.height,
            config,
        ):
            data = dataset.read(
                window=window,
                masked=True,
            )

            yield RasterTile(
                data=data,
                window=window,
                transform=dataset.window_transform(
                    window
                ),
                crs=dataset.crs,
            )
