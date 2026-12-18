from pathlib import Path
from io import BytesIO

import numpy as np
import rasterio

from PIL import Image
from matplotlib import colormaps


# ==========================================
# VISUALIZATION CONFIGURATION
# ==========================================

INDEX_COLORMAPS = {
    "ndvi.tif": "RdYlGn",
    "ndwi.tif": "BrBG",
    "ndbi.tif": "RdYlBu_r"
}


MASK_COLORS = {
    "water_mask.tif": (56, 189, 248),
    "vegetation_mask.tif": (16, 185, 129),
    "builtup_mask.tif": (245, 158, 11)
}


SCL_COLORS = {
    0: (0, 0, 0),
    1: (255, 0, 0),
    2: (47, 47, 47),
    3: (100, 50, 0),
    4: (0, 160, 0),
    5: (255, 230, 90),
    6: (0, 0, 255),
    7: (128, 128, 128),
    8: (192, 192, 192),
    9: (255, 255, 255),
    10: (100, 200, 255),
    11: (255, 150, 255)
}


# ==========================================
# READ RASTER
# ==========================================

def read_raster(file_path):

    with rasterio.open(file_path) as src:

        array = src.read(1, masked=True)

        array = array.astype(np.float32)

        return array.filled(np.nan)


# ==========================================
# SPECTRAL INDEX PREVIEW
# ==========================================

def colorize_index(array, cmap_name):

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

    rgba = (cmap(normalized) * 255).astype(
        np.uint8
    )

    rgba[~valid] = (0, 0, 0, 0)

    return rgba


# ==========================================
# CLASSIFICATION MASK PREVIEW
# ==========================================

def colorize_mask(array, color):

    rgba = np.zeros(
        (*array.shape, 4),
        dtype=np.uint8
    )

    valid = np.isfinite(array)

    detected = valid & (array == 1)

    not_detected = valid & (array == 0)

    rgba[not_detected] = (
        13, 27, 42, 255
    )

    rgba[detected] = (*color, 255)

    return rgba


# ==========================================
# SCENE CLASSIFICATION PREVIEW
# ==========================================

def colorize_scl(array):

    rgba = np.zeros(
        (*array.shape, 4),
        dtype=np.uint8
    )

    for class_id, color in SCL_COLORS.items():

        if class_id == 0:
            continue

        mask = array == class_id

        rgba[mask] = (*color, 255)

    return rgba


# ==========================================
# GENERATE RASTER PREVIEW
# ==========================================

def create_raster_preview(file_path):

    file_path = Path(file_path)

    if not file_path.is_file():

        raise FileNotFoundError(file_path)

    filename = file_path.name.lower()

    array = read_raster(file_path)

    if filename in INDEX_COLORMAPS:

        return colorize_index(
            array,
            INDEX_COLORMAPS[filename]
        )

    elif filename in MASK_COLORS:

        return colorize_mask(
            array,
            MASK_COLORS[filename]
        )

    elif filename == "scl.tif":

        return colorize_scl(array)

    raise ValueError(
        f"Unsupported raster: {filename}"
    )


# ==========================================
# CONVERT PREVIEW TO PNG BYTES
# ==========================================

def create_png_bytes(file_path):

    rgba = create_raster_preview(file_path)

    image = Image.fromarray(rgba)

    buffer = BytesIO()

    image.save(
        buffer,
        format="PNG"
    )

    return buffer.getvalue()


# ==========================================
# SAVE ALL PREVIEWS
# ==========================================

def generate_all_previews(
    input_dir,
    output_dir
):

    input_dir = Path(input_dir)

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    filenames = [
        *INDEX_COLORMAPS.keys(),
        *MASK_COLORS.keys(),
        "scl.tif"
    ]

    for filename in filenames:

        source = input_dir / filename

        if not source.is_file():

            print(f"[MISSING] {filename}")

            continue

        destination = (
            output_dir /
            f"{source.stem}_preview.png"
        )

        destination.write_bytes(
            create_png_bytes(source)
        )

        print(f"[SUCCESS] {destination.name}")


if __name__ == "__main__":

    project_root = (
        Path(__file__).resolve().parent.parent
    )

    generate_all_previews(
        project_root / "outputs" / "geotiffs",
        project_root / "outputs" / "previews"
    )