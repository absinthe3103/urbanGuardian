from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any, Optional
from enum import Enum


class RiskLevel(str, Enum):
    """Risk classification enum"""
    STABLE = "stable"
    WARNING = "warning"
    HAZARD = "hazard"


class SoilParametersRequest(BaseModel):
    """Request model for soil parameters"""
    cohesion: float = Field(..., gt=0, description="Soil cohesion in kPa")
    friction_angle: float = Field(..., ge=0, le=90, description="Friction angle in degrees")
    soil_density: float = Field(..., gt=0, description="Soil density in kg/m³")
    moisture: float = Field(..., ge=0, le=1.0, description="Moisture content (0-1)")
    slope_angle: float = Field(..., ge=0, le=90, description="Slope angle in degrees")
    depth: float = Field(default=1.0, gt=0, description="Analysis depth in meters")
    pore_pressure_ratio: float = Field(default=0.0, ge=0, le=1.0, description="Pore pressure ratio (0-1)")

    class Config:
        schema_extra = {
            "example": {
                "cohesion": 20,
                "friction_angle": 35,
                "soil_density": 1800,
                "moisture": 0.15,
                "slope_angle": 25,
                "depth": 2.0,
                "pore_pressure_ratio": 0.1
            }
        }


class StressComponents(BaseModel):
    """Stress component breakdown"""
    normal_stress: float
    pore_pressure: float
    shear_stress: float
    cohesion_contribution: float
    friction_contribution: float


class AnalysisResult(BaseModel):
    """Result of geotechnical analysis"""
    fs: float = Field(..., description="Factor of Safety")
    risk_level: RiskLevel
    components: StressComponents


class AIRecommendation(BaseModel):
    """Single AI recommendation"""
    action: str
    priority: str = Field(..., regex="^(high|medium|low|critical)$")
    estimated_cost: str


class AIAdvisoryResponse(BaseModel):
    """AI advisory response"""
    risk_assessment: str
    recommendations: List[AIRecommendation]
    urgency: str = Field(..., regex="^(immediate|1week|1month|none)$")
    restrictions: List[str]
    confidence_score: float = Field(..., ge=0, le=1.0)


class RainfallScenarioRequest(BaseModel):
    """Request for rainfall impact analysis"""
    soil_params: SoilParametersRequest
    rainfall_mm: float = Field(..., ge=0, description="Rainfall in millimeters")
    duration_hours: float = Field(..., ge=0, description="Duration in hours")


class GridAnalysisRequest(BaseModel):
    """Request for grid-based analysis"""
    grid_params: List[List[SoilParametersRequest]] = Field(..., min_items=1)
    location: Optional[str] = None


class GridAnalysisResponse(BaseModel):
    """Response for grid analysis"""
    heatmap: List[List[float]]
    risk_distribution: Dict[str, int]  # Count of cells per risk level
    max_fs: float
    min_fs: float
    mean_fs: float