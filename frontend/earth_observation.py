
import logging
from pathlib import Path

import folium
import streamlit as st

from matplotlib import colormaps
from matplotlib.colors import to_hex

from folium.plugins import (
    Fullscreen,
    MousePosition,
    MeasureControl
)

from streamlit_folium import st_folium

from frontend.map_utils import (
    get_geographic_bounds,
    create_index_overlay,
    create_mask_overlay,
    create_rgb_overlay,
    create_scl_overlay
)


logger = logging.getLogger(
    "anantageovision.earth_observation"
)


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "geotiffs"

RGB_PATH = PROJECT_ROOT / "outputs" / "rgb_composite.png"

SCL_PATH = OUTPUT_DIR / "scl.tif"

REFERENCE_PATH = OUTPUT_DIR / "ndvi.tif"


# ============================================================
# LAYER CONFIGURATION
# ============================================================

LAYERS = {

    "True Color Satellite": {
        "path": RGB_PATH,
        "type": "rgb"
    },

    "NDVI — Vegetation Index": {
        "path": OUTPUT_DIR / "ndvi.tif",
        "type": "index",
        "cmap": "RdYlGn"
    },

    "NDWI — Water Index": {
        "path": OUTPUT_DIR / "ndwi.tif",
        "type": "index",
        "cmap": "BrBG"
    },

    "NDBI — Built-up Index": {
        "path": OUTPUT_DIR / "ndbi.tif",
        "type": "index",
        "cmap": "RdYlBu_r"
    },

    "Surface Water Mask": {
        "path": OUTPUT_DIR / "water_mask.tif",
        "type": "mask",
        "color": (56, 189, 248)
    },

    "Vegetation Mask": {
        "path": OUTPUT_DIR / "vegetation_mask.tif",
        "type": "mask",
        "color": (16, 185, 129)
    },

    "Potential Built-up Mask": {
        "path": OUTPUT_DIR / "builtup_mask.tif",
        "type": "mask",
        "color": (245, 158, 11)
    },

    "Scene Classification (SCL)": {
        "path": SCL_PATH,
        "type": "scl"
    }
}


BASEMAPS = [

    "OpenStreetMap",

    "Satellite",

    "Dark Analytical Canvas"
]


# ============================================================
# SCENE CLASSIFICATION LEGEND
# ============================================================

SCL_LEGEND = {

    "No data": "#000000",
    "Defective pixels": "#FF0000",
    "Dark pixels": "#2F2F2F",
    "Cloud shadows": "#643200",
    "Vegetation": "#00A000",
    "Non-vegetated surfaces": "#FFE65A",
    "Water": "#0000FF",
    "Unclassified": "#808080",
    "Medium probability clouds": "#C0C0C0",
    "High probability clouds": "#FFFFFF",
    "Thin cirrus": "#64C8FF",
    "Snow or ice": "#FF96FF"
}


# ============================================================
# CACHED OVERLAY LOADER
# ============================================================

@st.cache_data(
    show_spinner=False,
    max_entries=8
)
def load_overlay(
    file_path,
    modified_time,
    layer_type,
    cmap=None,
    color=None,
    reference_path=None,
    reference_modified_time=None
):

    if layer_type == "rgb":

        return create_rgb_overlay(
            file_path,
            reference_path
        )

    if layer_type == "scl":

        return create_scl_overlay(
            file_path
        )

    if layer_type == "mask":

        return create_mask_overlay(
            file_path,
            color
        )

    if layer_type == "index":

        return create_index_overlay(
            file_path,
            cmap
        )

    raise ValueError(
        "Unsupported analytical layer type."
    )


# ============================================================
# INITIALIZE MAP STATE
# ============================================================

def initialize_map_state():

    if "agv_map_settings" not in st.session_state:

        st.session_state.agv_map_settings = {

            "basemap": "OpenStreetMap",

            "layers": [
                "Surface Water Mask"
            ],

            "opacity": 0.75,

            "show_boundary": True
        }

    if "agv_map_revision" not in st.session_state:

        st.session_state.agv_map_revision = 0


# ============================================================
# COLOUR LEGEND
# ============================================================

def render_color_item(label, color):

    st.html(f"""
        <div style="
            display:flex;
            align-items:center;
            gap:9px;
            margin-bottom:7px;
            font-size:12px;
        ">

            <span style="
                display:inline-block;
                width:14px;
                height:14px;
                background:{color};
                border:1px solid #64748B;
                border-radius:3px;
                flex-shrink:0;
            "></span>

            <span>{label}</span>

        </div>
    """)


def render_layer_legend(selected_layers):

    if not selected_layers:

        st.caption("No analytical layers selected.")

        return

    st.subheader("Layer Legend")

    for layer_name in selected_layers:

        settings = LAYERS[layer_name]

        layer_type = settings["type"]

        if layer_type == "index":

            cmap = colormaps[
                settings["cmap"]
            ]

            colors = ", ".join(

                to_hex(cmap(i / 10))

                for i in range(11)
            )

            st.markdown(
                f"**{layer_name}**"
            )

            st.html(f"""
                <div style="
                    height:14px;
                    border-radius:4px;
                    background:linear-gradient(
                        to right, {colors}
                    );
                "></div>

                <div style="
                    display:flex;
                    justify-content:space-between;
                    font-size:11px;
                    margin-bottom:12px;
                ">

                    <span>-1</span>
                    <span>0</span>
                    <span>+1</span>

                </div>
            """)

        elif layer_type == "mask":

            color = "#{:02x}{:02x}{:02x}".format(
                *settings["color"]
            )

            render_color_item(
                layer_name,
                color
            )

        elif layer_type == "scl":

            with st.expander(
                "Scene Classification Legend",
                expanded=False
            ):

                for label, color in SCL_LEGEND.items():

                    render_color_item(
                        label,
                        color
                    )

        elif layer_type == "rgb":

            st.markdown(
                "**True Color Satellite**"
            )

            st.caption(
                "Natural-colour composite using "
                "Sentinel-2 bands B04, B03 and B02."
            )


# ============================================================
# MAP CONTROL FORM
# ============================================================


def render_map_controls():

    settings = st.session_state.agv_map_settings

    st.subheader("Layer Controls")

    basemap = st.selectbox(
        "Base map",
        BASEMAPS,
        index=BASEMAPS.index(settings["basemap"]),
        key="agv_basemap_selector"
    )

    selected_layers = st.multiselect(
        "Analytical layers",
        list(LAYERS.keys()),
        default=settings["layers"],
        key="agv_layer_selector"
    )

    opacity = st.slider(
        "Layer opacity",
        min_value=0.0,
        max_value=1.0,
        value=settings["opacity"],
        step=0.05,
        key="agv_opacity_slider"
    )

    show_boundary = st.checkbox(
        "Show AOI boundary",
        value=settings["show_boundary"],
        key="agv_boundary_toggle"
    )

    new_settings = {
        "basemap": basemap,
        "layers": selected_layers,
        "opacity": opacity,
        "show_boundary": show_boundary
    }

    if new_settings != settings:

        st.session_state.agv_map_settings = new_settings

        st.session_state.agv_map_revision += 1

    if st.button(
        "RESET MAP VIEW",
        key="agv_reset_map_view",
        use_container_width=True
    ):

        st.session_state.agv_map_revision += 1

    st.caption(
        "Map updates automatically when "
        "layer settings are changed."
    )

    return st.session_state.agv_map_settings



# ============================================================
# BASEMAP CONFIGURATION
# ============================================================

def add_basemap(map_object, basemap):

    if basemap == "Dark Analytical Canvas":

        map_id = map_object.get_name()

        map_object.get_root().header.add_child(

            folium.Element(f"""
                <style>

                    #{map_id} {{
                        background-color: #0D1B2A;
                    }}

                </style>
            """)
        )

    elif basemap == "Satellite":

        folium.TileLayer(

            tiles=(
                "https://server.arcgisonline.com/"
                "ArcGIS/rest/services/"
                "World_Imagery/MapServer/"
                "tile/{z}/{y}/{x}"
            ),

            attr=(
                "Tiles &copy; Esri and "
                "World Imagery contributors"
            ),

            name="Satellite",

            max_zoom=19

        ).add_to(map_object)

    else:

        folium.TileLayer(

            "OpenStreetMap",

            max_zoom=19

        ).add_to(map_object)


# ============================================================
# ANALYTICAL OVERLAYS
# ============================================================

def add_analytical_layers(
    map_object,
    selected_layers,
    opacity
):

    ordered_layers = sorted(

        selected_layers,

        key=lambda name: (

            0
            if LAYERS[name]["type"] == "rgb"
            else 1
        )
    )

    failed_layers = []

    for layer_name in ordered_layers:

        settings = LAYERS[layer_name]

        raster_path = settings["path"]

        if not raster_path.is_file():

            failed_layers.append(
                layer_name
            )

            continue

        try:

            image, layer_bounds = load_overlay(

                file_path=str(raster_path),

                modified_time=(
                    raster_path.stat().st_mtime_ns
                ),

                layer_type=settings["type"],

                cmap=settings.get("cmap"),

                color=settings.get("color"),

                reference_path=str(
                    REFERENCE_PATH
                ),

                reference_modified_time=(
                    REFERENCE_PATH.stat().st_mtime_ns
                )
            )

            folium.raster_layers.ImageOverlay(

                image=image,

                bounds=layer_bounds,

                name=layer_name,

                opacity=opacity,

                interactive=False,

                mercator_project=True

            ).add_to(map_object)

        except Exception as error:

            logger.warning(

                "Layer failure | Layer: %s | Type: %s",

                layer_name,

                type(error).__name__
            )

            failed_layers.append(
                layer_name
            )

    return failed_layers


# ============================================================
# CREATE INTERACTIVE MAP
# ============================================================

def create_map(bounds, settings):

    south, west = bounds[0]

    north, east = bounds[1]

    center_lat = (south + north) / 2

    center_lon = (west + east) / 2

    map_object = folium.Map(

        location=[
            center_lat,
            center_lon
        ],

        zoom_start=12,

        tiles=None,

        control_scale=True,

        prefer_canvas=True,

        min_zoom=3,

        max_zoom=19
    )

    add_basemap(

        map_object,

        settings["basemap"]
    )

    failed_layers = add_analytical_layers(

        map_object,

        settings["layers"],

        settings["opacity"]
    )

    if settings["show_boundary"]:

        folium.Rectangle(

            bounds=bounds,

            color="#22D3EE",

            weight=2,

            fill=False,

            dash_array="8, 6",

            tooltip="Analysis Area of Interest"

        ).add_to(map_object)

    Fullscreen().add_to(
        map_object
    )

    MousePosition(

        position="bottomright",

        separator=" | ",

        prefix="Coordinates:",

        num_digits=6

    ).add_to(map_object)

    MeasureControl(

        position="topleft",

        primary_length_unit="kilometers",

        primary_area_unit="hectares"

    ).add_to(map_object)

    map_object.fit_bounds(
        bounds
    )

    return map_object, failed_layers


# ============================================================
# AOI INFORMATION
# ============================================================

def render_aoi_information(bounds):

    south, west = bounds[0]

    north, east = bounds[1]

    center_lat = (south + north) / 2

    center_lon = (west + east) / 2

    st.subheader("AOI Coordinates")

    st.write(
        f"Latitude: {center_lat:.6f}°"
    )

    st.write(
        f"Longitude: {center_lon:.6f}°"
    )

    st.caption(
        "Geographic coordinates: EPSG:4326"
    )

    st.caption(
        "Web map projection: EPSG:3857"
    )

    st.caption(
        "Source CRS: EPSG:32644"
    )


# ============================================================
# EARTH OBSERVATION PAGE
# ============================================================

def render_earth_observation():

    st.html("""
        <div class="mission-header">

            <div class="mission-title">
                EARTH OBSERVATION
            </div>

            <div class="mission-subtitle">
                GEOSPATIAL VISUALIZATION / LAYER EXPLORER
            </div>

        </div>
    """)

    if not REFERENCE_PATH.is_file():

        st.error(
            "Reference raster is unavailable. "
            "Please restore the analytical dataset."
        )

        return

    initialize_map_state()

    bounds = get_geographic_bounds(
        REFERENCE_PATH
    )

    left, right = st.columns([1, 3])

    # --------------------------------------------------------
    # LEFT CONTROL PANEL
    # --------------------------------------------------------

    with left:

        settings = render_map_controls()
       

        st.divider()

        render_layer_legend(
            settings["layers"]
        )

        st.divider()

        render_aoi_information(
            bounds
        )

    # --------------------------------------------------------
    # RIGHT MAP PANEL
    # --------------------------------------------------------

    with right:

        st.caption(

            f"ACTIVE BASEMAP: {settings['basemap']}"

            f" | ANALYTICAL LAYERS: "

            f"{len(settings['layers'])}"
        )

        with st.spinner(
            "Preparing geospatial visualization..."
        ):

            map_object, failed_layers = create_map(

                bounds,

                settings
            )

        st_folium(

            map_object,

            height=650,

            use_container_width=True,

            returned_objects=[],

            key=(
                f"agv_earth_map_"
                f"{st.session_state.agv_map_revision}"
            )
        )

        if failed_layers:

            for layer_name in failed_layers:

                st.warning(
                    f"Unable to display: {layer_name}"
                )

        if not settings["layers"]:

            st.info(
                "Select an analytical layer "
                "to visualize satellite results."
            )

        if (
            settings["basemap"]
            == "Dark Analytical Canvas"
        ):

            st.caption(
                "Dark analytical canvas does not "
                "require an external basemap service."
            )

    # --------------------------------------------------------
    # INFORMATION AND LIMITATIONS
    # --------------------------------------------------------

    st.divider()

    st.caption(
        "Analytical overlays are derived from processed "
        "Sentinel-2 imagery. Basemap imagery may have "
        "a different acquisition date."
    )

    st.caption(
        "Spectral indices are displayed from -1 to +1. "
        "Classification masks represent threshold-based "
        "estimates, not verified ground truth."
    )

    st.caption(
        "Scene Classification represents satellite scene "
        "quality and surface classes."
    )

    st.caption(
        "External basemaps require internet access "
        "and depend on provider availability."
    )
