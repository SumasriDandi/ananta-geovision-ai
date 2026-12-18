import numpy as np
import rasterio

from rasterio.warp import (
    calculate_default_transform,
    reproject,
    Resampling,
    transform_bounds
)

from matplotlib import colormaps
from rasterio.transform import array_bounds
from PIL import Image


def get_geographic_bounds(raster_path):

    with rasterio.open(raster_path) as src:

        west, south, east, north = transform_bounds(
            src.crs,
            "EPSG:4326",
            *src.bounds
        )

    return [
        [south, west],
        [north, east]
    ]


def reproject_raster(raster_path, categorical=False):

    with rasterio.open(raster_path) as src:

        transform, width, height = (
            calculate_default_transform(
                src.crs,
                "EPSG:4326",
                src.width,
                src.height,
                *src.bounds
            )
        )

        source = (
            src.read(1, masked=True)
            .astype(np.float32)
            .filled(np.nan)
        )

        destination = np.full(
            (height, width),
            np.nan,
            dtype=np.float32
        )

        reproject(
            source=source,
            destination=destination,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=np.nan,
            dst_transform=transform,
            dst_crs="EPSG:4326",
            dst_nodata=np.nan,
            resampling=(
                Resampling.nearest
                if categorical
                else Resampling.bilinear
            )
        )

        west, south, east, north = (
            rasterio.transform.array_bounds(
                height,
                width,
                transform
            )
        )

    bounds = [
        [south, west],
        [north, east]
    ]

    return destination, bounds


def create_index_overlay(
    raster_path,
    cmap_name,
    vmin=-1,
    vmax=1
):

    data, bounds = reproject_raster(raster_path)

    valid = np.isfinite(data)

    normalized = np.zeros_like(data)

    normalized[valid] = np.clip(
        (data[valid] - vmin) / (vmax - vmin),
        0,
        1
    )

    cmap = colormaps[cmap_name]

    rgba = (cmap(normalized) * 255).astype(np.uint8)

    rgba[~valid, 3] = 0

    return rgba, bounds


def create_mask_overlay(raster_path, color):

    data, bounds = reproject_raster(
        raster_path,
        categorical=True
    )

    rgba = np.zeros(
        (*data.shape, 4),
        dtype=np.uint8
    )

    detected = np.isfinite(data) & (data == 1)

    rgba[detected] = [
        color[0],
        color[1],
        color[2],
        210
    ]

    return rgba, bounds
def create_rgb_overlay(image_path, reference_path):

    with rasterio.open(reference_path) as src:

        rgb = np.asarray(
            Image.open(image_path).convert("RGB")
        )

        if rgb.shape[:2] != (src.height, src.width):
            raise ValueError(
                "RGB image dimensions do not match reference raster."
            )

        transform, width, height = calculate_default_transform(
            src.crs,
            "EPSG:4326",
            src.width,
            src.height,
            *src.bounds
        )

        destination = np.zeros(
            (height, width, 4),
            dtype=np.uint8
        )

        for channel in range(3):

            reproject(
                source=rgb[:, :, channel],
                destination=destination[:, :, channel],
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=transform,
                dst_crs="EPSG:4326",
                resampling=Resampling.bilinear
            )

        alpha = np.full(
            (src.height, src.width),
            255,
            dtype=np.uint8
        )

        reproject(
            source=alpha,
            destination=destination[:, :, 3],
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=transform,
            dst_crs="EPSG:4326",
            dst_nodata=0,
            resampling=Resampling.nearest
        )

        west, south, east, north = array_bounds(
            height,
            width,
            transform
        )

        bounds = [
            [south, west],
            [north, east]
        ]

    return destination, bounds

SCL_COLORS = {
    0: (0, 0, 0),
    1: (255, 0, 0),
    2: (47, 47, 47),
    3: (100, 50, 0),
    4: (0, 160, 0),
    5: (255, 230, 90),
    6: (0, 0, 255),
    7: (128, 128, 128),
    8: (192, 192, 192),
    9: (255, 255, 255),
    10: (100, 200, 255),
    11: (255, 150, 255)
}


def create_scl_overlay(file_path):

    with rasterio.open(file_path) as src:

        source = src.read(1)

        transform, width, height = calculate_default_transform(
            src.crs,
            "EPSG:4326",
            src.width,
            src.height,
            *src.bounds
        )

        destination = np.full(
            (height, width),
            255,
            dtype=np.uint8
        )

        reproject(
            source=source,
            destination=destination,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=transform,
            dst_crs="EPSG:4326",
            src_nodata=src.nodata,
            dst_nodata=255,
            resampling=Resampling.nearest
        )

        rgba = np.zeros(
            (height, width, 4),
            dtype=np.uint8
        )

        for class_id, color in SCL_COLORS.items():

            mask = destination == class_id

            rgba[mask, :3] = color
            rgba[mask, 3] = 220

        west, south, east, north = array_bounds(
            height,
            width,
            transform
        )

        bounds = [
            [south, west],
            [north, east]
        ]

    return rgba, bounds