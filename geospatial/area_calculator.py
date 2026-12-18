
import json
import rasterio
import numpy as np
from pathlib import Path

from geospatial.band_loader import load_spectral_bands
from geospatial.spectral_indices import calculate_all_indices
from geospatial.classification import classify_index

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_pixel_area(reference_path):
    """Calculate projected pixel area in square metres."""

    with rasterio.open(reference_path) as src:

        if src.crs is None:
            raise ValueError("Raster has no CRS.")

        if not src.crs.is_projected:
            raise ValueError("A projected CRS is required.")

        metres_per_unit = src.crs.linear_units_factor[1]

        pixel_area = (
            abs(src.transform.determinant)
            * metres_per_unit ** 2
        )

        if not np.isfinite(pixel_area) or pixel_area <= 0:
            raise ValueError("Invalid pixel area.")

    return float(pixel_area)


def calculate_area(
    index,
    pixel_area,
    threshold,
    category
):
    """Calculate estimated area above an index threshold."""

    valid_mask, detected_mask = classify_index(
    index,
    threshold
)

    total_pixels = int(valid_mask.size)
    valid_pixels = int(np.count_nonzero(valid_mask))
    invalid_pixels = total_pixels - valid_pixels

    detected_pixels = int(
        np.count_nonzero(detected_mask)
    )

    area_m2 = detected_pixels * pixel_area

    coverage = (
        detected_pixels / valid_pixels * 100
        if valid_pixels > 0 else None
    )

    return {
        "category": category,
        "threshold": float(threshold),
        "total_pixels": total_pixels,
        "valid_pixels": valid_pixels,
        "invalid_pixels": invalid_pixels,
        "detected_pixels": detected_pixels,
        "pixel_area_m2": float(pixel_area),
        "estimated_area_m2": float(area_m2),
        "estimated_area_hectares": float(area_m2 / 10_000),
        "estimated_area_km2": float(area_m2 / 1_000_000),
        "coverage_percent": coverage,
        "valid_area_km2": float(
            valid_pixels * pixel_area / 1_000_000
        ),
        "method": "Spectral index thresholding",
        "cloud_mask_applied": False
    }


def calculate_water_area(
    ndwi,
    pixel_area,
    threshold=0.0
):
    """Estimate potential surface water area."""

    return calculate_area(
        ndwi,
        pixel_area,
        threshold,
        "Potential surface water"
    )


def calculate_vegetation_area(
    ndvi,
    pixel_area,
    threshold=0.3
):
    """Estimate vegetation area."""

    return calculate_area(
        ndvi,
        pixel_area,
        threshold,
        "Potential vegetation"
    )


def calculate_builtup_area(
    ndbi,
    pixel_area,
    threshold=0.2
):
    """Estimate potential built-up area."""

    return calculate_area(
        ndbi,
        pixel_area,
        threshold,
        "Potential built-up area"
    )


def calculate_all_areas(
    indices,
    pixel_area,
    water_threshold=0.0,
    vegetation_threshold=0.3,
    builtup_threshold=0.2
):
    """Calculate all supported area estimates."""

    return {
        "water": calculate_water_area(
            indices["NDWI"],
            pixel_area,
            water_threshold
        ),
        "vegetation": calculate_vegetation_area(
            indices["NDVI"],
            pixel_area,
            vegetation_threshold
        ),
        "builtup": calculate_builtup_area(
            indices["NDBI"],
            pixel_area,
            builtup_threshold
        )
    }


def save_area_report(results, output_path):
    """Save analytical results as JSON."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            indent=4,
            allow_nan=False
        )

    return output_path


if __name__ == "__main__":

    print("=" * 55)
    print("       ANANTAGEOVISION AI")
    print("       Geospatial Area Analysis")
    print("=" * 55)

    data_dir = PROJECT_ROOT / "data" / "raw"

    reference_path = data_dir / "B03.tiff"

    print("Loading spectral bands...")

    bands = load_spectral_bands(data_dir)

    print("Calculating spectral indices...")

    indices = calculate_all_indices(bands)

    pixel_area = get_pixel_area(reference_path)

    print(f"Pixel area: {pixel_area:.4f} m2")

    results = calculate_all_areas(
        indices,
        pixel_area
    )

    for name, result in results.items():

        print(f"\n{name.upper()} ANALYSIS")
        print("-" * 40)

        print(json.dumps(
            result,
            indent=4,
            allow_nan=False
        ))

    output_path = (
        PROJECT_ROOT
        / "outputs"
        / "area_report.json"
    )

    save_area_report(results, output_path)

    print("\nReport saved:", output_path)
    print("Area analysis completed successfully.")
