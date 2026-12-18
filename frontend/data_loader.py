import json
from pathlib import Path, PureWindowsPath

import streamlit as st


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs"

REPORT_PATH = OUTPUT_DIR / "analysis_report.json"


# ============================================================
# CACHED REPORT LOADING
# ============================================================

@st.cache_data(show_spinner=False, max_entries=4)
def read_report(file_path, modified_time):

    with open(file_path, "r", encoding="utf-8") as file:

        return json.load(file)


# ============================================================
# LOAD ANALYTICAL REPORT
# ============================================================

def load_analysis_report():

    if not REPORT_PATH.is_file():

        raise FileNotFoundError(
            "Analysis report not found. "
            "Run the geospatial processing pipeline first."
        )

    return read_report(
        str(REPORT_PATH),
        REPORT_PATH.stat().st_mtime_ns
    )


# ============================================================
# PORTABLE OUTPUT PATH RESOLUTION
# ============================================================

def resolve_output_path(file_path):
    """Resolve portable and legacy analytical output paths."""

    path = Path(file_path)

    # Existing absolute paths on the current system.
    if path.is_absolute() and path.is_file():

        return path

    # Normalize Windows-style paths.
    normalized = str(file_path).replace("\\", "/")

    windows_path = PureWindowsPath(file_path)

    # Recover legacy absolute output paths.
    if path.is_absolute() or windows_path.is_absolute():

        parts = normalized.split("/")

        if "outputs" in parts:

            output_index = parts.index("outputs")

            relative_parts = parts[output_index:]

            return PROJECT_ROOT.joinpath(
                *relative_parts
            )

        return path

    # Resolve standard project-relative paths.
    return PROJECT_ROOT / Path(normalized)