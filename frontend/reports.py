from pathlib import Path
from datetime import datetime, timezone

import io
import json
import zipfile

import pandas as pd
import streamlit as st

from frontend.data_loader import load_analysis_report
from visualization.raster_preview import create_png_bytes


PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs"

GEOTIFF_DIR = OUTPUT_DIR / "geotiffs"


RASTER_FILES = {

    "NDVI — Vegetation Index": "ndvi.tif",

    "NDWI — Water Index": "ndwi.tif",

    "NDBI — Built-up Index": "ndbi.tif",

    "Surface Water Mask": "water_mask.tif",

    "Vegetation Mask": "vegetation_mask.tif",

    "Potential Built-up Mask": "builtup_mask.tif",

    "Scene Classification": "scl.tif"

}


# ==========================================
# DATAFRAME GENERATION
# ==========================================

def create_area_dataframe(report):

    records = []

    for key, result in report["area_analysis"].items():

        records.append({

            "Category": result["category"],

            "Threshold": result["threshold"],

            "Detected Pixels": result["detected_pixels"],

            "Valid Pixels": result["valid_pixels"],

            "Area (m²)": result["estimated_area_m2"],

            "Area (ha)": result["estimated_area_hectares"],

            "Area (km²)": result["estimated_area_km2"],

            "Coverage (%)": result["coverage_percent"],

            "Method": result["method"],

            "Cloud Mask Applied": result["cloud_mask_applied"]

        })

    return pd.DataFrame(records)


def create_spectral_dataframe(report):

    records = []

    for name, stats in report["spectral_statistics"].items():

        records.append({

            "Index": name,

            "Minimum": stats["minimum"],

            "Maximum": stats["maximum"],

            "Mean": stats["mean"],

            "Standard Deviation": stats["std"],

            "Valid Pixels": stats["valid_pixels"],

            "Invalid Pixels": stats["invalid_pixels"]

        })

    return pd.DataFrame(records)


def create_quality_dataframe(report):

    return pd.DataFrame([

        report["cloud_statistics"]

    ])


def dataframe_to_csv(dataframe):

    return dataframe.to_csv(
        index=False
    ).encode("utf-8-sig")


# ==========================================
# COMPLETE ANALYSIS PACKAGE
# ==========================================

def create_analysis_package(report):

    buffer = io.BytesIO()

    included_rasters = []
    included_previews = []
    preview_errors = {}

    with zipfile.ZipFile(
        buffer,
        mode="w",
        compression=zipfile.ZIP_DEFLATED
    ) as archive:

        # Original analytical reports

        for filename in [
            "analysis_report.json",
            "area_report.json",
            "rgb_composite.png"
        ]:

            path = OUTPUT_DIR / filename

            if path.is_file():

                archive.write(
                    path,
                    arcname=filename
                )

        # CSV reports

        archive.writestr(
            "reports/land_cover_analysis.csv",
            dataframe_to_csv(
                create_area_dataframe(report)
            )
        )

        archive.writestr(
            "reports/spectral_statistics.csv",
            dataframe_to_csv(
                create_spectral_dataframe(report)
            )
        )

        archive.writestr(
            "reports/image_quality.csv",
            dataframe_to_csv(
                create_quality_dataframe(report)
            )
        )

        # GeoTIFFs and colourized PNG previews

        for filename in RASTER_FILES.values():

            path = GEOTIFF_DIR / filename

            if not path.is_file():

                print(f"[MISSING] {filename}")

                continue

            # Add original GeoTIFF

            archive.write(
                path,
                arcname=f"geotiffs/{filename}"
            )

            included_rasters.append(filename)

            print(f"[ZIP] Added {filename}")

            # Generate and add PNG preview

            try:

                png_data = create_png_bytes(path)

                png_filename = (
                    f"{path.stem}_preview.png"
                )

                archive.writestr(
                    f"previews/{png_filename}",
                    png_data
                )

                included_previews.append(
                    png_filename
                )

                print(
                    f"[ZIP] Added {png_filename}"
                )

            except Exception as error:

                preview_errors[filename] = str(error)

                print(
                    f"[ERROR] PNG generation failed "
                    f"for {filename}: {error}"
                )

        # Package metadata

        manifest = {

            "application": "AnantaGeoVision AI",

            "package_version": "1.1",

            "exported_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "sensor": report["sensor"],

            "metadata": report["metadata"],

            "included_rasters": included_rasters,

            "included_previews": included_previews,

            "total_geotiffs": len(included_rasters),

            "total_png_previews": len(included_previews),

            "missing_rasters": [
                filename
                for filename in RASTER_FILES.values()
                if filename not in included_rasters
            ],

            "preview_errors": preview_errors,

            "limitations": report["limitations"]

        }

        archive.writestr(
            "manifest.json",
            json.dumps(
                manifest,
                indent=4
            )
        )

        archive.writestr(
            "README.txt",
            """
ANANTAGEOVISION AI
Endless skies. Endless possibilities.

GEOSPATIAL ANALYSIS PACKAGE

CONTENTS

geotiffs/
    Original georeferenced scientific rasters.

previews/
    Colourized PNG visualization products.

reports/
    Analytical CSV reports.

analysis_report.json
    Complete analytical results.

area_report.json
    Land-cover area estimates.

rgb_composite.png
    True-colour satellite image.

manifest.json
    Package metadata and export status.

GEOTIFF CLASSIFICATION MASK VALUES

0 = Not detected
1 = Detected
255 = No data

IMPORTANT

PNG previews are intended for visualization.
GeoTIFFs preserve original scientific values
and geographic information.

Land-cover estimates require local calibration.
Categories may overlap.
Scene classification is not ground truth.

This package contains saved analysis results,
not live satellite imagery.
"""
        )

    buffer.seek(0)

    return buffer.getvalue()

# ==========================================
# REPORT SUMMARY
# ==========================================

def render_report_summary(report):

    metadata = report["metadata"]

    quality = report["cloud_statistics"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Study Area",
        f"{metadata['footprint_km2']:.2f} km²"
    )

    col2.metric(
        "Valid Data",
        f"{quality['valid_coverage_percent']:.2f}%"
    )

    col3.metric(
        "Total Pixels",
        f"{quality['total_pixels']:,}"
    )

    available = sum(
        (GEOTIFF_DIR / filename).is_file()
        for filename in RASTER_FILES.values()
    )

    col4.metric(
        "Available GeoTIFFs",
        f"{available}/7"
    )


# ==========================================
# ANALYTICAL REPORT DOWNLOADS
# ==========================================

def render_analytical_reports(report):

    st.subheader("Land-cover Analysis")

    area_df = create_area_dataframe(report)

    st.dataframe(
        area_df.round(4),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(

        label="DOWNLOAD LAND-COVER CSV",

        data=dataframe_to_csv(area_df),

        file_name="agv_land_cover_analysis.csv",

        mime="text/csv",

        key="download_area_csv"

    )

    st.divider()

    st.subheader("Spectral Statistics")

    spectral_df = create_spectral_dataframe(report)

    st.dataframe(
        spectral_df.round(4),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(

        label="DOWNLOAD SPECTRAL CSV",

        data=dataframe_to_csv(spectral_df),

        file_name="agv_spectral_statistics.csv",

        mime="text/csv",

        key="download_spectral_csv"

    )

    st.divider()

    st.subheader("Image Quality Report")

    quality_df = create_quality_dataframe(report)

    st.dataframe(
        quality_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(

        label="DOWNLOAD QUALITY CSV",

        data=dataframe_to_csv(quality_df),

        file_name="agv_image_quality.csv",

        mime="text/csv",

        key="download_quality_csv"

    )

    st.divider()

    st.download_button(

        label="DOWNLOAD COMPLETE JSON REPORT",

        data=json.dumps(
            report,
            indent=4
        ),

        file_name="agv_analysis_report.json",

        mime="application/json",

        key="download_json"

    )

@st.cache_data(
    show_spinner=False,
    max_entries=4
)
def load_raster_preview(
    file_path,
    modified_time
):

    return create_png_bytes(file_path)


# ==========================================
# RASTER DOWNLOADS
# ==========================================

def render_raster_downloads():
     st.subheader("Geospatial Raster Products")

     st.caption(
        "Download scientific GeoTIFFs for GIS "
        "analysis or colourized PNG images for "
        "visualization and presentations."
    )

     for name, filename in RASTER_FILES.items():

        path = GEOTIFF_DIR / filename

        st.markdown(f"### {name}")

        if not path.is_file():

            st.warning("Raster file unavailable.")

            continue

        size_mb = (
            path.stat().st_size
            / (1024 * 1024)
        )

        st.caption(
            f"{filename} | {size_mb:.2f} MB"
        )

        left, right = st.columns(2)

        with left:

            st.download_button(

                label="DOWNLOAD GEOTIFF",

                data=path.read_bytes(),

                file_name=filename,

                mime="image/tiff",

                key=f"download_tiff_{filename}",

                use_container_width=True

            )

            st.caption(
                "Original scientific raster"
            )

        with right:

            try:

                png_data = load_raster_preview(
                    str(path),
                    path.stat().st_mtime_ns
                )

                st.download_button(

                    label="DOWNLOAD PNG",

                    data=png_data,

                    file_name=(
                        f"{path.stem}_preview.png"
                    ),

                    mime="image/png",

                    key=f"download_png_{filename}",

                    use_container_width=True

                )

                st.caption(
                    "Colourized visual image"
                )

                with st.expander(
                    "View colourized preview"
                ):

                    st.image(
                        png_data,
                        use_container_width=True
                    )

            except Exception as error:

                st.error(
                    f"Preview unavailable: {error}"
                )

        st.divider()




# ==========================================
# RGB IMAGE DOWNLOAD
# ==========================================

def render_image_download():

    st.subheader("Processed Satellite Imagery")

    rgb_path = OUTPUT_DIR / "rgb_composite.png"

    if not rgb_path.is_file():

        st.warning("RGB composite unavailable.")

        return

    st.image(
        str(rgb_path),
        caption="Sentinel-2 True Colour Composite",
        use_container_width=True
    )

    st.download_button(

        label="DOWNLOAD RGB IMAGE",

        data=rgb_path.read_bytes(),

        file_name="agv_rgb_composite.png",

        mime="image/png",

        key="download_rgb"

    )


# ==========================================
# COMPLETE PACKAGE DOWNLOAD
# ==========================================

def render_package_download(report):

    st.subheader("Complete Analysis Package")

    st.markdown(
        "Export analytical reports, GeoTIFFs, "
        "colourized PNG previews and metadata "
        "in a single ZIP archive."
    )

    if st.button(
        "GENERATE NEW ANALYSIS PACKAGE",
        key="generate_agv_package_v2",
        use_container_width=True
    ):

        # Remove previous ZIP from session state

        st.session_state.pop(
            "agv_package",
            None
        )

        with st.spinner(
            "Generating GeoTIFF and PNG package..."
        ):

            st.session_state.agv_package = (
                create_analysis_package(report)
            )

    if "agv_package" in st.session_state:

        package = st.session_state.agv_package

        size_mb = len(package) / (1024 * 1024)

        # Verify actual ZIP contents

        with zipfile.ZipFile(
            io.BytesIO(package)
        ) as archive:

            filenames = archive.namelist()

        tiff_count = sum(
            name.startswith("geotiffs/")
            and name.endswith(".tif")
            for name in filenames
        )

        png_count = sum(
            name.startswith("previews/")
            and name.endswith(".png")
            for name in filenames
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "GeoTIFFs",
            f"{tiff_count}/7"
        )

        col2.metric(
            "PNG Previews",
            f"{png_count}/7"
        )

        col3.metric(
            "Package Size",
            f"{size_mb:.2f} MB"
        )

        if tiff_count == 7 and png_count == 7:

            st.success(
                "Complete analysis package ready."
            )

        else:

            st.warning(
                "Some raster products are missing. "
                "Check the terminal and manifest.json."
            )

        with st.expander(
            "View ZIP contents"
        ):

            for filename in filenames:

                st.write(filename)

        st.download_button(

            label="DOWNLOAD COMPLETE ZIP",

            data=package,

            file_name=(
                "AnantaGeoVision_Analysis_v1.1.zip"
            ),

            mime="application/zip",

            key="download_agv_zip_v2",

            use_container_width=True

        )

# ==========================================
# MAIN REPORTS PAGE
# ==========================================

def render_reports():

    st.html("""
        <div class="mission-header">

            <div class="mission-title">
                REPORTS & DATA CENTRE
            </div>

            <div class="mission-subtitle">
                GEOSPATIAL PRODUCTS / ANALYTICAL EXPORTS
            </div>

        </div>
    """)

    try:

        report = load_analysis_report()

    except Exception as error:

        st.error(
            f"Unable to load report: {error}"
        )

        return

    render_report_summary(report)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs([

        "ANALYTICAL REPORTS",

        "GEOTIFF PRODUCTS",

        "SATELLITE IMAGERY",

        "COMPLETE EXPORT"

    ])

    with tab1:

        render_analytical_reports(report)

    with tab2:

        render_raster_downloads()

    with tab3:

        render_image_download()

    with tab4:

        render_package_download(report)

    st.divider()

    with st.expander(
        "Analysis Limitations"
    ):

        for limitation in report["limitations"]:

            st.write(f"• {limitation}")

    st.caption(
        "AnantaGeoVision AI | "
        "Satellite Intelligence & Geospatial Analytics"
    )