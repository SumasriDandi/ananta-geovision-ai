
# AnantaGeoVision AI — Scientific Methodology

## 1. Study Area

The demonstration dataset covers a region of Hyderabad,
India, including Hussain Sagar.

| Parameter | Value |
|---|---|
| Sensor | Sentinel-2 |
| Product | Level-2A |
| CRS | EPSG:32644 |
| Dimensions | 2060 × 1399 |
| Pixel Area | 88.8585 m² |
| Study Area | 256.0849 km² |
| Total Pixels | 2,881,940 |
| Valid Pixels | 2,879,415 |

## 2. Processing Workflow

```mermaid
flowchart TD
    A[Multispectral Raster Inputs] --> B[Metadata Validation]
    B --> C[Band Alignment Verification]
    C --> D[Quality Masking]
    D --> E[Spectral Index Computation]
    E --> F[Threshold Classification]
    F --> G[Pixel Counting]
    G --> H[Area and Coverage Estimation]
    H --> I[Analytical Reports]
    E --> J[GeoTIFF Export]
    F --> J
```

## 3. Quality Masking

The system uses Sentinel-2 Scene Classification
information to identify pixels suitable for analysis.

Retained SCL classes:

- Class 4: Vegetation
- Class 5: Non-vegetated surfaces
- Class 6: Water

Other classes are excluded from the analytical
valid-pixel population.

| Quality Metric | Value |
|---|---:|
| Total Pixels | 2,881,940 |
| Valid Pixels | 2,879,415 |
| Excluded Pixels | 2,525 |
| Identified Cloud Pixels | 8 |
| Valid Coverage | 99.9124% |

Excluded pixels should not all be interpreted as clouds.

The demonstration SCL raster was decoded from a
colourized scene classification product.

## 4. Spectral Indices

### NDVI

NDVI = (NIR - Red) / (NIR + Red)

Purpose: Estimate vegetation characteristics.

Default classification threshold: NDVI > 0.3

### NDWI

NDWI = (Green - NIR) / (Green + NIR)

Purpose: Highlight potential surface water.

Default classification threshold: NDWI > 0.0

### NDBI

NDBI = (SWIR - NIR) / (SWIR + NIR)

Purpose: Highlight potential built-up surfaces.

Default classification threshold: NDBI > 0.2

## 5. Numerical Stability

The processing engine uses:

- Float32 spectral arrays
- Safe division
- Invalid-pixel masking
- Consistent threshold precision
- Shared classification logic

Pixels with invalid inputs or undefined index values
are excluded from the corresponding analytical results.

## 6. Area Estimation

For an affine raster transformation:

Pixel Area = abs(a × e - b × d)

For the demonstration raster, the projected CRS uses
metres, giving a pixel area in square metres.

Estimated Area = Detected Pixels × Pixel Area

Area in km² = Estimated Area in m² / 1,000,000

Area in hectares = Estimated Area in m² / 10,000

Coverage (%) = Detected Pixels / Valid Pixels × 100

## 7. Analytical Results

| Category | Detected Pixels | Area (km²) | Coverage |
|---|---:|---:|---:|
| Surface Water | 59,741 | 5.3085 | 2.0748% |
| Vegetation | 1,203,348 | 106.9277 | 41.7914% |
| Potential Built-up | 39,820 | 3.5383 | 1.3829% |

These categories are independent threshold-based estimates
and may overlap.

## 8. Spectral Statistics

| Statistic | NDVI | NDWI | NDBI |
|---|---:|---:|---:|
| Minimum | -0.4634 | -0.8425 | -0.7462 |
| Maximum | 0.9149 | 0.5699 | 0.6205 |
| Mean | 0.2937 | -0.3145 | -0.0232 |
| Standard Deviation | 0.2157 | 0.1955 | 0.1343 |

## 9. Geospatial Visualization

Analytical raster products retain their source
coordinate reference system.

For web visualization, raster overlays are transformed
to geographic coordinates and displayed using a
Web Mercator map.

Resampling methods:

- Bilinear interpolation for continuous spectral data.
- Nearest-neighbour interpolation for categorical masks.

Visualization resampling does not modify the original
analytical GeoTIFF products.

## 10. Output Encoding

Spectral index rasters:

- Float32
- NoData value: -9999

Binary classification masks:

- 0: Valid, not detected
- 1: Valid, detected
- 255: Invalid or excluded

Colourized PNG previews are intended for visual
interpretation, not georeferenced numerical analysis.

## 11. Validation Strategy

The project includes tests for:

- Spectral index formulas
- Safe numerical division
- Invalid-pixel handling
- Threshold boundary conditions
- Area and coverage calculations
- Raster metadata consistency
- Classification mask consistency
- AI tool data retrieval

These tests establish computational consistency.

Independent reference labels are required to evaluate
classification accuracy using metrics such as precision,
recall, F1-score and intersection over union.

## 12. Scientific Limitations

- Spectral thresholds require local calibration.
- Mixed pixels can affect classification.
- NDBI may confuse bare soil with built-up surfaces.
- Water and vegetation estimates may contain errors.
- SCL quality masking is not independent ground truth.
- Land-cover categories may overlap.
- Results represent a prepared satellite scene.
- Basemap imagery may have a different acquisition date.
- No independent classification accuracy is claimed.
