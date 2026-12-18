from html import escape

import plotly.graph_objects as go
import streamlit as st

from frontend.data_loader import (
    load_analysis_report,
    resolve_output_path
)


def section_heading(title):

    st.html(f"""
    <div class="section-heading">
        {escape(title)}
    </div>
    """)


def metric_card(label, value, unit, detail, color):

    st.html(f"""
    <div class="metric-panel"
         style="--accent: {color};">

        <div class="metric-label">
            {escape(label)}
        </div>

        <div class="metric-value">
            {escape(str(value))}
            <span class="metric-unit">
                {escape(unit)}
            </span>
        </div>

        <div class="metric-detail">
            {escape(detail)}
        </div>

    </div>
    """)


def technical_panel(items):

    rows = ""

    for label, value in items:

        rows += f"""
        <div class="technical-row">

            <span class="technical-label">
                {escape(str(label))}
            </span>

            <span class="technical-value">
                {escape(str(value))}
            </span>

        </div>
        """

    st.html(f"""
    <div class="technical-panel">
        {rows}
    </div>
    """)


def render_header():

    st.html("""
    <div class="mission-header">

        <div class="mission-title">
            ANANTAGEOVISION
            <span style="color:#22D3EE;">AI</span>
        </div>

        <div class="mission-subtitle">
            EARTH INTELLIGENCE / MISSION CONTROL
        </div>

        <div class="mission-status">
            <span class="status-dot"></span>
            ANALYSIS DATA LOADED
        </div>

    </div>
    """)


def render_metrics(report):

    areas = report["area_analysis"]

    metadata = report["metadata"]

    quality = report["cloud_statistics"]

    water = areas["water"]

    vegetation = areas["vegetation"]

    builtup = areas["builtup"]

    section_heading("MISSION OVERVIEW")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        metric_card(
            "SURFACE WATER",
            f"{water['estimated_area_km2']:.2f}",
            "km²",
            f"{water['coverage_percent']:.2f}% coverage",
            "#38BDF8"
        )

    with col2:

        metric_card(
            "VEGETATION",
            f"{vegetation['estimated_area_km2']:.2f}",
            "km²",
            f"{vegetation['coverage_percent']:.2f}% coverage",
            "#10B981"
        )

    with col3:

        metric_card(
            "POTENTIAL BUILT-UP",
            f"{builtup['estimated_area_km2']:.2f}",
            "km²",
            f"{builtup['coverage_percent']:.2f}% coverage",
            "#F59E0B"
        )

    with col4:

        valid_percent = (
            quality["valid_pixels"]
            / quality["total_pixels"]
            * 100
        )

        metric_card(
            "IMAGE FOOTPRINT",
            f"{metadata['footprint_km2']:.2f}",
            "km²",
            f"{valid_percent:.2f}% valid pixels",
            "#E2E8F0"
        )


def render_satellite_image(report):

    section_heading("SATELLITE OBSERVATION")

    rgb_path = resolve_output_path(
        report["outputs"]["rgb_image"]
    )

    if rgb_path.is_file():

        st.image(
            str(rgb_path),
            caption="Sentinel-2 | Processed RGB Composite",
            use_container_width=True
        )

    else:

        st.warning(
            f"RGB composite not found: {rgb_path}"
        )


def render_metadata(report):

    section_heading("SATELLITE TELEMETRY")

    metadata = report["metadata"]

    technical_panel([

        ("Sensor", report["sensor"]),

        ("Coordinate system", metadata["crs"]),

        ("Image width", f"{metadata['width']:,} px"),

        ("Image height", f"{metadata['height']:,} px"),

        (
            "Pixel area",
            f"{metadata['pixel_area_m2']:.2f} m²"
        ),

        (
            "Footprint",
            f"{metadata['footprint_km2']:.2f} km²"
        )

    ])


def render_land_cover_chart(report):

    section_heading("LAND COVER ANALYTICS")

    areas = report["area_analysis"]

    categories = [
        "Vegetation",
        "Surface Water",
        "Potential Built-up"
    ]

    values = [
        areas["vegetation"]["coverage_percent"],
        areas["water"]["coverage_percent"],
        areas["builtup"]["coverage_percent"]
    ]

    colors = [
        "#10B981",
        "#38BDF8",
        "#F59E0B"
    ]

    fig = go.Figure(

        go.Bar(
            x=values,
            y=categories,
            orientation="h",
            marker_color=colors,
            text=[f"{value:.2f}%" for value in values],
            textposition="outside",
            cliponaxis=False
        )

    )

    fig.update_layout(

        paper_bgcolor="#0D1B2A",
        plot_bgcolor="#0D1B2A",
        bargap=0.45,

        font=dict(
            color="#CBD5E1",
            family="Inter"
        ),

        height=300,

        margin=dict(
            l=140,
            r=50,
            t=20,
            b=55
        ),

        xaxis=dict(
            title="Valid image coverage (%)",
            range=[0, 100],
            gridcolor="#203346",
            zeroline=False
        ),

        yaxis=dict(
            autorange="reversed"
        ),

        showlegend=False

    )
    fig.update_xaxes(
    tickfont=dict(
        color="#CBD5E1",
        size=12
    ),
    title_font=dict(
        color="#94A3B8",
        size=12
    ),
    gridcolor="#203346"
)

    fig.update_yaxes(
    automargin=True,
    tickfont=dict(
        color="#CBD5E1",
        size=12
    )
)

    fig.update_traces(
    textfont=dict(
        color="#E2E8F0",
        size=12
    )
)

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        config={"displayModeBar": False}
    )

    st.caption(
        "Independent spectral estimates. "
        "Land-cover categories may overlap."
    )


def render_quality(report):

    section_heading("IMAGE QUALITY CONTROL")

    quality = report["cloud_statistics"]

    total_pixels = quality["total_pixels"]

    valid_pixels = quality["valid_pixels"]

    excluded_pixels = total_pixels - valid_pixels

    cloud_pixels = quality["cloud_pixels"]

    valid_percent = valid_pixels / total_pixels * 100

    cloud_percent = cloud_pixels / total_pixels * 100

    col1, col2 = st.columns(2)

    with col1:

        metric_card(
            "VALID COVERAGE",
            f"{valid_percent:.2f}",
            "%",
            f"{valid_pixels:,} valid pixels",
            "#10B981"
        )

    with col2:

        metric_card(
            "CLOUD COVERAGE",
            f"{cloud_percent:.5f}",
            "%",
            f"{cloud_pixels:,} cloud pixels",
            "#38BDF8"
        )

    technical_panel([

        ("Total pixels", f"{total_pixels:,}"),

        ("Valid pixels", f"{valid_pixels:,}"),

        ("Excluded pixels", f"{excluded_pixels:,}"),

        ("Quality masking", "SCL")

    ])


def render_limitations(report):

    with st.expander("ANALYTICAL LIMITATIONS"):

        for limitation in report["limitations"]:

            st.write(f"• {limitation}")


def render_dashboard():

    try:

        report = load_analysis_report()

    except (FileNotFoundError, ValueError, OSError) as error:

        st.error(str(error))

        if st.button("RETURN TO HOME"):

            st.session_state.current_page = "landing"

            st.rerun()

        return

    render_header()

    if st.button("← RETURN TO HOME"):

        st.session_state.current_page = "landing"

        st.rerun()

    render_metrics(report)

    left, right = st.columns([2, 1])

    with left:

        render_satellite_image(report)

    with right:

        render_metadata(report)

    left, right = st.columns(2)

    with left:

        render_land_cover_chart(report)

    with right:

        render_quality(report)

    render_limitations(report)

    st.html("""
    <div class="mission-footer">
        ANANTAGEOVISION AI v1.0
        &nbsp; | &nbsp;
        EARTH OBSERVATION SYSTEM
        &nbsp; | &nbsp;
        GEOSPATIAL INTELLIGENCE
    </div>
    """)