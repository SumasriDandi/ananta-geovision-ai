
import rasterio
import numpy as np
import json
from pathlib import Path


# Locate the project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def inspect_raster(file_path):
    """
    Inspect a satellite raster and return structured metadata,
    first-band statistics, pixel validity and projected area.

    Parameters:
        file_path (str or Path): Path to the raster file.

    Returns:
        dict: Raster metadata and statistical information.
    """

    # Validate the file path
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Raster file not found: {file_path}")

    with rasterio.open(file_path) as src:

        # 1. Read the first spectral band
        band = src.read(1, masked=True)

        # Exclude NaN and infinite values
        band = np.ma.masked_invalid(band)

        # 2. Calculate pixel validity
        total_pixels = int(band.size)
        valid_pixels = int(band.count())
        invalid_pixels = total_pixels - valid_pixels

        has_data = valid_pixels > 0

        valid_coverage = (
            valid_pixels / total_pixels * 100
            if total_pixels > 0 else 0.0
        )

        # Handle non-finite NoData values for JSON compatibility
        nodata = src.nodata

        if nodata is not None and not np.isfinite(nodata):
            nodata = str(nodata)

        # 3. Extract raster metadata
        info = {
            "file_name": file_path.name,
            "width": src.width,
            "height": src.height,
            "band_count": src.count,

            "crs": src.crs.to_string() if src.crs else None,
            "transform": list(src.transform)[:6],
            "resolution": list(src.res),
            "dtypes": list(src.dtypes),
            "nodata": nodata,
            "shape": list(band.shape),

            # Geographical extent
            "bounds": {
                "left": src.bounds.left,
                "bottom": src.bounds.bottom,
                "right": src.bounds.right,
                "top": src.bounds.top,
            },

            # 4. First-band statistics
            "min": float(band.min()) if has_data else None,
            "max": float(band.max()) if has_data else None,
            "mean": float(band.mean()) if has_data else None,
            "std": float(band.std()) if has_data else None,

            # 5. Pixel statistics
            "total_pixels": total_pixels,
            "valid_pixels": valid_pixels,
            "invalid_pixels": invalid_pixels,
            "valid_coverage_percent": valid_coverage,

            # 6. Area information
            "pixel_area_m2": None,
            "footprint_km2": None,
            "valid_area_km2": None,
        }

        # 7. Calculate projected geographical area
        if src.crs and src.crs.is_projected:

            # Convert coordinate units to metres
            metres_per_unit = src.crs.linear_units_factor[1]

            # Affine determinant supports rotated rasters
            pixel_area = (
                abs(src.transform.determinant)
                * metres_per_unit ** 2
            )

            # Area calculations
            info["pixel_area_m2"] = float(pixel_area)

            info["footprint_km2"] = float(
                pixel_area * total_pixels / 1_000_000
            )

            info["valid_area_km2"] = float(
                pixel_area * valid_pixels / 1_000_000
            )

    return info


# 8. Execute the module independently
if __name__ == "__main__":

    file_path = PROJECT_ROOT / "data" / "raw" / "B03.tiff"

    result = inspect_raster(file_path)

    print("\n" + "=" * 55)
    print("       ANANTAGEOVISION AI")
    print("       Satellite Raster Inspection")
    print("=" * 55)

    print(json.dumps(result, indent=4, allow_nan=False))

    print("=" * 55)
    print("Raster inspection completed successfully.")
