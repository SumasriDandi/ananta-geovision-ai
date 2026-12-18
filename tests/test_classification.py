import numpy as np
import pytest

from geospatial.classification import (
    classify_index,
    create_classification_mask
)


@pytest.mark.parametrize(
    "threshold",
    [0.0, 0.2, 0.3]
)
def test_threshold_boundary(threshold):

    boundary = np.float32(threshold)

    below = np.nextafter(
        boundary,
        np.float32(-np.inf)
    )

    above = np.nextafter(
        boundary,
        np.float32(np.inf)
    )

    index = np.array(
        [below, boundary, above],
        dtype=np.float32
    )

    valid, detected = classify_index(
        index,
        threshold
    )

    assert valid.tolist() == [
        True, True, True
    ]

    assert detected.tolist() == [
        False, False, True
    ]


def test_invalid_pixels():

    index = np.array(
        [0.1, 0.3, 0.5, np.nan, np.inf],
        dtype=np.float32
    )

    result = create_classification_mask(
        index,
        0.3
    )

    assert result.tolist() == [
        0, 0, 1, 255, 255
    ]


def test_masked_pixels():

    index = np.ma.array(
        [0.5, 0.6, 0.1],
        mask=[False, True, False],
        dtype=np.float32
    )

    result = create_classification_mask(
        index,
        0.3
    )

    assert result.tolist() == [
        1, 255, 0
    ]


def test_mask_data_type():

    index = np.array(
        [0.1, 0.5],
        dtype=np.float32
    )

    result = create_classification_mask(
        index,
        0.3
    )

    assert result.dtype == np.uint8


def test_invalid_threshold():

    with pytest.raises(ValueError):

        classify_index(
            np.array([0.5]),
            np.nan
        )