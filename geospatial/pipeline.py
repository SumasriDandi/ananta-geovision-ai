
import json
import rasterio
from pathlib import Path

from geospatial.band_loader import load_spectral_bands

from geospatial.cloud_mask import (
    load_scl,
    create_valid_mask,
    apply_cloud_mask,
    calculate_cloud_statistics,
    save_scl_raster
)

from geospatial.spectral_indices import (
    calculate_all_indices,
    index_statistics
)

from geospatial.area_calculator import (
    get_pixel_area,
    calculate_all_areas,
    save_area_report
)

from geospatial.raster_writer import export_all_rasters

from visualization.rgb_composite import (
    create_rgb_composite,
    contrast_stretch,
    save_rgb_image
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def make_portable_path(file_path):
    """Convert an output path to a project-relative path."""

    path = Path(file_path).resolve()

    try:
        return path.relative_to(PROJECT_ROOT).as_posix()

    except ValueError:
        return path.as_posix()


def run_pipeline(data_dir, output_dir):
    """Execute the complete satellite analysis workflow."""

    data_dir = Path(data_dir)
    output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    reference_path = data_dir / "B03.tiff"

    scl_path = data_dir / "Scene_classification.tiff"

    print("[1/7] Loading spectral bands...", flush=True)

    bands = load_spectral_bands(data_dir)

    print("[2/7] Applying cloud masking...", flush=True)

    scl = load_scl(scl_path, reference_path)

    valid_mask = create_valid_mask(scl)

    bands = apply_cloud_mask(bands, valid_mask)

    cloud_stats = calculate_cloud_statistics(scl)

    print("[3/7] Calculating spectral indices...", flush=True)

    indices = calculate_all_indices(bands)

    spectral_stats = {
        name: index_statistics(index)
        for name, index in indices.items()
    }

    print("[4/7] Calculating geographical areas...", flush=True)

    pixel_area = get_pixel_area(reference_path)

    area_results = calculate_all_areas(
        indices,
        pixel_area
    )

    for result in area_results.values():
        result["cloud_mask_applied"] = True

    print("[5/7] Generating RGB visualization...", flush=True)

    rgb = create_rgb_composite(bands)

    enhanced_rgb = contrast_stretch(rgb)

    rgb_path = save_rgb_image(
        enhanced_rgb,
        output_dir / "rgb_composite.png"
    )

    print("[6/7] Exporting GeoTIFF files...", flush=True)

    geotiff_dir = output_dir / "geotiffs"

    raster_outputs = export_all_rasters(
        indices,
        reference_path,
        geotiff_dir
    )

    for path in raster_outputs.values():

        with rasterio.open(path, "r+") as dst:
            dst.update_tags(
                cloud_mask_applied="true",
                quality_mask_source="SCL"
            )

    save_scl_raster(
        scl,
        reference_path,
        geotiff_dir / "scl.tif"
    )

    with rasterio.open(reference_path) as src:

        metadata = {
            "width": src.width,
            "height": src.height,
            "crs": src.crs.to_string(),
            "bounds": list(src.bounds),
            "pixel_area_m2": pixel_area,
            "footprint_km2": (
                src.width * src.height
                * pixel_area / 1_000_000
            )
        }

    print("[7/7] Generating analytical report...", flush=True)

    report = {
        "application": "AnantaGeoVision AI",
        "sensor": "Sentinel-2",
        "metadata": metadata,
        "cloud_statistics": cloud_stats,
        "spectral_statistics": spectral_stats,
        "area_analysis": area_results,
        "outputs": {
            "rgb_image": make_portable_path(rgb_path),

    "geotiffs": {
        name: make_portable_path(path)
        for name, path in raster_outputs.items()
    },

    "scl": make_portable_path(
        geotiff_dir / "scl.tif"
    )
},
        "limitations": [
            "Threshold-based area estimates",
            "SCL quality masking is not ground truth",
            "Land-cover categories may overlap",
            "Thresholds require local calibration"
        ]
    }

    save_area_report(
        area_results,
        output_dir / "area_report.json"
    )

    save_area_report(
        report,
        output_dir / "analysis_report.json"
    )

    return report


if __name__ == "__main__":

    print("=" * 55)
    print("       ANANTAGEOVISION AI")
    print("       Integrated Processing Pipeline")
    print("=" * 55)

    report = run_pipeline(
        PROJECT_ROOT / "data" / "raw",
        PROJECT_ROOT / "outputs"
    )

    print("\nFINAL AREA ESTIMATES")
    print("-" * 40)

    for name, result in report["area_analysis"].items():

        print(
            f"{name.upper()}: "
            f"{result['estimated_area_km2']:.4f} km2"
        )

    print("\nCLOUD STATISTICS")

    print(json.dumps(
        report["cloud_statistics"],
        indent=4
    ))

    print("\nPipeline completed successfully.")
