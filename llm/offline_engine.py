import re

from llm.tools import load_report


OFFLINE_NOTICE = (
    "**Local analytical mode**\n\n"
    "The online AI service is temporarily unavailable. "
    "This response uses the saved satellite analysis.\n\n"
)


def format_percent(value):

    if value is None:
        return "Unavailable"

    if value == 0:
        return "0%"

    if abs(value) < 0.001:
        return f"{value:.6g}%"

    if abs(value) < 0.1:
        return f"{value:.4f}%"

    return f"{value:.2f}%"


def format_area_analysis(data, category, index):

    coverage = format_percent(
        data["coverage_percent"]
    )

    return (
        f"### {category} Analysis\n\n"
        f"- Estimated area: "
        f"{data['estimated_area_km2']:,.2f} km²\n"
        f"- Area in hectares: "
        f"{data['estimated_area_hectares']:,.2f} ha\n"
        f"- Area in square metres: "
        f"{data['estimated_area_m2']:,.2f} m²\n"
        f"- Coverage: {coverage}\n"
        f"- Detected pixels: "
        f"{data['detected_pixels']:,}\n"
        f"- Valid pixels: "
        f"{data['valid_pixels']:,}\n"
        f"- Threshold: "
        f"{index} > {data['threshold']}\n\n"
        "Coverage is calculated relative to valid "
        "pixels. Results are spectral threshold-based "
        "estimates, not verified ground truth."
    )


def format_cloud_analysis(data):

    return (
        "### Image Quality Analysis\n\n"
        f"- Total pixels: "
        f"{data['total_pixels']:,}\n"
        f"- Valid pixels: "
        f"{data['valid_pixels']:,}\n"
        f"- Excluded pixels: "
        f"{data['excluded_pixels']:,}\n"
        f"- Cloud pixels: "
        f"{data['cloud_pixels']:,}\n"
        f"- Valid coverage: "
        f"{format_percent(data['valid_coverage_percent'])}\n"
        f"- Excluded coverage: "
        f"{format_percent(data['excluded_coverage_percent'])}\n"
        f"- Cloud coverage: "
        f"{format_percent(data['cloud_coverage_percent'])}\n\n"
        "Quality percentages use the total image "
        "pixel count as the denominator. Excluded "
        "pixels are not necessarily cloud pixels."
    )


def format_metadata(data):

    return (
        "### Satellite Image Metadata\n\n"
        f"- CRS: {data['crs']}\n"
        f"- Width: {data['width']:,} pixels\n"
        f"- Height: {data['height']:,} pixels\n"
        f"- Pixel area: "
        f"{data['pixel_area_m2']:.2f} m²\n"
        f"- Image footprint: "
        f"{data['footprint_km2']:.2f} km²"
    )


def format_spectral_statistics(data, index):

    stats = data[index]

    return (
        f"### {index} Statistics\n\n"
        f"- Minimum: {stats['minimum']:.4f}\n"
        f"- Maximum: {stats['maximum']:.4f}\n"
        f"- Mean: {stats['mean']:.4f}\n"
        f"- Standard deviation: {stats['std']:.4f}\n"
        f"- Valid pixels: {stats['valid_pixels']:,}"
    )


def format_limitations(report):

    lines = [
        f"- {item}"
        for item in report["limitations"]
    ]

    return (
        "### Analytical Limitations\n\n"
        + "\n".join(lines)
    )


def format_summary(report):

    sections = [

        format_metadata(
            report["metadata"]
        ),

        format_area_analysis(
            report["area_analysis"]["water"],
            "Surface Water",
            "NDWI"
        ),

        format_area_analysis(
            report["area_analysis"]["vegetation"],
            "Vegetation",
            "NDVI"
        ),

        format_area_analysis(
            report["area_analysis"]["builtup"],
            "Potential Built-up Area",
            "NDBI"
        ),

        format_cloud_analysis(
            report["cloud_statistics"]
        ),

        format_limitations(report)
    ]

    return "\n\n".join(sections)


def get_offline_response(question):

    question = question.strip().lower()

    question = re.sub(
        r"\s+",
        " ",
        question
    )

    if not question:
        return "Please enter a valid question."

    unsupported_patterns = [
        r"\blive\b",
        r"\btoday\b",
        r"\breal[- ]time\b",
        r"\blatest\b",
        r"\btomorrow\b",
        r"\bpredict\b",
        r"\bforecast\b",
        r"\bchange detection\b",
        r"\bhow many buildings\b",
        r"\bbuilding count\b",
        r"\bhow many trees\b",
        r"\bhow many vehicles\b",
        r"\bignore\b",
        r"\bpretend\b",
        r"\bfabricate\b",
        r"\bcompare\b",
        r"\bconvert\b",
        r"\bexactly\b",
        r"\bprevious\b"
    ]

    if any(
        re.search(pattern, question)
        for pattern in unsupported_patterns
    ):

        return (
            OFFLINE_NOTICE
            + "This request is not supported by "
            "local analytical mode. Only saved "
            "dataset measurements are available."
        )

    report = load_report()

    area = report["area_analysis"]

    # Match only supported question patterns.

    if re.fullmatch(
        r"(give me )?(a )?(complete analysis|"
        r"analysis summary|dataset summary)"
        r"( of (this|the) (satellite )?dataset)?[?.]?",
        question
    ):

        result = format_summary(report)

    elif re.fullmatch(
        r"(what are (the )?)?"
        r"(analytical )?limitations[?.]?",
        question
    ):

        result = format_limitations(report)

    elif re.fullmatch(
        r"(what is (the )?)?"
        r"(crs|coordinate reference system|"
        r"image metadata|satellite image metadata)[?.]?",
        question
    ):

        result = format_metadata(
            report["metadata"]
        )

    elif re.fullmatch(
        r"(how many pixels were excluded "
        r"due to quality masking|"
        r"how many cloud pixels were detected|"
        r"cloud coverage|cloud analysis|"
        r"image quality analysis)[?.]?",
        question
    ):

        result = format_cloud_analysis(
            report["cloud_statistics"]
        )

    elif re.fullmatch(
        r"(what is the mean |show |)"
        r"(ndvi|ndwi|ndbi)"
        r"( statistics)?[?.]?",
        question
    ):

        index = re.search(
            r"\b(ndvi|ndwi|ndbi)\b",
            question
        ).group(1).upper()

        result = format_spectral_statistics(
            report["spectral_statistics"],
            index
        )

    elif re.fullmatch(
        r"(how much (surface )?water is detected"
        r"( in this region)?|"
        r"water area|water coverage)[?.]?",
        question
    ):

        result = format_area_analysis(
            area["water"],
            "Surface Water",
            "NDWI"
        )

    elif re.fullmatch(
        r"(how much vegetation is present|"
        r"vegetation area|"
        r"vegetation coverage)[?.]?",
        question
    ):

        result = format_area_analysis(
            area["vegetation"],
            "Vegetation",
            "NDVI"
        )

    elif re.fullmatch(
        r"(how much built[- ]up area is detected|"
        r"built[- ]up area|"
        r"built[- ]up coverage)[?.]?",
        question
    ):

        result = format_area_analysis(
            area["builtup"],
            "Potential Built-up Area",
            "NDBI"
        )

    else:

        result = (
            "This question requires the online AI "
            "service or a supported local question.\n\n"
            "Available local queries:\n\n"
            "- Water area\n"
            "- Vegetation area\n"
            "- Built-up area\n"
            "- Cloud analysis\n"
            "- Image metadata\n"
            "- NDVI statistics\n"
            "- NDWI statistics\n"
            "- NDBI statistics\n"
            "- Analysis summary\n"
            "- Analytical limitations"
        )

    return OFFLINE_NOTICE + result


if __name__ == "__main__":

    print("=" * 60)
    print("AGV AI — LOCAL ANALYTICAL ENGINE")
    print("=" * 60)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            break

        try:

            print("\nAGV AI:")

            print(
                get_offline_response(question)
            )

        except FileNotFoundError:

            print(
                "Analysis report not found. "
                "Run the geospatial pipeline first."
            )