from pathlib import Path

import json
import numpy as np
import rasterio


PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs"

GEOTIFF_DIR = OUTPUT_DIR / "geotiffs"

REPORT_PATH = OUTPUT_DIR / "analysis_report.json"

REFERENCE_PATH = (
    PROJECT_ROOT / "data" / "raw" / "B04.tiff"
)


PRODUCTS = {

    "water": {
        "index": "ndwi.tif",
        "mask": "water_mask.tif",
        "threshold": 0.0
    },

    "vegetation": {
        "index": "ndvi.tif",
        "mask": "vegetation_mask.tif",
        "threshold": 0.3
    },

    "builtup": {
        "index": "ndbi.tif",
        "mask": "builtup_mask.tif",
        "threshold": 0.2
    }
}


# ==========================================
# VALIDATION RESULT TRACKER
# ==========================================

RESULTS = []


def check(name, condition, details=""):

    passed = bool(condition)

    RESULTS.append(passed)

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}")

    if details:

        print(f"       {details}")


# ==========================================
# LOAD ANALYSIS REPORT
# ==========================================

def load_report():

    with open(
        REPORT_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ==========================================
# VALIDATE RASTER METADATA
# ==========================================

def validate_metadata():

    print("\n" + "=" * 60)
    print("RASTER METADATA VALIDATION")
    print("=" * 60)

    filenames = [

        "ndvi.tif",
        "ndwi.tif",
        "ndbi.tif",
        "water_mask.tif",
        "vegetation_mask.tif",
        "builtup_mask.tif",
        "scl.tif"

    ]

    with rasterio.open(REFERENCE_PATH) as ref:

        for filename in filenames:

            path = GEOTIFF_DIR / filename

            print(f"\nChecking {filename}")

            check(
                "File exists",
                path.is_file()
            )

            if not path.is_file():

                continue

            with rasterio.open(path) as src:

                check(
                    "CRS matches reference",
                    src.crs == ref.crs
                )

                check(
                    "Dimensions match reference",
                    (
                        src.width == ref.width
                        and src.height == ref.height
                    )
                )

                check(
                    "Transform matches reference",
                    src.transform.almost_equals(
                        ref.transform
                    )
                )

                check(
                    "Single-band raster",
                    src.count == 1
                )


# ==========================================
# VALIDATE SPECTRAL INDICES
# ==========================================

def validate_indices(report):

    print("\n" + "=" * 60)
    print("SPECTRAL INDEX VALIDATION")
    print("=" * 60)

    for index_name in [
        "NDVI",
        "NDWI",
        "NDBI"
    ]:

        path = (
            GEOTIFF_DIR /
            f"{index_name.lower()}.tif"
        )

        print(f"\nChecking {index_name}")

        with rasterio.open(path) as src:

            array = src.read(
                1,
                masked=True
            )

            values = array.compressed()

            check(
                "Correct data type",
                src.dtypes[0] == "float32"
            )

            check(
                "Valid pixels available",
                values.size > 0
            )

            if values.size == 0:

                continue

            check(
                "All valid values are finite",
                np.isfinite(values).all()
            )

            check(
                "Values within -1 to +1",
                np.all(
                    (values >= -1.000001)
                    & (values <= 1.000001)
                )
            )

            stats = report[
                "spectral_statistics"
            ][index_name]

            actual = {

                "minimum": float(values.min()),

                "maximum": float(values.max()),

                "mean": float(values.mean()),

                "std": float(values.std())

            }

            for key, value in actual.items():

                expected = stats[key]

                check(
                    f"{key} matches report",
                    np.isclose(
                        value,
                        expected,
                        rtol=0,
                        atol=1e-6
                    ),
                    (
                        f"Raster: {value:.8f} | "
                        f"Report: {expected:.8f}"
                    )
                )

            check(
                "Valid pixel count matches report",
                values.size == stats["valid_pixels"],
                (
                    f"Raster: {values.size:,} | "
                    f"Report: {stats['valid_pixels']:,}"
                )
            )


# ==========================================
# VALIDATE CLASSIFICATION MASKS
# ==========================================

def validate_masks(report):

    print("\n" + "=" * 60)
    print("CLASSIFICATION MASK VALIDATION")
    print("=" * 60)

    pixel_area = report[
        "metadata"
    ]["pixel_area_m2"]

    for category, settings in PRODUCTS.items():

        print(f"\nChecking {category.upper()}")

        mask_path = (
            GEOTIFF_DIR / settings["mask"]
        )

        index_path = (
            GEOTIFF_DIR / settings["index"]
        )

        with rasterio.open(mask_path) as src:

            mask = src.read(1)

            check(
                "Correct mask data type",
                src.dtypes[0] == "uint8"
            )

            check(
                "Correct NoData value",
                src.nodata == 255
            )

        unique_values = np.unique(mask)

        check(
            "Only 0, 1 and 255 are present",
            np.isin(
                unique_values,
                [0, 1, 255]
            ).all(),
            f"Values: {unique_values}"
        )

        detected_pixels = int(
            np.count_nonzero(mask == 1)
        )

        valid_pixels = int(
            np.count_nonzero(
                (mask == 0) | (mask == 1)
            )
        )

        result = report[
            "area_analysis"
        ][category]

        expected_pixels = result[
            "detected_pixels"
        ]

        difference = (
            detected_pixels - expected_pixels
        )

        check(
            "Detected pixels match report",
            detected_pixels == expected_pixels,
            (
                f"Mask: {detected_pixels:,} | "
                f"Report: {expected_pixels:,} | "
                f"Difference: {difference}"
            )
        )

        check(
            "Valid pixels match report",
            valid_pixels == result["valid_pixels"]
        )

        actual_area = (
            detected_pixels * pixel_area
        ) / 1_000_000

        expected_area = result[
            "estimated_area_km2"
        ]

        check(
            "Area matches report",
            np.isclose(
                actual_area,
                expected_area,
                rtol=0,
                atol=1e-8
            ),
            (
                f"Mask: {actual_area:.8f} km2 | "
                f"Report: {expected_area:.8f} km2"
            )
        )

        coverage = (
            detected_pixels / valid_pixels * 100
            if valid_pixels else 0
        )

        check(
            "Coverage matches report",
            np.isclose(
                coverage,
                result["coverage_percent"],
                rtol=0,
                atol=1e-8
            )
        )

        # Recalculate mask from spectral index

        with rasterio.open(index_path) as src:

            index = src.read(
                1,
                masked=True
            ).astype(np.float32)

        index_data = index.filled(np.nan)

        valid = np.isfinite(index_data)

        threshold = settings["threshold"]

        expected_mask = np.full(
            index_data.shape,
            255,
            dtype=np.uint8
        )

        expected_mask[valid] = 0

        expected_mask[
            valid & (index_data > threshold)
        ] = 1

        mismatches = int(
            np.count_nonzero(
                mask != expected_mask
            )
        )

        check(
            "Mask matches spectral threshold",
            mismatches == 0,
            f"Mismatched pixels: {mismatches:,}"
        )

        check(
            "Threshold matches report",
            threshold == result["threshold"]
        )


# ==========================================
# FINAL VALIDATION SUMMARY
# ==========================================

def main():

    RESULTS.clear()

    print("=" * 60)
    print("ANANTAGEOVISION AI")
    print("OUTPUT VALIDATION SYSTEM")
    print("=" * 60)

    report = load_report()

    validate_metadata()

    validate_indices(report)

    validate_masks(report)

    passed = sum(RESULTS)

    failed = len(RESULTS) - passed

    print("\n" + "=" * 60)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 60)

    print(f"Total checks : {len(RESULTS)}")
    print(f"Passed       : {passed}")
    print(f"Failed       : {failed}")

    if failed == 0:

        print("\nSTATUS: ALL CHECKS PASSED")

    else:

        print("\nSTATUS: INVESTIGATION REQUIRED")

    return 1 if failed else 0


if __name__ == "__main__":

    raise SystemExit(main())