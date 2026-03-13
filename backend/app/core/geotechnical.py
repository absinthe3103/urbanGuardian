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
    risk = (
        RiskLevel.STABLE  if fs > 1.5 else
        RiskLevel.WARNING if fs > 1.0 else
        RiskLevel.HAZARD
    )

    return {
        "fs": round(fs, 4),
        "risk_level": risk,
        "components": {
            "normal_stress":         round(sigma, 2),
            "pore_pressure":         round(u, 2),
            "shear_stress":          round(tau, 2),
            "cohesion_contribution": round(params.cohesion / tau, 4),
            "friction_contribution": round((sigma - u) * np.tan(phi_rad) / tau, 4),
        },
    }


def analyze_grid(grid_params: list[list[SoilParameters]]) -> np.ndarray:
    """Analyze a 2D grid to generate a risk heatmap."""
    rows, cols = len(grid_params), len(grid_params[0])
    heatmap = np.zeros((rows, cols))
    for i in range(rows):
        for j in range(cols):
            heatmap[i][j] = calculate_factor_of_safety(grid_params[i][j])["fs"]
    return heatmap


def apply_rainfall_impact(
    base_params: SoilParameters,
    rainfall_mm: float,
    duration_hours: float,
) -> SoilParameters:
    """
    Model how rainfall increases pore water pressure and reduces Fs.
    Simplified infiltration: 30% of rainfall enters the soil profile.
    """
    infiltration_rate   = 0.3
    moisture_increase   = (rainfall_mm * infiltration_rate) / (1000 * base_params.depth)
    new_moisture        = min(base_params.moisture + moisture_increase, 0.45)

    pore_pressure_increase = (new_moisture - base_params.moisture) * 0.8
    new_pore_pressure      = min(base_params.pore_pressure_ratio + pore_pressure_increase, 0.5)

    return SoilParameters(
        cohesion            = base_params.cohesion,
        friction_angle      = base_params.friction_angle,
        soil_density        = base_params.soil_density,
        moisture            = new_moisture,
        slope_angle         = base_params.slope_angle,
        depth               = base_params.depth,
        pore_pressure_ratio = new_pore_pressure,
    )
