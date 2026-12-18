
import rasterio
import numpy as np
from pathlib import Path

from geospatial.band_loader import load_spectral_bands
from geospatial.spectral_indices import calculate_all_indices
from geospatial.classification import create_classification_mask

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def save_index_geotiff(index, reference_path, output_path):
    """Save a spectral index as a georeferenced GeoTIFF."""

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    index = np.ma.masked_invalid(
        np.ma.asarray(index, dtype=np.float32)
    )

    nodata_value = -9999.0

    with rasterio.open(reference_path) as src:

        if index.shape != (src.height, src.width):
            raise ValueError("Index and reference shapes differ.")

        profile = src.profile.copy()

    profile.update(
        driver="GTiff",
        count=1,
        dtype="float32",
        nodata=nodata_value,
        compress="deflate"
    )

    with rasterio.open(output_path, "w", **profile) as dst:

        dst.write(index.filled(nodata_value), 1)

    return output_path


def save_classification_mask(
    index,
    threshold,
    reference_path,
    output_path
):
    """Save a binary detection mask as a GeoTIFF."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    classification = create_classification_mask(
        index,
        threshold
    )

    with rasterio.open(reference_path) as src:

        if classification.shape != (
            src.height,
            src.width
        ):

            raise ValueError(
                "Mask and reference shapes differ."
            )

        profile = src.profile.copy()

    profile.update(
        driver="GTiff",
        count=1,
        dtype="uint8",
        nodata=255,
        compress="deflate"
    )

    with rasterio.open(
        output_path,
        "w",
        **profile
    ) as dst:

        dst.write(classification, 1)

        dst.update_tags(
            threshold=str(threshold),
            comparison="greater_than",
            precision="float32",
            method="Spectral index thresholding"
        )

    return output_path


def export_all_rasters(indices, reference_path, output_dir):
    """Export spectral indices and detection masks."""

    output_dir = Path(output_dir)

    outputs = {}

    for name, index in indices.items():

        output_path = output_dir / f"{name.lower()}.tif"

        outputs[name] = save_index_geotiff(
            index,
            reference_path,
            output_path
        )

    configurations = {
        "water": ("NDWI", 0.0),
        "vegetation": ("NDVI", 0.3),
        "builtup": ("NDBI", 0.2)
    }

    for category, (index_name, threshold) in configurations.items():

        output_path = output_dir / f"{category}_mask.tif"

        outputs[category] = save_classification_mask(
            indices[index_name],
            threshold,
            reference_path,
            output_path
        )

    return outputs


if __name__ == "__main__":

    print("=" * 55)
    print("       ANANTAGEOVISION AI")
    print("       Geospatial Raster Export")
    print("=" * 55)

    data_dir = PROJECT_ROOT / "data" / "raw"

    output_dir = PROJECT_ROOT / "outputs" / "geotiffs"

    reference_path = data_dir / "B03.tiff"

    print("Loading spectral bands...")

    bands = load_spectral_bands(data_dir)

    print("Calculating spectral indices...")

    indices = calculate_all_indices(bands)

    print("Exporting georeferenced rasters...")

    outputs = export_all_rasters(
        indices,
        reference_path,
        output_dir
    )

    for name, path in outputs.items():
        print(f"{name}: {path.name} - Saved successfully")

    print("\nAll GeoTIFF files generated successfully.")
