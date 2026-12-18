import numpy as np
import pytest

from geospatial.spectral_indices import (
    normalized_difference,
    calculate_all_indices
)


def test_normalized_difference():

    first = np.array(
        [200, 100, 50],
        dtype=np.float32
    )

    second = np.array(
        [100, 100, 150],
        dtype=np.float32
    )

    result = normalized_difference(first, second)

    expected = np.array([
        1 / 3,
        0.0,
        -0.5
    ])

    np.testing.assert_allclose(
        result,
        expected,
        atol=1e-6
    )


def test_zero_denominator():

    first = np.array([0], dtype=np.float32)

    second = np.array([0], dtype=np.float32)

    result = normalized_difference(first, second)

    assert np.ma.getmaskarray(result)[0]


def test_masked_input():

    first = np.ma.array(
        [200, 100],
        mask=[False, True],
        dtype=np.float32
    )

    second = np.array(
        [100, 50],
        dtype=np.float32
    )

    result = normalized_difference(first, second)

    assert np.ma.getmaskarray(result).tolist() == [
        False, True
    ]


def test_invalid_input():

    first = np.array(
        [np.nan, np.inf, 200],
        dtype=np.float32
    )

    second = np.array(
        [100, 100, 100],
        dtype=np.float32
    )

    result = normalized_difference(first, second)

    assert np.ma.getmaskarray(result).tolist() == [
        True, True, False
    ]


@pytest.fixture
def sample_bands():

    return {

        "blue": np.array(
            [[100, 100]],
            dtype=np.float32
        ),

        "green": np.array(
            [[200, 100]],
            dtype=np.float32
        ),

        "red": np.array(
            [[100, 200]],
            dtype=np.float32
        ),

        "nir": np.array(
            [[300, 100]],
            dtype=np.float32
        ),

        "swir": np.array(
            [[100, 300]],
            dtype=np.float32
        )
    }


def test_ndvi(sample_bands):

    indices = calculate_all_indices(sample_bands)

    expected = [[0.5, -1 / 3]]

    np.testing.assert_allclose(
        indices["NDVI"],
        expected,
        atol=1e-6
    )


def test_ndwi(sample_bands):

    indices = calculate_all_indices(sample_bands)

    expected = [[-0.2, 0.0]]

    np.testing.assert_allclose(
        indices["NDWI"],
        expected,
        atol=1e-6
    )


def test_ndbi(sample_bands):

    indices = calculate_all_indices(sample_bands)

    expected = [[-0.5, 0.5]]

    np.testing.assert_allclose(
        indices["NDBI"],
        expected,
        atol=1e-6
    )


def test_all_indices_available(sample_bands):

    indices = calculate_all_indices(sample_bands)

    assert set(indices.keys()) == {
        "NDVI", "NDWI", "NDBI"
    }


def test_index_output_shape(sample_bands):

    indices = calculate_all_indices(sample_bands)

    for index in indices.values():

        assert index.shape == (1, 2)