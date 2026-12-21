# 🌐 ARLINGTON LIVE (Intelligent Navigation Platform & 3D Digital Twin)

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18.3-61DAFB.svg?style=flat&logo=react&logoColor=black)](https://react.dev/)
[![MapLibre GL](https://img.shields.io/badge/MapLibre_GL-4.1-3969EC.svg?style=flat&logo=maplibre&logoColor=white)](https://maplibre.org/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF.svg?style=flat&logo=vite&logoColor=white)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-38B2AC.svg?style=flat&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **Arlington Live** is an open-source, full-stack intelligent navigation platform and architectural digital twin engineered specifically for **Arlington, Texas**. It combines authoritative open geospatial data from the City of Arlington, live dynamic routing, probabilistic traffic signal countdown inference, sub-meter photorealistic satellite imagery, authentic 3D architectural landmarks, and strict real-time telemetry contracts with **zero fabricated data**.

---

## 📸 Live Visual Interface & Screenshots

### 1. Photorealistic Satellite Orthophoto Basemap
> Full aerial perspective over Arlington showcasing high-resolution orthophoto imagery, the Entertainment District, major highway corridors (I-30, Hwy 360), and the dynamic navigation cockpit overlay.

![Arlington Live Satellite Overview](docs/screenshots/map_overview.png)

---

### 2. 3D Architectural Digital Twin (AT&T Stadium & Entertainment District)
> Sub-meter close-up of AT&T Stadium with authentic curved 14-vertex architectural roof geometries, semi-translucent glass digital twin shading (allowing physical stadium roof features to shine through), interactive landmark beacon badges, and detailed venue inspection cards.

![3D Architectural Digital Twin](docs/screenshots/3d_digital_twin.png)

---

### 3. Live Data Health Inspector & Upstream Circuit Breakers
> Real-time diagnostic telemetry modal monitoring upstream API latencies, circuit breaker states (`CLOSED`, `OPEN`, `HALF_OPEN`), data freshness engines, and strict provenance verification.

![Live Data Health Inspector](docs/screenshots/health_inspector.png)

---

## 🏛️ System Architecture

### Master Full-Stack Architecture

The platform is structured into a resilient decoupled architecture: high-frequency ingestion workers, circuit-breaker-wrapped provider adapters, Pydantic live data envelopes, and a hardware-accelerated MapLibre GL frontend engine.

```mermaid
flowchart TD
    subgraph Upstream_Data_Plane ["🌐 Upstream Public Geospatial Sources"]
        AGIS["City of Arlington Open Data<br/>(ArcGIS REST Transportation Layers)"]
        OSM["OpenStreetMap Nominatim<br/>(Bounded BBox Geocoding)"]
        OSRM["Dynamic Routing Engine<br/>(OSRM / Multi-Factor Valhalla)"]
        ESRI["Esri World Imagery & Carto<br/>(Sub-Meter Aerial Orthophotos)"]
        STAC["Microsoft Planetary Computer<br/>(Sentinel-2 / NAIP STAC API)"]
    end

    subgraph Backend_Gateway ["⚡ FastAPI Intelligence Gateway (Port 8000)"]
        CB["Central Circuit Breakers<br/>(CLOSED • OPEN • HALF-OPEN)"]
        SCHED["Ingestion Scheduler Loop<br/>(Async Lifespan Background Worker)"]
        REG["Source Health Registry<br/>(Latency, Reliability, Prioritization)"]
        FRESH["Freshness & TTL Engine<br/>(Dynamic Expiration & State Degradation)"]
        SIG_MDL["Signal Phase Inference Model<br/>(Probabilistic Cycle Countdown)"]
        ROUTER["Alternative Route Synthesizer<br/>(5 Driving Utility Profiles + NLP Safety)"]
        BLD_PROV["Architectural 3D Twin Provider<br/>(Curved Landmark Geometries)"]
    end

    subgraph Frontend_Client ["🖥️ Arlington Live Web UI (Port 3000)"]
        STORE["Zustand Navigation Store<br/>(Positioning, Active Route, Layers)"]
        CANVAS["MapLibre GL Map Canvas<br/>(WebGL 3D Extrusion & Satellite Layers)"]
        HUD["Driver Cockpit HUD<br/>(Speedometer, Maneuver, Next Signal)"]
        HEALTH_UI["Data Health Drawer<br/>(Circuit Audit & Telemetry Inspector)"]
        LANDMARK_UI["Landmark Card<br/>(Photo Banner, Capacity, 3D Elevation)"]
    end

    AGIS -->|ArcGIS REST| CB
    OSM -->|HTTP REST| CB
    OSRM -->|HTTP Dynamic Engine| CB
    ESRI -->|WMTS / TileXYZ| CANVAS
    STAC -->|STAC JSON| CB

    CB --> SCHED
    SCHED --> REG
    REG --> FRESH
    FRESH --> SIG_MDL
    FRESH --> ROUTER
    FRESH --> BLD_PROV

    SIG_MDL -->|"LiveDataEnvelope[SignalValue]"| STORE
    ROUTER -->|"LiveDataEnvelope[RouteValue]"| STORE
    BLD_PROV -->|GeoJSON FeatureCollection| CANVAS
    REG -->|"DataSourceInfo[]"| HEALTH_UI

    STORE --> CANVAS
    STORE --> HUD
    STORE --> LANDMARK_UI
    STORE --> HEALTH_UI
```

---

### The Canonical Live Data Contract & Truth Pipeline

Every piece of telemetry exchanged across the system is wrapped inside the canonical **`LiveDataEnvelope<T>`**. Hardcoded facts and fabricated countdowns are fundamentally prohibited.

```mermaid
sequenceDiagram
    autonumber
    actor Driver as Vehicle / Driver UI
    participant Gateway as FastAPI Gateway
    participant Breaker as Circuit Breaker & Registry
    participant Upstream as City GIS / OSRM / Sensor
    participant Freshness as Freshness Engine

    Driver->>Gateway: Request Live Data (e.g., Signals, Routes, Twin)
    Gateway->>Breaker: Query Upstream Provider
    alt Circuit is CLOSED (Normal)
        Breaker->>Upstream: Execute Live Network Fetch
        Upstream-->>Breaker: Upstream Response Payload
        Breaker->>Freshness: Wrap in LiveDataEnvelope<T>
        Note over Freshness: Assigns Status (LIVE / SYNCHRONIZED / PREDICTED)<br/>Computes dynamic expires_at timestamp
        Freshness-->>Gateway: Sealed Canonical Envelope
    else Circuit is OPEN (Upstream Outage / Rate Limit)
        Breaker-->>Gateway: Fallback to Locally Synchronized Store
        Note over Gateway: Labeled SYNCHRONIZED (Confidence: 0.96)<br/>Degrades gracefully without breaking UI
    end
    Gateway-->>Driver: Return Canonical Envelope with Truth Badge
    Driver->>Driver: Render TruthBadge (e.g. PREDICTED • 88% Confidence)
```

---

## 🎯 Key Architectural Pillars

### 1. The Five Canonical Data States

To ensure absolute transparency and prevent misleading countdowns or synthetic traffic timers, all platform data is classified into one of five states:

| Truth State | Indicator Badge | Definition | System Behavior |
| :--- | :--- | :--- | :--- |
| **`LIVE`** | 🟢 Vibrant Emerald | Direct real-time telemetry received seconds ago | Dynamic OSRM driving routes, active vehicle GPS coordinates. |
| **`OBSERVED`** | 🔵 Cyan Blue | Direct physical observation recorded in imagery catalog or database | Sentinel-2 satellite passes, USGS NAIP aerial captures. |
| **`SYNCHRONIZED`** | 🌿 Forest Green | Authoritative source mirrored via background sync worker | City of Arlington ArcGIS transportation layers and 3D building footprints. |
| **`PREDICTED`** | 🟣 Electric Purple | Model inference with explicit confidence score | Probabilistic traffic signal countdown timer and green phase window. |
| **`STALE`** | 🔴 Rose Red | Data has exceeded maximum allowed staleness TTL | Automatic safety degradation warning the driver of expired data. |

---

### 2. Multi-Profile Intelligent Driving Router

The routing subsystem computes 5 distinct driving profiles for any pair of coordinates in Arlington:

1. **`fastest`**: Prioritizes minimum travel duration via arterial boulevards and highways.
2. **`easiest`**: Balances travel time with smooth, wide multi-lane boulevards.
3. **`fewest_turns`**: Minimizes directional turn penalties to reduce driver cognitive load.
4. **`fewest_intersections`**: Avoids signal-dense downtown corridors (e.g. Abram St & Center St).
5. **`most_predictable`**: Optimizes for corridor signal synchronization and green wave potential.

Every route passes through a **Geometric NLP Safety Validator** verifying bearing alignment, distance feasibility, and instruction sanity before reaching the driver.

---

### 3. Traffic Signal Countdown Inference

Rather than fabricating an authoritative countdown from a static signal-location dataset, Arlington Live pairs the City's signal coordinates with an in-memory phase inference engine:
- Computes cycle length (60s to 120s based on roadway hierarchy).
- Predicts remaining phase duration with explicit green/yellow/red probabilities.
- Displays a prominent **PREDICTED** truth badge so drivers understand it is an intelligent model estimate, not an official municipal countdown.

---

### 4. Authentic 3D Architectural Digital Twin

- **No Crude Rectangular Blocks**: Landmarks are modeled with authentic multi-vertex curved footprints matching actual physical perimeters (e.g., AT&T Stadium's 14-point elliptical arch dome, Globe Life Field's 9-point asymmetric retractable roof).
- **Semi-Translucent Architectural Glass**: Fill extrusion opacity is balanced at `0.48 - 0.52` in satellite mode, enabling physical aerial details (such as the white stadium roof lettering and field geometry) to remain clearly visible beneath an ethereal 3D glass envelope.
- **Interactive Landmark Beacons**: Floating emoji badges (`🏈 AT&T Stadium`, `⚾ Globe Life Field`, `🎓 UT Arlington`, `🎢 Six Flags Derrick`) allow one-click camera flyovers and instant route calculation.

---

### 5. Dynamic 4-Mode Map Layout Switcher

Switch between 4 curated basemaps with a single tap:
- **`🛰️ Sat` (Default)**: Sub-meter Esri World Imagery orthophoto with clean Carto Voyager labels.
- **`🌲 Scenic`**: Natural outdoor OpenFreeMap Liberty vector cartography.
- **`🌃 Night`**: High-contrast Obsidian dark vector cartography for night driving.
- **`🗺️ Day`**: Clean Positron daytime cartographic vector styling.

---

## 🛠️ Technical Specifications & Stack

### Backend
- **Framework**: Python 3.12, FastAPI, Uvicorn (ASGI)
- **Data Modeling & Validation**: Pydantic v2 with strict generic type constraints (`LiveDataEnvelope[T]`)
- **HTTP & Resilience Layer**: `httpx` async client with exponential backoff and 3-state Circuit Breakers
- **Testing**: `pytest`, `pytest-asyncio`, `anyio` (28/28 unit and integration tests passing)

### Frontend
- **Framework**: React 18, Vite 5, TypeScript 5
- **Mapping Engine**: MapLibre GL v4 (Hardware WebGL fill-extrusion and raster tile pipelines)
- **State Management**: Zustand v4 (reactive telemetry store with decoupled sub-state selectors)
- **Styling**: Tailwind CSS v3, Lucide React icons, Glassmorphism backdrop filters

---

## 🚀 Quick Start Guide

### Prerequisites
- **Python**: 3.12+
- **Node.js**: 18+ or 20+ (supports Windows `ia32` and `x64`, macOS, Linux)
- **Browser**: Chrome or Edge (recommended for WebGL hardware acceleration)

---

### Step 1: Clone Repository
```bash
git clone https://github.com/your-repo/arlington-live.git
cd arlington-live
```

---

### Step 2: Backend Setup & Launch
```bash
cd backend
python -m venv .venv

# Windows
.\.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

# Run Unit & Integration Tests
pytest tests/

# Start FastAPI Gateway Server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
*Backend interactive Swagger docs available at: `http://127.0.0.1:8000/docs`*

---

### Step 3: Frontend Setup & Launch
```bash
# In a new terminal
cd frontend
npm install

# Compile production bundle
npm run build

# Start Vite Development Server
npm run dev
```
*Frontend UI accessible at: `http://localhost:3000`*

---

## 📸 Automated Screenshot Scripts

Arlington Live includes automation scripts to capture high-resolution UI screenshots of any viewport or mode using headless Chromium with software WebGL SwiftShader rasterization.

### Run via PowerShell (Windows):
```powershell
powershell -ExecutionPolicy Bypass -File scripts\capture_screenshots.ps1
```

### Run via Python (Cross-Platform):
```bash
python scripts\capture_screenshots.py
```

### Output Files Generated:
- `docs/screenshots/map_overview.png`: High-res aerial satellite basemap view.
- `docs/screenshots/3d_digital_twin.png`: Close-up 3D view of AT&T Stadium with architectural twin.
- `docs/screenshots/health_inspector.png`: Live Data Health & Upstream Circuit Breakers modal.
- `docs/screenshots/scenic_layout.png`: Scenic alpine vector cartography view.
- `docs/screenshots/driver_cockpit.png`: Active navigation cockpit HUD view.

---

## 📡 REST API Reference

| Method | Endpoint | Description | Return Type |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Gateway health check | `{"status": "healthy"}` |
| `GET` | `/api/v1/sources` | Central registry audit and circuit states | `List[DataSourceInfo]` |
| `GET` | `/api/v1/signals` | Arlington synchronized traffic signal envelopes | `List[LiveDataEnvelope[SignalValue]]` |
| `POST` | `/api/v1/route` | Dynamic multi-profile driving route computation | `List[LiveDataEnvelope[RouteValue]]` |
| `GET` | `/api/v1/search` | Bounded OSM Nominatim geocoding | `List[LiveDataEnvelope[PlaceValue]]` |
| `GET` | `/api/v1/buildings` | Synchronized 3D architectural footprints | `List[LiveDataEnvelope[BuildingValue]]` |
| `GET` | `/api/v1/buildings/geojson` | MapLibre-ready 3D extrusion FeatureCollection | `GeoJSON FeatureCollection` |
| `GET` | `/api/v1/buildings/{id}` | Single landmark footprint lookup | `LiveDataEnvelope[BuildingValue]` |
| `GET` | `/api/v1/traffic` | Traffic corridor telemetry & congestion levels | `List[LiveDataEnvelope[TrafficCorridorValue]]` |
| `GET` | `/api/v1/imagery` | Planetary Computer Sentinel-2 STAC metadata | `LiveDataEnvelope[Dict]` |

---

## 📜 Credits & Authoritative Data Sources

Arlington Live is made possible through open geospatial data and public APIs. We gratefully acknowledge:

1. **City of Arlington, Texas (Open GIS & Transportation Data)**
   - The platform synchronizes public transportation layers, signal locations, street classifications, and civic asset boundaries via the [City of Arlington Open Data Portal](https://arlingtontx.maps.arcgis.com/).
2. **OpenStreetMap Contributors**
   - Base roadway vector geometry, highway hierarchies, and POI geocoding via [OpenStreetMap](https://www.openstreetmap.org/) and Nominatim under the Open Database License (ODbL).
3. **Project OSRM (Open Source Routing Machine)**
   - High-performance routing engines providing dynamic road graph traversals.
4. **Esri, Maxar, Earthstar Geographics, USDA FSA, and USGS**
   - Sub-meter aerial imagery and orthophoto tiles via Esri World Imagery services.
5. **Microsoft Planetary Computer**
   - Cloud-native STAC (SpatioTemporal Asset Catalog) discovery for Earth observation imagery.
6. **CARTO**
   - Clear, accessible vector and raster cartographic labels via the CARTO Voyager tile series.

---

## ⚖️ License

Distributed under the **MIT License**. See `LICENSE` for details.
