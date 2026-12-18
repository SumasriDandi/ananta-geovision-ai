
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from geospatial.band_loader import load_spectral_bands

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def create_rgb_composite(bands):
    """Combine red, green and blue spectral bands."""

    return np.ma.stack(
        (
            bands["red"],
            bands["green"],
            bands["blue"]
        ),
        axis=-1
    )


def contrast_stretch(rgb, lower=2, upper=98):
    """Apply percentile-based contrast stretching."""

    if not 0 <= lower < upper <= 100:
        raise ValueError("Invalid percentile range.")

    stretched = np.zeros(rgb.shape, dtype=np.float32)

    invalid_pixels = np.any(
        np.ma.getmaskarray(rgb),
        axis=-1
    )

    for channel in range(3):

        band = np.ma.masked_invalid(rgb[:, :, channel])

        valid_values = band.compressed()

        if valid_values.size == 0:
            continue

        low, high = np.percentile(
            valid_values,
            [lower, upper]
        )

        if high > low:
            normalized = (band - low) / (high - low)

            stretched[:, :, channel] = np.ma.clip(
                normalized, 0, 1
            ).filled(0)

    # Display invalid pixels as black
    stretched[invalid_pixels] = 0

    return stretched


def save_rgb_image(rgb, output_path):
    """Save the RGB visualization as a PNG image."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    plt.imsave(output_path, rgb)

    return output_path


def display_rgb(rgb):
    """Display the natural-colour satellite image."""

    plt.figure(figsize=(14, 9))

    plt.imshow(rgb)

    plt.title(
        "AnantaGeoVision AI - Sentinel-2 RGB Composite"
    )

    plt.axis("off")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":

    data_dir = PROJECT_ROOT / "data" / "raw"

    bands = load_spectral_bands(data_dir)

    rgb = create_rgb_composite(bands)

    enhanced_rgb = contrast_stretch(rgb)

    output_path = (
        PROJECT_ROOT / "outputs" / "rgb_composite.png"
    )

    save_rgb_image(enhanced_rgb, output_path)

    print("RGB shape:", rgb.shape)
    print("RGB dtype:", rgb.dtype)
    print("RGB image saved:", output_path)

    display_rgb(enhanced_rgb)
