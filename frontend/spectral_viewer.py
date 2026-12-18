from pathlib import Path

import numpy as np
import rasterio
import streamlit as st
import plotly.graph_objects as go

from matplotlib import colormaps

from frontend.data_loader import load_analysis_report


PROJECT_ROOT = Path(__file__).resolve().parent.parent

GEOTIFF_DIR = PROJECT_ROOT / "outputs" / "geotiffs"


INDEX_CONFIG = {

    "NDVI": {
        "file": "ndvi.tif",
        "name": "Normalized Difference Vegetation Index",
        "formula": "(NIR - Red) / (NIR + Red)",
        "cmap": "RdYlGn",
        "color": "#10B981",
        "threshold": 0.3,
        "category": "Potential vegetation"
    },

    "NDWI": {
        "file": "ndwi.tif",
        "name": "Normalized Difference Water Index",
        "formula": "(Green - NIR) / (Green + NIR)",
        "cmap": "BrBG",
        "color": "#22D3EE",
        "threshold": 0.0,
        "category": "Potential surface water"
    },

    "NDBI": {
        "file": "ndbi.tif",
        "name": "Normalized Difference Built-up Index",
        "formula": "(SWIR - NIR) / (SWIR + NIR)",
        "cmap": "RdYlBu_r",
        "color": "#F59E0B",
        "threshold": 0.2,
        "category": "Potential built-up area"
    }
}


@st.cache_data(show_spinner=False, max_entries=4)
def load_index_raster(file_path, modified_time):

    with rasterio.open(file_path) as src:

        array = src.read(1, masked=True)

        array = array.astype(np.float32)

        return array.filled(np.nan)


def create_spectral_image(array, cmap_name):

    valid = np.isfinite(array)

    normalized = np.clip(
        (array + 1) / 2,
        0,
        1
    )

    normalized = np.where(
        valid,
        normalized,
        0
    )

    cmap = colormaps[cmap_name]

    rgba = cmap(normalized)

    rgba[:, :, 3] = valid.astype(float)

    return (rgba * 255).astype(np.uint8)


def render_statistics(array):

    values = array[np.isfinite(array)]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Minimum",
        f"{values.min():.4f}"
    )

    col2.metric(
        "Maximum",
        f"{values.max():.4f}"
    )

    col3.metric(
        "Mean",
        f"{values.mean():.4f}"
    )

    col4.metric(
        "Standard Deviation",
        f"{values.std():.4f}"
    )


def render_histogram(array, index_name, color):

    values = array[np.isfinite(array)]

    counts, edges = np.histogram(
        values,
        bins=80,
        range=(-1, 1)
    )

    centers = (edges[:-1] + edges[1:]) / 2

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=centers,
            y=counts,
            width=np.diff(edges),
            marker_color=color,
            name=index_name
        )
    )

    fig.update_layout(
        title=f"{index_name} Pixel Distribution",
        paper_bgcolor="#050B14",
        plot_bgcolor="#0D1B2A",
        font=dict(color="#E2E8F0"),
        xaxis=dict(
            title=f"{index_name} Value",
            range=[-1, 1],
            gridcolor="#1E293B"
        ),
        yaxis=dict(
            title="Pixel Count",
            gridcolor="#1E293B"
        ),
        height=400,
        margin=dict(
            l=60,
            r=20,
            t=60,
            b=50
        ),
        bargap=0.05
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )


def render_threshold_analysis(
    array,
    config,
    pixel_area
):

    st.subheader("Dynamic Threshold Analysis")

    threshold = st.slider(
        "Detection threshold",
        min_value=-1.0,
        max_value=1.0,
        value=float(config["threshold"]),
        step=0.01,
        key=f"threshold_{config['file']}"
    )

    valid_mask = np.isfinite(array)

    detected_mask = (
        (array > threshold) & valid_mask
    )

    valid_pixels = int(
        np.count_nonzero(valid_mask)
    )

    detected_pixels = int(
        np.count_nonzero(detected_mask)
    )

    area_km2 = (
        detected_pixels * pixel_area
    ) / 1_000_000

    coverage = (
        detected_pixels / valid_pixels * 100
        if valid_pixels else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Detected Pixels",
        f"{detected_pixels:,}"
    )

    col2.metric(
        "Estimated Area",
        f"{area_km2:.2f} km²"
    )

    col3.metric(
        "Coverage",
        f"{coverage:.2f}%"
    )

    st.caption(
        f"{config['category']} | "
        f"Index > {threshold:.2f}"
    )

    rgba = np.zeros(
        (*array.shape, 4),
        dtype=np.uint8
    )

    hex_color = config["color"].lstrip("#")

    rgb = tuple(
        int(hex_color[i:i+2], 16)
        for i in (0, 2, 4)
    )

    rgba[detected_mask, :3] = rgb

    rgba[detected_mask, 3] = 255

    st.image(
        rgba,
        caption="Dynamic Classification Mask",
        use_container_width=True
    )

    st.warning(
        "Threshold-based estimates require local "
        "calibration and validation. Coverage is "
        "calculated using valid pixels only."
    )


def render_spectral_viewer():

    st.html("""
        <div class="mission-header">

            <div class="mission-title">
                SPECTRAL INTELLIGENCE
            </div>

            <div class="mission-subtitle">
                SENTINEL-2 / SPECTRAL ANALYSIS SYSTEM
            </div>

        </div>
    """)

    try:

        report = load_analysis_report()

    except Exception as error:

        st.error(
            f"Unable to load analysis report: {error}"
        )

        return

    pixel_area = report["metadata"]["pixel_area_m2"]

    index_name = st.radio(
        "Select Spectral Index",
        ["NDVI", "NDWI", "NDBI"],
        horizontal=True
    )

    config = INDEX_CONFIG[index_name]

    raster_path = GEOTIFF_DIR / config["file"]

    if not raster_path.is_file():

        st.error(
            f"Raster not found: {raster_path}"
        )

        return

    array = load_index_raster(
        str(raster_path),
        raster_path.stat().st_mtime_ns
    )

    if not np.isfinite(array).any():

        st.error("No valid spectral pixels found.")

        return

    st.subheader(config["name"])

    st.code(
        config["formula"],
        language=None
    )

    render_statistics(array)

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Spectral Raster")

        image = create_spectral_image(
            array,
            config["cmap"]
        )

        st.image(
            image,
            use_container_width=True
        )

        cmap = colormaps[config["cmap"]]

        gradient = np.linspace(
            0,
            1,
            256
        )

        legend = (
            cmap(gradient) * 255
        ).astype(np.uint8)

        legend = np.repeat(
            legend[np.newaxis, :, :],
            20,
            axis=0
        )

        st.image(
            legend,
            use_container_width=True
        )

        a, b, c = st.columns(3)

        a.caption("-1")

        b.caption("0")

        c.caption("+1")

    with right:

        render_histogram(
            array,
            index_name,
            config["color"]
        )

    st.divider()

    render_threshold_analysis(
        array,
        config,
        pixel_area
    )

    st.caption(
        "Source: Processed Sentinel-2 imagery | "
        "SCL quality masking applied during preprocessing."
    )

    st.caption(
        "Dynamic threshold results are exploratory. "
        "They do not overwrite the saved analysis report "
        "or the existing GeoTIFF classification masks."
    )