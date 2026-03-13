import numpy as np
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk classification based on Factor of Safety (Fs)"""
    STABLE = "stable"      # Fs > 1.5
    WARNING = "warning"    # 1.0 < Fs <= 1.5
    HAZARD = "hazard"      # Fs <= 1.0


@dataclass
class SoilParameters:
    """Soil properties for slope stability analysis"""
    cohesion: float             # c' (kPa) — Soil cohesion
    friction_angle: float       # φ' (deg) — Internal friction angle
    soil_density: float         # ρ (kg/m³) — Soil density
    moisture: float             # θ — Volumetric water content (0–1)
    slope_angle: float          # β (deg) — Slope angle
    depth: float = 1.0          # z (m) — Analysis depth
    pore_pressure_ratio: float = 0.0  # ru — Pore pressure ratio

    def validate(self) -> None:
        """Validate soil parameters are within reasonable ranges"""
        if self.cohesion < 0:
            raise ValueError(f"Cohesion must be non-negative, got {self.cohesion}")
        if self.friction_angle < 0 or self.friction_angle > 90:
            raise ValueError(f"Friction angle must be 0-90°, got {self.friction_angle}")
        if self.soil_density <= 0:
            raise ValueError(f"Soil density must be positive, got {self.soil_density}")
        if self.moisture < 0 or self.moisture > 1.0:
            raise ValueError(f"Moisture must be 0-1, got {self.moisture}")
        if self.slope_angle < 0 or self.slope_angle > 90:
            raise ValueError(f"Slope angle must be 0-90°, got {self.slope_angle}")
        if self.depth <= 0:
            raise ValueError(f"Depth must be positive, got {self.depth}")
        if self.pore_pressure_ratio < 0 or self.pore_pressure_ratio > 1.0:
            raise ValueError(f"Pore pressure ratio must be 0-1, got {self.pore_pressure_ratio}")


def calculate_factor_of_safety(params: SoilParameters) -> Dict[str, Any]:
    """
    Calculate slope stability using Mohr-Coulomb failure criterion.
    
    Formula: Fs = (c' + (σ - u) * tan(φ')) / τ
    
    Args:
        params: SoilParameters object with cohesion, friction angle, etc.
        
    Returns:
        Dictionary with:
            - fs: Factor of safety (float)
            - risk_level: Risk level enum value (str)
            - components: Stress component breakdown
            
    Raises:
        ValueError: If parameters are invalid
    """
    try:
        params.validate()
    except ValueError as e:
        logger.error(f"Invalid soil parameters: {e}")
        raise

    g = 9.81  # Gravitational acceleration (m/s²)
    beta_rad = np.radians(params.slope_angle)
    phi_rad = np.radians(params.friction_angle)

    # Calculate stresses (Mohr-Coulomb)
    sigma = params.soil_density * g * params.depth * (np.cos(beta_rad) ** 2)
    u = params.pore_pressure_ratio * params.soil_density * g * params.depth
    tau = params.soil_density * g * params.depth * np.sin(beta_rad) * np.cos(beta_rad)

    # Handle horizontal slope (tau would be 0)
    if abs(tau) < 1e-10:
        logger.warning(f"Near-zero shear stress (slope_angle={params.slope_angle}°). Returning infinite safety.")
        return {
            "fs": float('inf'),
            "risk_level": RiskLevel.STABLE.value,
            "components": {
                "normal_stress": round(float(sigma), 2),
                "pore_pressure": round(float(u), 2),
                "shear_stress": round(float(tau), 4),
                "cohesion_contribution": float('inf'),
                "friction_contribution": float('inf')
            }
        }

    # Calculate factor of safety
    fs = (params.cohesion + (sigma - u) * np.tan(phi_rad)) / tau

    # Classify risk level
    if fs > 1.5:
        risk = RiskLevel.STABLE
    elif fs > 1.0:
        risk = RiskLevel.WARNING
    else:
        risk = RiskLevel.HAZARD

    # Calculate stress component contributions
    cohesion_contribution = round(float(params.cohesion / tau), 4)
    friction_contribution = round(float((sigma - u) * np.tan(phi_rad) / tau), 4)

    return {
        "fs": round(float(fs), 4),
        "risk_level": risk.value,
        "components": {
            "normal_stress": round(float(sigma), 2),
            "pore_pressure": round(float(u), 2),
            "shear_stress": round(float(tau), 2),
            "cohesion_contribution": cohesion_contribution,
            "friction_contribution": friction_contribution
        }
    }


def analyze_grid(grid_params: List[List[SoilParameters]]) -> np.ndarray:
    """
    Analyze a 2D grid of soil parameters to generate a risk heatmap.
    
    Args:
        grid_params: 2D list of SoilParameters objects
        
    Returns:
        2D NumPy array of Factor of Safety values
        
    Raises:
        ValueError: If grid is empty or contains invalid parameters
    """
    if not grid_params or not grid_params[0]:
        raise ValueError("Grid cannot be empty")

    rows = len(grid_params)
    cols = len(grid_params[0])

    # Validate all rows have same length
    for i, row in enumerate(grid_params):
        if len(row) != cols:
            raise ValueError(f"Row {i} has {len(row)} columns, expected {cols}")

    heatmap = np.zeros((rows, cols), dtype=float)

    for i in range(rows):
        for j in range(cols):
            try:
                result = calculate_factor_of_safety(grid_params[i][j])
                # Extract fs value, handle infinite values
                fs_value = result["fs"]
                if np.isinf(fs_value):
                    heatmap[i][j] = 2.0  # Cap infinite values at 2.0 for heatmap
                else:
                    heatmap[i][j] = fs_value
            except ValueError as e:
                logger.warning(f"Error analyzing grid cell [{i}][{j}]: {e}. Setting to 1.0")
                heatmap[i][j] = 1.0  # Default to boundary value on error

    return heatmap


def apply_rainfall_impact(
    base_params: SoilParameters,
    rainfall_mm: float,
    duration_hours: float
) -> SoilParameters:
    """
    Model how rainfall increases pore water pressure and reduces Fs.
    
    Simplified infiltration model: 30% of rainfall enters the soil profile.
    
    Args:
        base_params: Base soil parameters
        rainfall_mm: Rainfall amount in millimeters
        duration_hours: Rainfall duration in hours
        
    Returns:
        New SoilParameters with updated moisture and pore pressure
        
    Raises:
        ValueError: If rainfall or duration are negative
    """
    if rainfall_mm < 0:
        raise ValueError(f"Rainfall cannot be negative: {rainfall_mm}")
    if duration_hours < 0:
        raise ValueError(f"Duration cannot be negative: {duration_hours}")

    # Model parameters
    infiltration_rate = 0.3  # 30% of rainfall infiltrates
    max_moisture = 0.45  # Maximum saturation
    max_pore_pressure = 0.5  # Maximum pore pressure ratio

    # Calculate moisture increase from infiltration
    moisture_increase = (rainfall_mm * infiltration_rate) / (1000.0 * base_params.depth)
    new_moisture = min(base_params.moisture + moisture_increase, max_moisture)

    # Calculate pore pressure increase (reduced response factor of 0.8)
    pore_pressure_increase = (new_moisture - base_params.moisture) * 0.8
    new_pore_pressure = min(
        base_params.pore_pressure_ratio + pore_pressure_increase,
        max_pore_pressure
    )

    return SoilParameters(
        cohesion=base_params.cohesion,
        friction_angle=base_params.friction_angle,
        soil_density=base_params.soil_density,
        moisture=new_moisture,
        slope_angle=base_params.slope_angle,
        depth=base_params.depth,
        pore_pressure_ratio=new_pore_pressure
    )


def get_risk_color(risk_level: str) -> str:
    """
    Get color code for risk level for UI rendering.
    
    Args:
        risk_level: Risk level string value
        
    Returns:
        Hex color code
    """
    risk_colors = {
        RiskLevel.STABLE.value: "#00AA00",    # Green
        RiskLevel.WARNING.value: "#FFAA00",   # Orange/Yellow
        RiskLevel.HAZARD.value: "#FF0000"     # Red
    }
    return risk_colors.get(risk_level, "#808080")  # Gray as default