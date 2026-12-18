
# AnantaGeoVision AI (AGV AI)

### Endless skies. Endless possibilities.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-22D3EE)](https://ananta-geovision-ai-efv2zcpeneim4tqs4uwyzs.streamlit.app/)

An AI-powered geospatial intelligence platform for satellite
image analysis, spectral interpretation, land-cover estimation
and conversational Earth observation.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![Rasterio](https://img.shields.io/badge/Geospatial-Rasterio-green)
![Gemini](https://img.shields.io/badge/AI-Google_Gemini-blue)
![Status](https://img.shields.io/badge/Status-MVP-cyan)

---

## Overview

AnantaGeoVision AI integrates satellite remote sensing,
geospatial processing, interactive visualization and
large language model tool calling into a unified
Earth observation platform.

The application transforms processed Sentinel-2 imagery
into interpretable geospatial intelligence, enabling users
to explore environmental characteristics and retrieve
analytical insights through natural-language queries.

Rather than relying solely on language model knowledge,
the AI assistant retrieves numerical results generated
by a dedicated Python geospatial processing engine.

## Project Objectives

- Automate satellite image processing workflows.
- Extract meaningful information from multispectral imagery.
- Estimate vegetation, surface water and potential built-up areas.
- Integrate geospatial analytical tools with an LLM.
- Provide interactive spatial and spectral visualization.
- Export reusable scientific and analytical data products.
- Maintain local analytical functionality when online AI
  services are unavailable.

## Key Features

### Mission Control Dashboard

- Satellite image metadata
- Land-cover area estimates
- Data quality assessment
- Interactive analytical charts
- True-colour satellite imagery

### Earth Observation

- Interactive geospatial map
- OpenStreetMap and satellite basemaps
- Dark analytical canvas
- Eight satellite-derived visualization layers
- Adjustable layer opacity
- Area of interest boundary
- Geographic coordinates and measurement tools

### Spectral Intelligence

- NDVI vegetation analysis
- NDWI surface water analysis
- NDBI potential built-up analysis
- Spectral statistics and histograms
- Interactive threshold adjustment
- Dynamic area and coverage estimation

### AGV AI Assistant

- Google Gemini integration
- Geospatial function calling
- Natural-language analytical queries
- Dataset-grounded numerical responses
- Conversational context
- Automatic retry handling
- Local analytical fallback

### Reports and Data Centre

- CSV analytical reports
- Structured JSON reports
- Scientific GeoTIFF products
- Colourized PNG previews
- Complete ZIP analysis packages


## Application Preview

### Landing Page

![Landing Page](docs/screenshots/landing.png)

### Mission Control Dashboard

![Mission Control](docs/screenshots/dashboard.png)

### Earth Observation

![Earth Observation](docs/screenshots/earth_observation.png)

### Spectral Intelligence

![Spectral Intelligence](docs/screenshots/spectral_intelligence.png)

### AGV AI Assistant

![AI Assistant](docs/screenshots/ai_assistant.png)

### Reports and Data Centre

![Reports](docs/screenshots/reports.png)

## Technical Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [Scientific Methodology](docs/METHODOLOGY.md)


## System Architecture

```mermaid
flowchart TD
    A[Sentinel-2 Multispectral Imagery] --> B[Raster Processing]
    B --> C[Band Alignment Validation]
    C --> D[Scene Classification Masking]
    D --> E[Spectral Index Computation]
    E --> F[Threshold Classification]
    F --> G[Area and Coverage Estimation]
    G --> H[Structured Analytical Reports]
    E --> I[GeoTIFF Products]
    H --> J[Geospatial AI Tools]
    J <--> K[Google Gemini]
    H --> L[Local Analytical Engine]
    K --> M[Streamlit Application]
    L --> M
    I --> M
    H --> M
    M --> N[Interactive Maps]
    M --> O[Analytical Dashboard]
    M --> P[Conversational Assistant]
    M --> Q[Reports and Exports]
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Numerical Computing | NumPy |
| Raster Processing | Rasterio, GDAL |
| Coordinate Transformation | PyProj |
| Remote Sensing | Sentinel-2 Level-2A |
| Artificial Intelligence | Google Gemini |
| AI Integration | Google Gen AI SDK, Function Calling |
| Frontend | Streamlit, HTML, CSS |
| Geospatial Visualization | Folium, Leaflet |
| Data Visualization | Plotly, Matplotlib |
| Image Processing | Pillow |
| Data Management | Pandas, JSON, CSV |
| Testing | Pytest |
| Version Control | Git |

## Satellite Dataset

The demonstration dataset consists of processed Sentinel-2
multispectral imagery covering a region of Hyderabad, India,
including the Hussain Sagar area.

| Parameter | Value |
|---|---|
| Satellite | Sentinel-2 |
| Product Level | Level-2A |
| Coordinate Reference System | EPSG:32644 |
| Raster Width | 2060 pixels |
| Raster Height | 1399 pixels |
| Total Pixels | 2,881,940 |
| Study Area | 256.08 km² |
| Valid Analytical Pixels | 2,879,415 |
| Valid Data Coverage | 99.91% |

### Spectral Bands

| Band | Description |
|---|---|
| B02 | Blue |
| B03 | Green |
| B04 | Red |
| B08 | Near Infrared |
| B11 | Shortwave Infrared |
| SCL | Scene Classification |

## Spectral Analysis

### Normalized Difference Vegetation Index

NDVI = (NIR - Red) / (NIR + Red)

Default vegetation threshold: NDVI > 0.3

### Normalized Difference Water Index

NDWI = (Green - NIR) / (Green + NIR)

Default water threshold: NDWI > 0.0

### Normalized Difference Built-up Index

NDBI = (SWIR - NIR) / (SWIR + NIR)

Default potential built-up threshold: NDBI > 0.2

## Demonstration Results

| Analytical Category | Estimated Area | Valid Area Coverage |
|---|---:|---:|
| Surface Water | 5.31 km² | 2.07% |
| Vegetation | 106.93 km² | 41.79% |
| Potential Built-up Area | 3.54 km² | 1.38% |

### Spectral Statistics

| Statistic | NDVI | NDWI | NDBI |
|---|---:|---:|---:|
| Minimum | -0.4634 | -0.8425 | -0.7462 |
| Maximum | 0.9149 | 0.5699 | 0.6205 |
| Mean | 0.2937 | -0.3145 | -0.0232 |
| Standard Deviation | 0.2157 | 0.1955 | 0.1343 |

Land-cover coverage is calculated using valid analytical
pixels. Categories may overlap and should not be interpreted
as a mutually exclusive land-cover classification.

## AI Tool Integration

The conversational assistant retrieves structured analytical
information through dedicated geospatial functions.

| Tool | Purpose |
|---|---|
| get_water_analysis | Surface water estimation |
| get_vegetation_analysis | Vegetation coverage |
| get_builtup_analysis | Potential built-up estimation |
| get_cloud_analysis | Image quality assessment |
| get_image_metadata | Raster metadata |
| get_spectral_statistics | Spectral index statistics |
| get_analysis_summary | Complete analytical summary |
| get_analysis_limitations | Scientific limitations |

### Example Queries

- How much surface water is present in this region?
- What percentage of the region contains vegetation?
- What is the estimated built-up area?
- Explain the NDVI, NDWI and NDBI statistics.
- What are the limitations of this analysis?

## Project Structure

```text
ananta-geovision-ai/
├── app.py
├── frontend/
│   ├── landing.py
│   ├── dashboard.py
│   ├── earth_observation.py
│   ├── spectral_viewer.py
│   ├── chatbot.py
│   ├── reports.py
│   ├── map_utils.py
│   ├── data_loader.py
│   ├── error_handler.py
│   └── styles.css
├── geospatial/
│   ├── raster_reader.py
│   ├── band_loader.py
│   ├── spectral_indices.py
│   ├── cloud_mask.py
│   ├── classification.py
│   ├── area_calculator.py
│   ├── raster_writer.py
│   └── pipeline.py
├── llm/
│   ├── config.py
│   ├── agent.py
│   ├── tools.py
│   ├── retry_handler.py
│   └── offline_engine.py
├── visualization/
├── tests/
├── assets/
├── data/
├── outputs/
├── docs/
├── .streamlit/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Obtain the Repository

Download or clone the repository after publication.

Navigate to the project directory.

### 2. Create a Virtual Environment

Python 3.12 is the intended development environment.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Gemini (Optional)

Create a `.env` file using `.env.example` as a template.

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

A valid Gemini API key is required for online conversational
AI functionality.

The local analytical assistant can operate without an API key
using the saved analytical dataset.

Never commit API credentials to version control.

### 5. Launch the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in the terminal.

## Geospatial Processing Pipeline

To regenerate analytical products, place the required
aligned multispectral imagery and scene classification
data inside `data/raw/`.

Run:

```bash
python -m geospatial.pipeline
```

The pipeline generates spectral indices, classification
masks, analytical reports and satellite visualization products.

Raw source imagery is required for pipeline regeneration
but is not required for exploring the prepared demonstration
dataset.

## Testing and Validation

The project includes automated tests for:

- Spectral index calculations
- Safe numerical division
- Threshold classification
- Area estimation
- Cloud masking
- Raster metadata consistency
- GeoTIFF output validation
- AI tool responses
- Retry handling
- Local analytical fallback

Run unit tests:

```bash
python -m pytest tests/ -v
```

Validate geospatial products:

```bash
python -m tests.validate_outputs
```

Full raster validation requires the original reference imagery.

Computational validation establishes analytical consistency,
not independent real-world classification accuracy.


## Reliability and Security

- Environment-based API credential management
- Bounded data caching
- Portable analytical output paths
- Temporary AI service retry handling
- Local analytical fallback
- Frontend error recovery
- Sanitized chatbot error messages
- Git exclusion of sensitive configuration files

## Scientific Limitations

- The current MVP analyzes a prepared satellite dataset.
- Live satellite acquisition is not implemented.
- Spectral thresholds require local calibration.
- NDBI may confuse bare soil with built-up surfaces.
- Land-cover categories may overlap.
- Scene Classification is not independent ground truth.
- AI-generated interpretations require verification.
- External basemaps depend on network and provider availability.

## Future Roadmap

- Automated satellite imagery acquisition
- Interactive area of interest selection
- Multi-temporal change detection
- U-Net-based semantic segmentation
- Deep learning land-cover classification
- Multi-region analytical support
- Object detection from high-resolution imagery
- Independent ground-truth accuracy assessment
- Local LLM integration
- FastAPI-based backend services
- Scalable cloud architecture

## Potential Applications

- Earth observation
- Environmental monitoring
- Water resource assessment
- Urban development analysis
- Agricultural monitoring
- Disaster assessment
- Aerospace geospatial intelligence research

## Data and Acknowledgements

- European Union Copernicus Programme
- European Space Agency Sentinel-2 mission
- Google Gemini
- OpenStreetMap contributors
- Esri World Imagery contributors
- Open-source Python geospatial community

## Author

**Suma Dandi**

Aspiring Geospatial AI Engineer

Areas of interest:

- Artificial Intelligence
- Satellite Image Analysis
- Remote Sensing
- Geospatial Engineering
- Deep Learning
- Aerospace Applications

---

**AnantaGeoVision AI**

*Endless skies. Endless possibilities.*
