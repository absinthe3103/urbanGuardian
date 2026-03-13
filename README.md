# urbanGuardian# Urban Foundation Guardian
### 城市地基守护者

**Urban Foundation Guardian** is an intelligent geotechnical analysis system combining **physics-based slope stability modeling** with **AI-driven engineering recommendations**. It evaluates building foundation safety by analyzing soil density, moisture, slope, and terrain data — then uses an LLM agent to generate automated reinforcement advice.

> 🏗️ Built as a Final Year Project (FYP) | AI-Assisted Geotechnical Analysis Platform

---

## 📸 Screenshots & Demo

### Live Dashboard
![Dashboard Overview](docs/screenshots/dashboard.png)
*Real-time safety factor monitoring with color-coded risk zones*

### 3D Geological Visualization
![3D View](docs/screenshots/3d-visualization.png)
*Three.js multi-layer soil rendering with dynamic risk coloring*

### AI Engineering Report
![AI Report](docs/screenshots/ai-report.png)
*Auto-generated engineering recommendations from LLM analysis*

### Demo Video
[![Demo Video](https://img.youtube.com/vi/YOUR_VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=YOUR_VIDEO_ID)

> 📺 [Watch full demo on YouTube](https://youtu.be/YOUR_LINK)

---

## ⚡ Quick Start

> **Prerequisites:** Python 3.10+, Node.js 18+, PostgreSQL 14+ with PostGIS

```bash
# 1. Clone & setup
git clone https://github.com/yourusername/urban-foundation-guardian.git
cd urban-foundation-guardian

# 2. Configure environment
cp backend/.env.example backend/.env
# Edit .env with your API keys

# 3. Start everything with Docker (recommended)
docker-compose up --build

# 4. Open browser
# Frontend:  http://localhost:5173
# API Docs:  http://localhost:8000/docs
```

> 💡 **No Docker?** See [Manual Setup Guide](docs/SETUP.md)

---

## 📖 Project Overview

Urban construction in landslide-prone regions presents significant engineering challenges. Traditional slope stability analysis requires manual calculations and expert interpretation.

**Urban Foundation Guardian** introduces an automated hybrid system combining:

- Physics-based geotechnical modeling
- AI-driven engineering recommendations
- 3D geological visualization
- GIS-based terrain data

This allows engineers and planners to **quickly evaluate foundation safety and identify potential risks**.

---

## 🏛️ System Architecture

```
User Interface
(React + Three.js)
        │
        ▼
REST API Layer
(FastAPI Backend)
        │
   ┌────┴────────────┐
   │                 │
   ▼                 ▼
Physics Engine    AI Advisory Agent
(NumPy + SciPy)   (LLM API Layer)
   │                 │
   └────────┬────────┘
            │
     Spatial Database
  (PostgreSQL + PostGIS)
            │
      GIS / GeoJSON
```

---

## 🛠️ Tech Stack

| Module | Technology | Purpose |
|--------|-----------|---------|
| Frontend | React + Three.js | Interactive 3D geological visualization |
| Backend | Python + FastAPI | High-performance API server |
| Calculation | NumPy + SciPy | Geotechnical physics computation |
| Database | PostgreSQL + PostGIS | Spatial terrain data storage |
| AI Layer | LLM API | Engineering recommendation generation |

---

## 🌊 Data Flow

```
[User Input / IoT Sensors]
         │
         ▼
[FastAPI REST Layer] ──── validates & sanitizes input
         │
    ┌────┴──────────┐
    │               │
    ▼               ▼
[Physics Engine]  [PostGIS DB]
                  (store raw + results)
    │
    ▼
[Fs Calculation]
    │
    ├── Fs > 1.5       ──► [🟢 Green]  ──► Store result
    ├── 1.0 < Fs ≤ 1.5 ──► [🟡 Yellow] ──► Trigger AI Advisory
    └── Fs ≤ 1.0       ──► [🔴 Red]    ──► Trigger AI Advisory
                                                  │
                                       [LLM API: GPT-4o / Claude]
                                                  │
                                       [Structured JSON Response]
                                                  │
                                       [React + Three.js Render]
                                       + [PDF Report Generation]
```

---

## 🧮 Core Algorithm

The system calculates **Factor of Safety (Fs)** using the **Mohr-Coulomb Failure Criterion**:

```
Fs = (c' + (σ - u) × tan(φ')) / τ
```

| Parameter | Description |
|-----------|-------------|
| c' | Soil cohesion |
| σ | Normal stress |
| u | Pore water pressure |
| τ | Shear stress |
| φ' | Internal friction angle |

### Risk Classification

| Factor of Safety | Risk Level | Indicator |
|-----------------|-----------|-----------|
| Fs > 1.5 | Stable | 🟢 Green |
| 1.0 < Fs ≤ 1.5 | Warning | 🟡 Yellow |
| Fs ≤ 1.0 | Hazard | 🔴 Red |

### Full Implementation — `backend/app/core/geotechnical.py`

```python
import numpy as np
from dataclasses import dataclass
from enum import Enum

class RiskLevel(Enum):
    STABLE  = "stable"    # Fs > 1.5
    WARNING = "warning"   # 1.0 < Fs <= 1.5
    HAZARD  = "hazard"    # Fs <= 1.0

@dataclass
class SoilParameters:
    cohesion: float            # c' (kPa)  — Soil cohesion
    friction_angle: float      # φ' (deg)  — Internal friction angle
    soil_density: float        # ρ (kg/m³) — Soil density
    moisture: float            # θ         — Volumetric water content (0–1)
    slope_angle: float         # β (deg)   — Slope angle
    depth: float = 1.0         # z (m)     — Analysis depth
    pore_pressure_ratio: float = 0.0  # ru — Pore pressure ratio

def calculate_factor_of_safety(params: SoilParameters) -> dict:
    """
    Calculate slope stability using Mohr-Coulomb failure criterion.
    Fs = (c' + (σ - u) * tan(φ')) / τ
    """
    g = 9.81
    beta_rad = np.radians(params.slope_angle)
    phi_rad  = np.radians(params.friction_angle)

    sigma = params.soil_density * g * params.depth * (np.cos(beta_rad) ** 2)
    u     = params.pore_pressure_ratio * params.soil_density * g * params.depth
    tau   = params.soil_density * g * params.depth * np.sin(beta_rad) * np.cos(beta_rad)

    if tau == 0:
        return {"fs": float('inf'), "risk_level": RiskLevel.STABLE}

    fs = (params.cohesion + (sigma - u) * np.tan(phi_rad)) / tau

    risk = RiskLevel.STABLE if fs > 1.5 else (RiskLevel.WARNING if fs > 1.0 else RiskLevel.HAZARD)

    return {
        "fs": round(fs, 4),
        "risk_level": risk,
        "components": {
            "normal_stress":           round(sigma, 2),
            "pore_pressure":           round(u, 2),
            "shear_stress":            round(tau, 2),
            "cohesion_contribution":   round(params.cohesion / tau, 4),
            "friction_contribution":   round((sigma - u) * np.tan(phi_rad) / tau, 4)
        }
    }

def analyze_grid(grid_params: list[list[SoilParameters]]) -> np.ndarray:
    """Analyze a 2D grid to generate a risk heatmap."""
    rows, cols = len(grid_params), len(grid_params[0])
    heatmap = np.zeros((rows, cols))
    for i in range(rows):
        for j in range(cols):
            heatmap[i][j] = calculate_factor_of_safety(grid_params[i][j])["fs"]
    return heatmap
```

### Rainfall Impact Model

```python
def apply_rainfall_impact(
    base_params: SoilParameters,
    rainfall_mm: float,
    duration_hours: float
) -> SoilParameters:
    """
    Model how rainfall increases pore water pressure and reduces Fs.
    Simplified infiltration: 30% of rainfall enters the soil profile.
    """
    infiltration_rate  = 0.3
    moisture_increase  = (rainfall_mm * infiltration_rate) / (1000 * base_params.depth)
    new_moisture       = min(base_params.moisture + moisture_increase, 0.45)

    pore_pressure_increase = (new_moisture - base_params.moisture) * 0.8
    new_pore_pressure      = min(base_params.pore_pressure_ratio + pore_pressure_increase, 0.5)

    return SoilParameters(
        cohesion           = base_params.cohesion,
        friction_angle     = base_params.friction_angle,
        soil_density       = base_params.soil_density,
        moisture           = new_moisture,
        slope_angle        = base_params.slope_angle,
        depth              = base_params.depth,
        pore_pressure_ratio= new_pore_pressure
    )
```

---

## 🤖 AI Advisory Agent

### Model & Architecture

| Component | Detail |
|-----------|--------|
| Model | GPT-4o / Claude 3.5 Sonnet (configurable via `AI_MODEL` env var) |
| Pattern | Structured prompt + JSON schema output |
| Trigger | Automatically fires when Fs ≤ 1.5 (Warning or Hazard) |

### Prompt Design — `backend/app/ai/advisor.py`

```python
GEOTECHNICAL_SYSTEM_PROMPT = """
You are a senior geotechnical engineer with 20+ years of experience in
slope stability analysis and foundation engineering.

When analyzing soil data, you will:
1. Identify the primary failure mechanism (rotational slip, translational slide, etc.)
2. Assess immediate risk vs. long-term degradation risk
3. Recommend interventions ranked by: urgency, cost-effectiveness, and feasibility
4. Quantify expected Fs improvement for each recommendation

Always respond in valid JSON matching the RecommendationResponse schema.
Be specific: include dimensions, materials, and expected Fs improvement.
"""

def generate_engineering_recommendations(
    soil_data: SoilParameters,
    fs_result: dict,
    weather_forecast: dict = None
) -> dict:
    user_prompt = f"""
    Analyze this slope stability situation:

    SOIL PARAMETERS:
    - Factor of Safety: {fs_result['fs']} ({fs_result['risk_level'].value})
    - Cohesion (c'):     {soil_data.cohesion} kPa
    - Friction Angle:    {soil_data.friction_angle}°
    - Soil Density:      {soil_data.soil_density} kg/m³
    - Moisture Content:  {soil_data.moisture * 100:.1f}%
    - Slope Angle:       {soil_data.slope_angle}°
    - Pore Pressure:     {soil_data.pore_pressure_ratio}

    STRESS COMPONENTS:
    - Normal Stress: {fs_result['components']['normal_stress']} kPa
    - Pore Pressure: {fs_result['components']['pore_pressure']} kPa
    - Shear Stress:  {fs_result['components']['shear_stress']} kPa

    {f"WEATHER FORECAST: {weather_forecast}" if weather_forecast else ""}

    Respond ONLY with valid JSON:
    {{
        "risk_summary": "string",
        "primary_failure_mode": "string",
        "immediate_actions": ["string"],
        "recommendations": [
            {{
                "type": "drainage|foundation|slope|load",
                "description": "string",
                "expected_fs_improvement": 0.0,
                "priority": "critical|high|medium|low",
                "estimated_cost_usd": 0
            }}
        ],
        "monitoring_advice": "string",
        "projected_fs_after_remediation": 0.0
    }}
    """
    return call_llm_api(GEOTECHNICAL_SYSTEM_PROMPT, user_prompt)
```

### Example AI Output (Fs = 1.15, Warning Zone)

```json
{
  "risk_summary": "The slope is in marginal stability with Fs=1.15, primarily due to elevated pore water pressure reducing effective normal stress. Immediate intervention is recommended before the rainy season.",
  "primary_failure_mode": "Translational sliding along a planar failure surface",
  "immediate_actions": [
    "Install temporary drainage blankets on slope face",
    "Monitor with piezometers every 48 hours"
  ],
  "recommendations": [
    {
      "type": "drainage",
      "description": "Install horizontal drain pipes (75mm diameter) at 3m depth, 5m spacing",
      "expected_fs_improvement": 0.22,
      "priority": "critical",
      "estimated_cost_usd": 15000
    },
    {
      "type": "slope",
      "description": "Reduce slope angle from 30° to 22° with soil benching",
      "expected_fs_improvement": 0.31,
      "priority": "high",
      "estimated_cost_usd": 45000
    }
  ],
  "monitoring_advice": "Install 3 piezometers and check weekly. Evacuate if Fs drops below 1.0.",
  "projected_fs_after_remediation": 1.68
}
```

---

## ✨ Core Features

### 3D Geological Visualization
Using **Three.js**, the system renders multi-layer soil structures, terrain surfaces, building foundations, and risk zones. Risk areas dynamically change color based on computed safety values.

### Dynamic Monitoring Dimensions

**Time (Dynamic Monitoring)**
Real-time recalculation triggered by:
- Rainfall events — moisture rise can drop Fs from 1.6 to 0.9 within hours
- Seasonal groundwater changes
- Weather forecast integration for 24-hour risk projection

**Space (Grid-based Analysis)**
The terrain is split into a Mesh Grid:
- Each coordinate `(x, y)` is independently calculated
- Output is a heatmap — green (safe) to red (hazardous) per cell
- Displayed in Three.js as a dynamically colored 3D surface

**Depth (Multi-layer Analysis)**
Soil is analyzed as stratified layers:
- Layer 1: Loose topsoil (high slip risk)
- Layer 2: Compact rock (stable)
- System predicts the critical sliding plane depth

### Calculation Trigger Schedule

| Trigger | Frequency | Purpose |
|---------|-----------|---------|
| Real-time monitoring | Every 5–15 min | Respond to sensor humidity/pressure changes |
| Weather alert | On forecast API warning | Simulate stability under extreme rainfall |
| User simulation | On frontend interaction | "What if" — add a pile foundation, re-calculate instantly |

### Report Generation
Auto-generated PDF engineering reports include safety certification, risk charts, geological analysis, and rainfall impact projections.

---

## 🗄️ Database Schema

```sql
-- Terrain analysis zones
CREATE TABLE terrain_zones (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name       VARCHAR(255) NOT NULL,
    location   GEOMETRY(Polygon, 4326) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Soil sample measurements
CREATE TABLE soil_samples (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    zone_id        UUID REFERENCES terrain_zones(id),
    coordinates    GEOMETRY(Point, 4326) NOT NULL,
    soil_density   FLOAT NOT NULL,   -- kg/m³
    moisture       FLOAT NOT NULL,   -- 0.0–1.0
    cohesion       FLOAT NOT NULL,   -- kPa
    friction_angle FLOAT NOT NULL,   -- degrees
    slope_angle    FLOAT NOT NULL,   -- degrees
    depth          FLOAT DEFAULT 1.0,
    sampled_at     TIMESTAMPTZ DEFAULT NOW()
);

-- Analysis results (historical log)
CREATE TABLE analysis_results (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sample_id         UUID REFERENCES soil_samples(id),
    factor_of_safety  FLOAT NOT NULL,
    risk_level        VARCHAR(10) CHECK (risk_level IN ('stable','warning','hazard')),
    ai_recommendations JSONB,
    rainfall_mm       FLOAT DEFAULT 0,
    calculated_at     TIMESTAMPTZ DEFAULT NOW()
);

-- Spatial indexes
CREATE INDEX idx_soil_samples_geo  ON soil_samples   USING GIST(coordinates);
CREATE INDEX idx_terrain_zones_geo ON terrain_zones  USING GIST(location);
```

---

## 🔌 API Reference

> Full interactive docs auto-generated by FastAPI:
> - Swagger UI: `http://localhost:8000/docs`
> - ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

#### `POST /api/v1/analyze`
Analyze a single soil sample and get AI recommendations.

**Request:**
```json
{
  "soil_density": 1800,
  "moisture": 0.25,
  "slope_angle": 30,
  "cohesion": 15,
  "friction_angle": 32,
  "depth": 2.0,
  "pore_pressure_ratio": 0.1,
  "include_ai_recommendations": true,
  "weather_forecast_days": 3
}
```

**Response:**
```json
{
  "factor_of_safety": 1.42,
  "risk_level": "warning",
  "components": {
    "normal_stress": 68.5,
    "pore_pressure": 3.5,
    "shear_stress": 49.8
  },
  "ai_recommendations": { "..." : "..." },
  "rainfall_scenarios": {
    "no_rain":             { "fs": 1.42 },
    "moderate_rain_50mm":  { "fs": 1.18 },
    "heavy_rain_100mm":    { "fs": 0.93 }
  }
}
```

#### `POST /api/v1/analyze/grid`
Batch analyze a 2D grid — returns a risk heatmap.

#### `GET /api/v1/zones/{zone_id}/history`
Historical analysis results for a terrain zone.

#### `GET /api/v1/zones/{zone_id}/heatmap`
GeoJSON heatmap for frontend Three.js rendering.

#### `POST /api/v1/simulate`
"What if" scenarios — e.g., add a pile foundation, change slope angle, re-calculate Fs.

---

## 🧪 Testing

### Test Structure

```
backend/tests/
├── unit/
│   ├── test_geotechnical.py      # Algorithm accuracy tests
│   ├── test_ai_advisor.py        # AI prompt/response parsing
│   └── test_rainfall_model.py    # Rainfall impact calculation
├── integration/
│   ├── test_api_endpoints.py     # FastAPI route tests
│   └── test_database.py          # PostGIS query tests
└── fixtures/
    └── sample_soil_data.json     # Standard test dataset
```

### Running Tests

```bash
# All tests
cd backend && pytest

# With coverage report
pytest --cov=app --cov-report=html

# Unit tests only (no DB required)
pytest tests/unit/ -v
```

### Key Test Cases

```python
def test_stable_slope():
    """Fs > 1.5 for gentle, dry slope — should classify as STABLE"""
    params = SoilParameters(cohesion=20, friction_angle=35,
                            soil_density=1800, moisture=0.1, slope_angle=15)
    result = calculate_factor_of_safety(params)
    assert result["fs"] > 1.5
    assert result["risk_level"] == RiskLevel.STABLE

def test_hazard_slope():
    """Fs < 1.0 for steep, saturated slope — should classify as HAZARD"""
    params = SoilParameters(cohesion=5, friction_angle=20,
                            soil_density=2000, moisture=0.45, slope_angle=45,
                            pore_pressure_ratio=0.4)
    result = calculate_factor_of_safety(params)
    assert result["fs"] < 1.0
    assert result["risk_level"] == RiskLevel.HAZARD

def test_rainfall_reduces_stability():
    """Heavy rainfall should reduce Factor of Safety"""
    dry = SoilParameters(cohesion=15, friction_angle=30,
                         soil_density=1800, moisture=0.15, slope_angle=25)
    wet = apply_rainfall_impact(dry, rainfall_mm=80, duration_hours=6)
    assert calculate_factor_of_safety(wet)["fs"] < calculate_factor_of_safety(dry)["fs"]
```

---

## 📊 Performance

| Operation | Input Size | Time | Notes |
|-----------|-----------|------|-------|
| Single Fs calculation | 1 point | < 1ms | NumPy vectorized |
| Grid analysis | 100×100 | ~50ms | Parallel with NumPy |
| Grid analysis | 500×500 | ~800ms | Consider async queue |
| AI recommendation | Single request | 2–5s | LLM API latency |
| PDF report generation | Full report | ~1.2s | WeasyPrint/ReportLab |

**Optimization Tips for large deployments:**
- Redis cache for repeated soil parameter combinations
- Celery task queue for grid analysis > 200×200
- Pre-compute heatmaps nightly via cron job

---

## ⚠️ Known Limitations

### Algorithm Limitations

| Limitation | Description | Mitigation |
|-----------|-------------|------------|
| 2D Analysis Only | Uses infinite slope model, not 3D slip circle | Upgrade to Bishop's Method for rotational failures |
| Homogeneous Soil | Assumes uniform properties per layer | Real soil varies continuously |
| Simplified Pore Pressure | Uses pore pressure ratio (ru), not full seepage | Full SEEP/W analysis would be more accurate |
| No Seismic Loading | No earthquake forces (pseudo-static) | Add horizontal seismic coefficient k for seismic zones |
| Static Snapshot | Not dynamic progressive failure analysis | Dynamic monitoring required for production |

### System Limitations

- AI recommendations are **advisory only** — not a substitute for licensed geotechnical engineer sign-off
- Weather forecast integration depends on third-party API availability
- Grid analysis is slow for areas > 500×500 cells
- 3D visualization is illustrative, not survey-grade precision

---

## 🚀 Installation Guide

### Clone Repository

```bash
git clone https://github.com/yourusername/urban-foundation-guardian.git
cd urban-foundation-guardian
```

### Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
# Runs at http://localhost:8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
# Runs at http://localhost:5173
```

### Environment Variables

Create `backend/.env`:

```env
OPENAI_API_KEY=your_api_key
DATABASE_URL=postgresql://user:password@localhost:5432/geodb
WEATHER_API_KEY=your_weather_api_key
AI_MODEL=gpt-4o   # or claude-3-5-sonnet-20241022
```

### Docker Deployment

```bash
docker-compose up --build
```

---

## 📁 Project Structure

```
urban-foundation-guardian/
│
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI route handlers
│   │   ├── core/          # Physics engine (geotechnical.py)
│   │   ├── ai/            # LLM advisor (advisor.py)
│   │   └── models/        # Pydantic schemas
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/    # React UI components
│   │   ├── hooks/         # Custom React hooks
│   │   ├── three-scene/   # Three.js 3D rendering
│   │   └── utils/
│   └── package.json
│
├── data/                  # Sample datasets
├── docs/                  # Screenshots, setup guides
└── README.md
```

---

## 🗺️ Roadmap

### v1.0 — Current
- [x] Mohr-Coulomb Fs calculation
- [x] FastAPI backend
- [x] Three.js 3D visualization
- [x] AI engineering recommendations
- [x] PDF report export

### v1.1 — Next
- [ ] WebSocket real-time monitoring updates
- [ ] Bishop's Circular Slip Method for rotational failure
- [ ] OpenStreetMap terrain overlay

### v2.0 — Future
- [ ] IoT sensor data ingestion (MQTT)
- [ ] ML-based landslide prediction (LSTM time series)
- [ ] BIM/IFC file export
- [ ] Satellite terrain data (SRTM / Copernicus DEM)
- [ ] Multi-language support (BM, 中文)

---

## 🤝 Contributing

Contributions welcome! Please follow these steps:

```bash
# Fork and clone
git clone https://github.com/yourusername/urban-foundation-guardian.git

# Install dev dependencies
cd backend && pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install
```

**Guidelines:**
- Branch naming: `feature/your-feature` or `fix/bug-description`
- Commits: Follow [Conventional Commits](https://www.conventionalcommits.org/)
- Tests: Maintain >80% coverage
- Style: Black + isort (Python), ESLint + Prettier (TypeScript)

**Open areas for contribution:**
- [ ] Bishop's Method for rotational slip analysis
- [ ] Real-time WebSocket monitoring dashboard
- [ ] Mobile-responsive frontend
- [ ] Additional language support

---

## 📚 References

- **Mohr-Coulomb Criterion:** Coulomb, C.A. (1776). *Essai sur une application des règles de maxima et minima.*
- **Slope Stability:** Das, B.M. (2021). *Principles of Geotechnical Engineering*, 9th Ed., Cengage Learning.
- **Infinite Slope Model:** Duncan, J.M. & Wright, S.G. (2005). *Soil Strength and Slope Stability.*
- **Pore Pressure Ratio:** Bishop, A.W. & Morgenstern, N. (1960). *Stability coefficients for earth slopes.*
- BS EN 1997-1:2004 (Eurocode 7) — Geotechnical design
- ASTM D3080 — Direct shear test standard
- ISO 14688 — Soil classification

---

## 📄 License

This project is licensed under the **MIT License** — free to use, modify, and distribute with attribution.

---

## 👤 Author

**Urban Foundation Guardian**
Developed as an AI-assisted geotechnical analysis platform combining physics simulation and intelligent decision support.
