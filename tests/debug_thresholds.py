from pathlib import Path

import numpy as np
import rasterio


PROJECT_ROOT = Path(__file__).resolve().parent.parent

GEOTIFF_DIR = PROJECT_ROOT / "outputs" / "geotiffs"


PRODUCTS = {

    "NDVI": (
        "ndvi.tif",
        "vegetation_mask.tif",
        0.3
    ),

    "NDWI": (
        "ndwi.tif",
        "water_mask.tif",
        0.0
    ),

    "NDBI": (
        "ndbi.tif",
        "builtup_mask.tif",
        0.2
    )

}


for name, settings in PRODUCTS.items():

    index_file, mask_file, threshold = settings

    with rasterio.open(
        GEOTIFF_DIR / index_file
    ) as src:

        index = src.read(
            1,
            masked=True
        ).astype(np.float32).filled(np.nan)

    with rasterio.open(
        GEOTIFF_DIR / mask_file
    ) as src:

        mask = src.read(1)

    valid = np.isfinite(index)

    greater = valid & (index > threshold)

    greater_equal = valid & (index >= threshold)

    equal = valid & (index == threshold)

    detected = mask == 1

    mismatch = detected != greater

    mismatch_values = index[mismatch]

    print("\n" + "=" * 60)

    print(f"INDEX: {name}")

    print("=" * 60)

    print(f"Threshold: {threshold}")

    print(
        "Greater than threshold:",
        np.count_nonzero(greater)
    )

    print(
        "Greater than or equal:",
        np.count_nonzero(greater_equal)
    )

    print(
        "Exactly equal to threshold:",
        np.count_nonzero(equal)
    )

    print(
        "Actual mask detected pixels:",
        np.count_nonzero(detected)
    )

    print(
        "Mismatched pixels:",
        np.count_nonzero(mismatch)
    )

    print(
        "Extra detected pixels:",
        np.count_nonzero(detected & ~greater)
    )

    print(
        "Missing detected pixels:",
        np.count_nonzero(greater & ~detected)
    )

    print(
        "Mask matches >= comparison:",
        np.array_equal(detected, greater_equal)
    )

    if mismatch_values.size > 0:

        print("\nUnique mismatched index values:")

        for value in np.unique(mismatch_values):

            print(f"{float(value):.15f}")