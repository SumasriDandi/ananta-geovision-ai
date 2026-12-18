
import json
import rasterio
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SCL_PALETTE = {
    (0, 0, 0): 0,
    (255, 0, 0): 1,
    (47, 47, 47): 2,
    (100, 50, 0): 3,
    (0, 160, 0): 4,
    (255, 230, 90): 5,
    (0, 0, 255): 6,
    (128, 128, 128): 7,
    (192, 192, 192): 8,
    (255, 255, 255): 9,
    (100, 200, 255): 10,
    (255, 150, 255): 11
}

VALID_CLASSES = (4, 5, 6)


def load_scl(file_path, reference_path):
    """Load raw SCL or decode a visualised SCL raster."""

    with rasterio.open(reference_path) as ref:
        with rasterio.open(file_path) as src:

            if (
                src.shape != ref.shape
                or src.crs != ref.crs
                or not src.transform.almost_equals(ref.transform)
            ):
                raise ValueError(
                    "SCL and spectral bands are not aligned."
                )

            data = src.read(masked=True)

    scl = np.full(data.shape[1:], 255, dtype=np.uint8)

    if data.shape[0] == 1:

        band = data[0].astype(np.float32).filled(np.nan)

        for code in range(12):
            scl[band == code] = code

    elif data.shape[0] == 3:

        rgb = data.astype(np.float32).filled(np.nan)

        if not np.any(np.isfinite(rgb)):
            raise ValueError("SCL contains no valid values.")

        if np.nanmax(rgb) <= 1.00001:
            rgb = rgb * 255

        rgb = np.moveaxis(rgb, 0, -1)

        for color, code in SCL_PALETTE.items():

            matches = np.all(
                np.isclose(rgb, color, atol=0.01, rtol=0),
                axis=-1
            )

            scl[matches] = code

    else:
        raise ValueError("Unsupported SCL raster format.")

    unknown_pixels = int(np.count_nonzero(scl == 255))

    if unknown_pixels:
        print(
            f"Warning: {unknown_pixels:,} unknown or "
            "missing SCL pixels will be excluded."
        )

    return scl


def create_valid_mask(scl):
    """Retain vegetation, non-vegetated land and water."""

    return np.isin(scl, VALID_CLASSES)


def apply_cloud_mask(bands, valid_mask):
    """Apply SCL quality masking to all spectral bands."""

    masked_bands = {}

    for name, band in bands.items():

        if band.shape != valid_mask.shape:
            raise ValueError(f"Mask shape mismatch: {name}")

        combined_mask = (
            np.ma.getmaskarray(band)
            | ~valid_mask
        )

        masked_bands[name] = np.ma.masked_invalid(
            np.ma.array(band, mask=combined_mask)
        )

    return masked_bands


def calculate_cloud_statistics(scl):

    total = int(scl.size)

    valid = int(
        np.count_nonzero(create_valid_mask(scl))
    )

    clouds = int(
        np.count_nonzero(np.isin(scl, [8, 9, 10]))
    )

    shadows = int(np.count_nonzero(scl == 3))

    excluded = total - valid

    return {
        "total_pixels": total,
        "valid_pixels": valid,
        "excluded_pixels": excluded,
        "cloud_pixels": clouds,
        "cloud_shadow_pixels": shadows,
        "unknown_pixels": int(np.count_nonzero(scl == 255)),
        "cloud_coverage_percent": clouds / total * 100,
        "valid_coverage_percent": valid / total * 100,
        "excluded_coverage_percent": excluded / total * 100,
        "retained_scl_classes": list(VALID_CLASSES)
    }


def save_scl_raster(scl, reference_path, output_path):

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with rasterio.open(reference_path) as src:
        profile = src.profile.copy()

    profile.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=255,
        compress="deflate"
    )

    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(scl, 1)


if __name__ == "__main__":

    data_dir = PROJECT_ROOT / "data" / "raw"

    reference_path = data_dir / "B03.tiff"

    scl_path = data_dir / "Scene_classification.tiff"

    print("ANANTAGEOVISION AI - Cloud Masking Engine")

    scl = load_scl(scl_path, reference_path)

    stats = calculate_cloud_statistics(scl)

    print(json.dumps(stats, indent=4))

    output_path = (
        PROJECT_ROOT / "outputs" / "geotiffs" / "scl.tif"
    )

    save_scl_raster(scl, reference_path, output_path)

    print("\nSCL raster saved:", output_path)
    print("Cloud masking engine completed successfully.")
