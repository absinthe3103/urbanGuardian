from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class RiskLevelEnum(str, Enum):
    stable  = "stable"
    warning = "warning"
    hazard  = "hazard"


class AnalyzeRequest(BaseModel):
    soil_density: float = Field(..., gt=0, description="Soil density in kg/m³")
    moisture: float = Field(..., ge=0, le=1, description="Volumetric water content 0–1")
    slope_angle: float = Field(..., ge=0, le=90, description="Slope angle in degrees")
    cohesion: float = Field(..., ge=0, description="Soil cohesion c' in kPa")
    friction_angle: float = Field(..., ge=0, le=45, description="Internal friction angle φ' in degrees")
    depth: float = Field(1.0, gt=0, description="Analysis depth in metres")
    pore_pressure_ratio: float = Field(0.0, ge=0, le=1, description="Pore pressure ratio ru")
    include_ai_recommendations: bool = True
    weather_forecast_days: int = Field(3, ge=0, le=7)


class StressComponents(BaseModel):
    normal_stress: float
    pore_pressure: float
    shear_stress: float
    cohesion_contribution: float
    friction_contribution: float


class RainfallScenario(BaseModel):
    fs: float
    risk_level: RiskLevelEnum


class AnalyzeResponse(BaseModel):
    factor_of_safety: float
    risk_level: RiskLevelEnum
    components: StressComponents
    ai_recommendations: Optional[dict] = None
    rainfall_scenarios: Optional[dict[str, RainfallScenario]] = None


class SimulateRequest(BaseModel):
    base_request: AnalyzeRequest
    what_if: dict  # e.g. {"slope_angle": 20, "cohesion": 25}


class GridCell(BaseModel):
    x: int
    y: int
    params: AnalyzeRequest


class GridAnalyzeRequest(BaseModel):
    cells: List[List[AnalyzeRequest]]


class GridAnalyzeResponse(BaseModel):
    heatmap: List[List[float]]
    risk_summary: dict
