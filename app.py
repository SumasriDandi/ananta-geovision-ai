
from pathlib import Path

import streamlit as st

from frontend.landing import render_landing
from frontend.dashboard import render_dashboard
from frontend.earth_observation import render_earth_observation
from frontend.spectral_viewer import render_spectral_viewer
from frontend.chatbot import render_chatbot
from frontend.reports import render_reports
from frontend.error_handler import safe_page


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AnantaGeoVision AI",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)


PROJECT_ROOT = Path(__file__).resolve().parent

CSS_PATH = PROJECT_ROOT / "frontend" / "styles.css"


# ============================================================
# LOAD GLOBAL STYLES
# ============================================================

def load_css():

    try:

        if not CSS_PATH.is_file():

            st.warning(
                "Stylesheet unavailable. "
                "Using the default interface."
            )

            return

        css = CSS_PATH.read_text(encoding="utf-8")

        if not css.strip():

            st.warning("The stylesheet is empty.")

            return

        st.html(f"<style>{css}</style>")

    except Exception:

        st.warning(
            "Custom styling could not be loaded."
        )


# ============================================================
# SAFE PAGE REGISTRY
# ============================================================

PAGE_RENDERERS = {

    "landing": safe_page(
        "Landing Page"
    )(render_landing),

    "dashboard": safe_page(
        "Mission Control"
    )(render_dashboard),

    "earth_observation": safe_page(
        "Earth Observation"
    )(render_earth_observation),

    "spectral": safe_page(
        "Spectral Intelligence"
    )(render_spectral_viewer),

    "chatbot": safe_page(
        "AGV AI Assistant"
    )(render_chatbot),

    "reports": safe_page(
        "Reports and Data Centre"
    )(render_reports)
}


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

def render_navigation():

    with st.sidebar:

        st.html("""
        <div class="sidebar-brand">
            AGV AI
        </div>

        <div class="sidebar-subtitle">
            EARTH INTELLIGENCE
        </div>
        """)

        st.divider()

        pages = {
            "MISSION CONTROL": "dashboard",
            "EARTH OBSERVATION": "earth_observation",
            "SPECTRAL INTELLIGENCE": "spectral",
            "AGV AI ASSISTANT": "chatbot",
            "REPORTS & DATA": "reports"
        }

        for label, page in pages.items():

            if st.button(
                label,
                key=f"nav_{page}",
                use_container_width=True
            ):

                st.session_state.current_page = page

                st.rerun()

        st.divider()

        if st.button(
            "RETURN TO HOME",
            key="nav_home",
            use_container_width=True
        ):

            st.session_state.current_page = "landing"

            st.rerun()

        st.caption("ANANTAGEOVISION AI v1.0")


# ============================================================
# MAIN APPLICATION ROUTER
# ============================================================

def main():

    load_css()

    if "current_page" not in st.session_state:

        st.session_state.current_page = "landing"

    current_page = st.session_state.current_page

    # Recover from an invalid navigation state.
    if current_page not in PAGE_RENDERERS:

        st.session_state.current_page = "landing"

        st.rerun()

    if current_page == "landing":

        st.html("""
        <style>

        [data-testid="stSidebar"] {
            display: none;
        }

        [data-testid="stSidebarCollapsedControl"] {
            display: none;
        }

        </style>
        """)

        PAGE_RENDERERS["landing"]()

        return

    render_navigation()

    PAGE_RENDERERS[current_page]()


if __name__ == "__main__":

    main()
