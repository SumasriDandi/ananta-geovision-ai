
# AnantaGeoVision AI — System Architecture

## 1. Architectural Overview

AnantaGeoVision AI follows a modular, layered architecture
that separates geospatial computation, artificial intelligence,
data management and user interaction.

The architecture consists of five primary layers:

1. Satellite Data Layer
2. Geospatial Processing Layer
3. Analytical Data Layer
4. Artificial Intelligence Layer
5. Presentation Layer

## 2. High-Level Architecture

```mermaid
flowchart TD
    A[Sentinel-2 Level-2A Data] --> B[Geospatial Processing Engine]

    B --> C[Band Alignment Validation]
    C --> D[SCL Quality Masking]
    D --> E[Spectral Index Computation]
    E --> F[Threshold Classification]
    F --> G[Area Estimation]

    E --> H[GeoTIFF Products]
    F --> H
    G --> I[JSON Analytical Reports]

    I --> J[Geospatial Tool Interface]
    J <--> K[Google Gemini Agent]
    I --> L[Local Analytical Engine]

    H --> M[Streamlit Frontend]
    I --> M
    K --> M
    L --> M

    M --> N[Mission Control]
    M --> O[Earth Observation]
    M --> P[Spectral Intelligence]
    M --> Q[AI Assistant]
    M --> R[Reports and Data Centre]
```

## 3. Satellite Data Layer

The system processes aligned Sentinel-2 multispectral
raster products.

Input data:

- B02: Blue
- B03: Green
- B04: Red
- B08: Near Infrared
- B11: Shortwave Infrared
- Scene Classification Layer

Raster metadata includes:

- Coordinate reference system
- Affine transformation
- Spatial resolution
- Raster dimensions
- Geographic bounds
- Pixel area

## 4. Geospatial Processing Layer

The geospatial engine is responsible for numerical
computation and scientific data generation.

| Module | Responsibility |
|---|---|
| raster_reader.py | Raster metadata and inspection |
| band_loader.py | Spectral band loading and alignment |
| cloud_mask.py | Scene classification quality masking |
| spectral_indices.py | NDVI, NDWI and NDBI computation |
| classification.py | Shared threshold classification |
| area_calculator.py | Area and coverage estimation |
| raster_writer.py | Georeferenced analytical products |
| pipeline.py | Processing workflow orchestration |

## 5. Analytical Data Layer

The processing pipeline generates reusable analytical
products that are independent of the AI service.

Products include:

- NDVI GeoTIFF
- NDWI GeoTIFF
- NDBI GeoTIFF
- Surface water mask
- Vegetation mask
- Potential built-up mask
- Scene classification raster
- True-colour satellite composite
- Structured JSON analytical reports

The saved analytical reports act as the primary numerical
data source for the conversational assistant.

## 6. Artificial Intelligence Layer

The AI layer integrates Google Gemini with dedicated
geospatial analytical functions.

```mermaid
sequenceDiagram
    participant U as User
    participant F as Streamlit
    participant A as AGV AI Agent
    participant G as Gemini
    participant T as Geospatial Tools
    participant D as Analytical Report

    U->>F: Submit question
    F->>A: Process request
    A->>G: Question and tool definitions
    G->>T: Request analytical function
    T->>D: Retrieve saved results
    D-->>T: Structured numerical data
    T-->>G: Function result
    G-->>A: Analytical interpretation
    A-->>F: Generated response
    F-->>U: Display answer
```

The language model interprets analytical results rather
than directly performing raster calculations.

## 7. Reliability Architecture

The application implements two analytical operating modes:

- Online conversational AI using Google Gemini.
- Local analytical mode using predefined analytical queries.

```mermaid
flowchart TD
    A[User Question] --> B{Gemini Agent Available?}
    B -->|Yes| C[Gemini Request]
    B -->|No| F[Local Analytical Engine]
    C --> D{Request Successful?}
    D -->|Yes| G[AI Response]
    D -->|Temporary Failure| E[Retry Handler]
    E --> C
    E -->|Retries Exhausted| F
    F --> H[Saved Analytical Results]
    H --> I[Local Response]
```

Local analytical mode does not provide full conversational
reasoning or unrestricted natural-language understanding.

## 8. Presentation Layer

The Streamlit frontend contains six application pages:

1. Landing Page
2. Mission Control
3. Earth Observation
4. Spectral Intelligence
5. AGV AI Assistant
6. Reports and Data Centre

The frontend separates presentation logic from geospatial
computation and AI integration.

## 9. Performance Design

- Bounded Streamlit data caching
- Cached raster overlays
- Cached analytical reports
- Cached spectral arrays
- Optimized background assets
- Reusable geospatial products
- Session-specific conversational state

## 10. Security Design

- Environment-based API credential configuration
- Sensitive file exclusion through Git
- Sanitized chatbot error messages
- Frontend error recovery
- Separation of credentials and analytical products

Public deployment requires additional verification of
dependency security, service quotas and data redistribution
permissions.

## 11. Architectural Limitations

The current architecture is a single-scene MVP.

It does not yet implement:

- Automated satellite acquisition
- Distributed raster processing
- Multi-user dataset isolation
- Authentication and authorization
- Deep learning inference
- Real-time satellite monitoring
- Independent classification accuracy validation

## 12. Future Architecture

Future versions may introduce:

- FastAPI backend services
- React frontend
- Spatial database integration
- Cloud object storage
- Automated satellite data acquisition
- Deep learning segmentation
- Multi-temporal change detection
- Distributed geospatial processing
- Local language model integration
