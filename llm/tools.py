import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

REPORT_PATH = (
    PROJECT_ROOT
    / "outputs"
    / "analysis_report.json"
)


def load_report():
    """Load the saved geospatial analysis report."""

    if not REPORT_PATH.is_file():
        raise FileNotFoundError(
            f"Analysis report not found: {REPORT_PATH}"
        )

    with open(REPORT_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def get_water_analysis() -> dict:
    """Return the calculated surface water analysis."""

    print("[TOOL EXECUTED] get_water_analysis")

    report = load_report()

    return report["area_analysis"]["water"]


def get_vegetation_analysis() -> dict:
    """Return the calculated vegetation analysis."""

    print("[TOOL EXECUTED] get_vegetation_analysis")

    report = load_report()

    return report["area_analysis"]["vegetation"]


def get_builtup_analysis() -> dict:
    """Return the estimated potential built-up area."""

    print("[TOOL EXECUTED] get_builtup_analysis")

    report = load_report()

    return report["area_analysis"]["builtup"]


def get_cloud_analysis() -> dict:
    """Return cloud and image quality masking statistics."""

    print("[TOOL EXECUTED] get_cloud_analysis")

    report = load_report()

    return report["cloud_statistics"]


def get_image_metadata() -> dict:
    """Return satellite image metadata and spatial information."""

    print("[TOOL EXECUTED] get_image_metadata")

    report = load_report()

    return report["metadata"]


def get_spectral_statistics() -> dict:
    """Return NDVI, NDWI and NDBI spectral statistics."""

    print("[TOOL EXECUTED] get_spectral_statistics")

    report = load_report()

    return report["spectral_statistics"]


def get_analysis_summary() -> dict:
    """Return a comprehensive summary of the saved analysis."""

    print("[TOOL EXECUTED] get_analysis_summary")

    report = load_report()

    return {
        "sensor": report["sensor"],
        "metadata": report["metadata"],
        "area_analysis": report["area_analysis"],
        "cloud_statistics": report["cloud_statistics"],
        "limitations": report["limitations"]
    }


def get_analysis_limitations() -> dict:
    """Return the limitations of the geospatial analysis."""

    print("[TOOL EXECUTED] get_analysis_limitations")

    report = load_report()

    return {
        "limitations": report["limitations"]
    }


AVAILABLE_TOOLS = [
    get_water_analysis,
    get_vegetation_analysis,
    get_builtup_analysis,
    get_cloud_analysis,
    get_image_metadata,
    get_spectral_statistics,
    get_analysis_summary,
    get_analysis_limitations
]


if __name__ == "__main__":

    for tool in AVAILABLE_TOOLS:

        print("\n" + "=" * 60)

        result = tool()

        print(json.dumps(result, indent=4))