import numpy as np


def classify_index(index, threshold):
    """Classify pixels using a strict greater-than threshold."""

    threshold = np.float32(threshold)

    if not np.isfinite(threshold):
        raise ValueError("Threshold must be finite.")

    index = np.ma.masked_invalid(
        np.ma.asarray(index, dtype=np.float32)
    )

    valid_mask = ~np.ma.getmaskarray(index)

    values = index.filled(np.nan)

    detected_mask = (
        (values > threshold)
        & valid_mask
    )

    return valid_mask, detected_mask


def create_classification_mask(index, threshold):
    """Generate a binary classification raster."""

    valid_mask, detected_mask = classify_index(
        index,
        threshold
    )

    classification = np.full(
        valid_mask.shape,
        255,
        dtype=np.uint8
    )

    classification[valid_mask] = 0

    classification[detected_mask] = 1

    return classification