
import base64
import mimetypes
from pathlib import Path

import streamlit as st


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

IMAGE_DIR = PROJECT_ROOT / "assets" / "images"


# ============================================================
# CACHED BACKGROUND IMAGE ENCODING
# ============================================================

@st.cache_data(
    show_spinner=False,
    max_entries=8
)
def encode_background_image(file_path, modified_time):

    path = Path(file_path)

    image_data = base64.b64encode(
        path.read_bytes()
    ).decode("ascii")

    mime_type = (
        mimetypes.guess_type(str(path))[0]
        or "image/jpeg"
    )

    return image_data, mime_type


# ============================================================
# ANIMATED EARTH BACKGROUND
# ============================================================

def set_background():

    images = []

    # Prefer optimized WebP images.
    for i in range(1, 5):

        for extension in [
            ".webp",
            ".jpg",
            ".jpeg",
            ".png"
        ]:

            path = IMAGE_DIR / (
                f"earth_observatory{i}{extension}"
            )

            if path.is_file():

                images.append(path)
                break

    if not images:

        st.warning(
            "Earth background images not found."
        )

        return

    slides = ""

    slide_duration = 6

    total_duration = len(images) * slide_duration

    for i, image_path in enumerate(images):

        image_data, mime_type = encode_background_image(
            str(image_path),
            image_path.stat().st_mtime_ns
        )

        delay = (
            i * slide_duration
            - total_duration
        )

        slides += f"""
        <div class="earth-slide"
             style="
                background-image:
                    linear-gradient(
                        rgba(5, 11, 20, 0.40),
                        rgba(5, 11, 20, 0.75)
                    ),
                    url('data:{mime_type};base64,{image_data}');
                animation-delay: {delay}s;
             ">
        </div>
        """

    visible_percent = 600 / total_duration

    fade_percent = 100 / total_duration

    hold_percent = min(
        visible_percent,
        100
    )

    end_percent = min(
        visible_percent + fade_percent,
        100
    )

    animation = (
        f"earthSlideshow {total_duration}s "
        "linear infinite"
        if len(images) > 1
        else "none"
    )

    initial_opacity = (
        0 if len(images) > 1 else 1
    )

    st.html(f"""
    <style>

    .earth-background {{
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        overflow: hidden;
        background: #050B14;
    }}

    .earth-slide {{
        position: absolute;
        inset: 0;
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        opacity: {initial_opacity};
        animation: {animation};
    }}

    @keyframes earthSlideshow {{

        0% {{
            opacity: 0;
        }}

        {fade_percent}% {{
            opacity: 1;
        }}

        {hold_percent}% {{
            opacity: 1;
        }}

        {end_percent}% {{
            opacity: 0;
        }}

        100% {{
            opacity: 0;
        }}
    }}

    .stMainBlockContainer {{
        position: relative;
        z-index: 1;
    }}

    [data-testid="stHeader"] {{
        background: transparent !important;
    }}

    @media (prefers-reduced-motion: reduce) {{

        .earth-slide {{
            animation: none !important;
            opacity: 0;
        }}

        .earth-slide:first-child {{
            opacity: 1;
        }}
    }}

    </style>

    <div class="earth-background">
        {slides}
    </div>
    """)


# ============================================================
# CAPABILITY CARDS
# ============================================================

def capability_card(icon, title, description):

    st.html(f"""
    <div class="capability-card">

        <div class="capability-icon">
            {icon}
        </div>

        <div class="capability-title">
            {title}
        </div>

        <div class="capability-text">
            {description}
        </div>

    </div>
    """)


# ============================================================
# LANDING PAGE
# ============================================================

def render_landing():

    set_background()

    st.html("""
    <div class="landing-container">

        <div class="system-label">
            ADVANCED EARTH OBSERVATION SYSTEM
        </div>

        <div class="brand-symbol">
            &#9678;
        </div>

        <div class="brand-title">
            ANANTAGEOVISION
            <span class="brand-ai">AI</span>
        </div>

        <div class="brand-subtitle">
            GEOSPATIAL INTELLIGENCE PLATFORM
        </div>

        <div class="brand-tagline">
            Endless skies. Endless possibilities.
        </div>

        <div class="brand-description">
            Transforming satellite imagery into
            actionable geographical intelligence
            through spectral analysis, remote sensing
            and conversational artificial intelligence.
        </div>

    </div>
    """)

    left, center, right = st.columns([1, 1, 1])

    with center:

        if st.button(
            "ENTER MISSION CONTROL",
            use_container_width=True,
            key="enter_mission"
        ):

            st.session_state.current_page = "dashboard"

            st.rerun()

    st.html("<div style='height:45px'></div>")

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        capability_card(
            "&#9673;",
            "EARTH OBSERVATION",
            "Multispectral satellite imagery"
        )

    with col2:

        capability_card(
            "&#8779;",
            "SPECTRAL INTELLIGENCE",
            "NDVI &middot; NDWI &middot; NDBI"
        )

    with col3:

        capability_card(
            "&#8982;",
            "SPATIAL ANALYTICS",
            "Geographical area estimation"
        )

    with col4:

        capability_card(
            "&#10023;",
            "AI INTELLIGENCE",
            "Conversational geospatial analysis"
        )

    st.html("""
    <div class="status-bar">

        <span class="status-dot"></span>

        INTERFACE INITIALIZED
        &nbsp; | &nbsp;
        SENTINEL-2
        &nbsp; | &nbsp;
        GEMINI AI
        &nbsp; | &nbsp;
        AGV VERSION 1.0

    </div>
    """)
