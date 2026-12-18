
import rasterio
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

BAND_FILES = {
    "blue": "B02.tiff",
    "green": "B03.tiff",
    "red": "B04.tiff",
    "nir": "B08.tiff",
    "swir": "B11.tiff"
}


def load_spectral_bands(data_dir, verbose=False):
    """Load and validate aligned Sentinel-2 spectral bands."""

    data_dir = Path(data_dir)

    bands = {}
    reference = None

    for band_name, filename in BAND_FILES.items():

        file_path = data_dir / filename

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Missing spectral band: {file_path}"
            )

        if verbose:
            print(f"Loading {band_name}: {filename}", flush=True)

        with rasterio.open(file_path) as src:

            current_metadata = {
                "width": src.width,
                "height": src.height,
                "crs": src.crs,
                "transform": src.transform
            }

            if src.crs is None:
                raise ValueError(f"Missing CRS in {band_name}")

            if reference is None:
                reference = current_metadata

            else:
                for key in ("width", "height", "crs"):
                    if current_metadata[key] != reference[key]:
                        raise ValueError(
                            f"{key} mismatch in {band_name}"
                        )

                if not src.transform.almost_equals(
                    reference["transform"]
                ):
                    raise ValueError(
                        f"Transform mismatch in {band_name}"
                    )

            band = src.read(1, masked=True).astype(np.float32)

            bands[band_name] = np.ma.masked_invalid(band)

    return bands


if __name__ == "__main__":

    print("ANANTAGEOVISION AI - Band Loader", flush=True)

    data_dir = PROJECT_ROOT / "data" / "raw"

    print(f"Dataset directory: {data_dir}", flush=True)

    bands = load_spectral_bands(data_dir, verbose=True)

    for name, band in bands.items():
        print(f"{name}: shape={band.shape}, dtype={band.dtype}")

    print("\nAll spectral bands are aligned successfully.")
