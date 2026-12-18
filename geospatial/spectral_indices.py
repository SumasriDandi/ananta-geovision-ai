
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from geospatial.band_loader import load_spectral_bands

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def normalized_difference(band1, band2):
    """Calculate a normalized difference index safely."""

    band1 = np.ma.masked_invalid(
        np.ma.asarray(band1, dtype=np.float32)
    )

    band2 = np.ma.masked_invalid(
        np.ma.asarray(band2, dtype=np.float32)
    )

    if band1.shape != band2.shape:
        raise ValueError("Spectral band shapes do not match.")

    numerator = band1 - band2
    denominator = band1 + band2

    denominator = np.ma.masked_where(
        np.abs(denominator) < 1e-8,
        denominator
    )

    with np.errstate(divide="ignore", invalid="ignore"):
        index = np.ma.divide(numerator, denominator)

    return np.ma.masked_invalid(index)


def calculate_ndvi(bands):
    """Calculate Normalized Difference Vegetation Index."""

    return normalized_difference(
        bands["nir"],
        bands["red"]
    )


def calculate_ndwi(bands):
    """Calculate Normalized Difference Water Index."""

    return normalized_difference(
        bands["green"],
        bands["nir"]
    )


def calculate_ndbi(bands):
    """Calculate Normalized Difference Built-up Index."""

    return normalized_difference(
        bands["swir"],
        bands["nir"]
    )


def calculate_all_indices(bands):
    """Calculate all supported spectral indices."""

    return {
        "NDVI": calculate_ndvi(bands),
        "NDWI": calculate_ndwi(bands),
        "NDBI": calculate_ndbi(bands)
    }


def index_statistics(index):
    """Return structured statistics for a spectral index."""

    valid = int(index.count())
    total = int(index.size)

    return {
        "minimum": float(index.min()) if valid else None,
        "maximum": float(index.max()) if valid else None,
        "mean": float(index.mean()) if valid else None,
        "std": float(index.std()) if valid else None,
        "valid_pixels": valid,
        "invalid_pixels": total - valid,
        "total_pixels": total
    }


def visualize_indices(indices, output_path=None):
    """Display NDVI, NDWI and NDBI maps."""

    color_maps = {
        "NDVI": "RdYlGn",
        "NDWI": "RdYlBu",
        "NDBI": "RdYlBu_r"
    }

    fig, axes = plt.subplots(1, 3, figsize=(20, 7))

    for ax, (name, index) in zip(axes, indices.items()):

        image = ax.imshow(
            index,
            cmap=color_maps[name],
            vmin=-1,
            vmax=1
        )

        ax.set_title(name)
        ax.axis("off")

        fig.colorbar(
            image,
            ax=ax,
            fraction=0.046,
            pad=0.04
        )

    fig.suptitle(
        "AnantaGeoVision AI - Spectral Index Analysis",
        fontsize=16
    )

    plt.tight_layout()

    if output_path is not None:

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        fig.savefig(
            output_path,
            dpi=200,
            bbox_inches="tight"
        )

    plt.show()


if __name__ == "__main__":

    data_dir = PROJECT_ROOT / "data" / "raw"

    bands = load_spectral_bands(data_dir)

    indices = calculate_all_indices(bands)

    for name, index in indices.items():

        print(f"\n{name} Statistics")
        print("-" * 35)

        stats = index_statistics(index)

        for key, value in stats.items():
            print(f"{key}: {value}")

    output_path = (
        PROJECT_ROOT / "outputs" / "spectral_indices.png"
    )

    visualize_indices(indices, output_path)

    print("\nSpectral index analysis completed.")
