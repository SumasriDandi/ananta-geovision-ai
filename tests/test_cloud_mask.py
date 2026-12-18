import numpy as np

from geospatial.cloud_mask import (
    create_valid_mask,
    apply_cloud_mask
)


def test_valid_scl_classes():

    scl = np.array([
        [4, 5, 6]
    ], dtype=np.uint8)

    result = create_valid_mask(scl)

    assert result.all()


def test_invalid_scl_classes():

    scl = np.array([
        [0, 1, 2, 3, 7, 8, 9, 10, 11, 255]
    ], dtype=np.uint8)

    result = create_valid_mask(scl)

    assert not result.any()


def test_mixed_scl_classes():

    scl = np.array([
        [4, 8, 6],
        [3, 5, 9]
    ], dtype=np.uint8)

    expected = np.array([
        [True, False, True],
        [False, True, False]
    ])

    result = create_valid_mask(scl)

    np.testing.assert_array_equal(
        result,
        expected
    )


def test_apply_cloud_mask():

    bands = {

        "red": np.array([
            [100, 200],
            [150, 250]
        ], dtype=np.float32),

        "nir": np.array([
            [200, 300],
            [250, 350]
        ], dtype=np.float32)
    }

    valid_mask = np.array([
        [True, False],
        [True, False]
    ])

    result = apply_cloud_mask(
        bands,
        valid_mask
    )

    for band in result.values():

        np.testing.assert_array_equal(
            np.ma.getmaskarray(band),
            ~valid_mask
        )


def test_existing_mask_preserved():

    bands = {

        "red": np.ma.array(
            [[100, 200, 300]],
            mask=[[True, False, False]],
            dtype=np.float32
        )
    }

    valid_mask = np.array([
        [True, False, True]
    ])

    result = apply_cloud_mask(
        bands,
        valid_mask
    )

    expected = [[True, True, False]]

    np.testing.assert_array_equal(
        np.ma.getmaskarray(result["red"]),
        expected
    )


def test_valid_pixel_values_preserved():

    bands = {

        "red": np.array(
            [[100, 200, 300]],
            dtype=np.float32
        )
    }

    valid_mask = np.array([
        [True, False, True]
    ])

    result = apply_cloud_mask(
        bands,
        valid_mask
    )

    np.testing.assert_array_equal(
        result["red"].compressed(),
        [100, 300]
    )