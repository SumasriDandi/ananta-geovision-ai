import numpy as np
import pytest

from geospatial.area_calculator import (
    calculate_area,
    calculate_water_area,
    calculate_vegetation_area,
    calculate_builtup_area
)


@pytest.fixture
def sample_index():

    return np.array([
        [0.1, 0.4, 0.6],
        [0.3, -0.2, 0.8]
    ], dtype=np.float32)


def test_detected_pixel_count(sample_index):

    result = calculate_area(
        sample_index,
        pixel_area=100,
        threshold=0.3,
        category="Vegetation"
    )

    assert result["detected_pixels"] == 3


def test_area_square_metres(sample_index):

    result = calculate_area(
        sample_index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["estimated_area_m2"] == 300


def test_area_hectares(sample_index):

    result = calculate_area(
        sample_index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["estimated_area_hectares"] == (
        pytest.approx(0.03)
    )


def test_area_square_kilometres(sample_index):

    result = calculate_area(
        sample_index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["estimated_area_km2"] == (
        pytest.approx(0.0003)
    )


def test_coverage_percentage(sample_index):

    result = calculate_area(
        sample_index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["coverage_percent"] == 50.0


def test_invalid_pixel_handling():

    index = np.array(
        [0.5, 0.1, np.nan, np.inf],
        dtype=np.float32
    )

    result = calculate_area(
        index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["total_pixels"] == 4

    assert result["valid_pixels"] == 2

    assert result["invalid_pixels"] == 2

    assert result["detected_pixels"] == 1

    assert result["coverage_percent"] == 50.0


def test_no_detected_pixels():

    index = np.array(
        [0.1, 0.2],
        dtype=np.float32
    )

    result = calculate_area(
        index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["detected_pixels"] == 0

    assert result["estimated_area_m2"] == 0

    assert result["coverage_percent"] == 0


def test_all_invalid_pixels():

    index = np.array(
        [np.nan, np.nan],
        dtype=np.float32
    )

    result = calculate_area(
        index,
        100,
        0.3,
        "Vegetation"
    )

    assert result["valid_pixels"] == 0

    assert result["detected_pixels"] == 0

    assert result["coverage_percent"] is None


def test_default_water_threshold():

    index = np.array(
        [-0.1, 0.0, 0.1],
        dtype=np.float32
    )

    result = calculate_water_area(index, 100)

    assert result["threshold"] == 0.0

    assert result["detected_pixels"] == 1


def test_default_vegetation_threshold():

    index = np.array(
        [0.2, 0.3, 0.4],
        dtype=np.float32
    )

    result = calculate_vegetation_area(index, 100)

    assert result["threshold"] == 0.3

    assert result["detected_pixels"] == 1


def test_default_builtup_threshold():

    index = np.array(
        [0.1, 0.2, 0.3],
        dtype=np.float32
    )

    result = calculate_builtup_area(index, 100)

    assert result["threshold"] == 0.2

    assert result["detected_pixels"] == 1