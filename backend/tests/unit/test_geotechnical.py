import pytest
from app.core.geotechnical import (
    SoilParameters, RiskLevel,
    calculate_factor_of_safety, apply_rainfall_impact,
)


def test_stable_slope():
    """Fs > 1.5 for gentle, dry slope — should classify as STABLE."""
    params = SoilParameters(
        cohesion=20, friction_angle=35,
        soil_density=1800, moisture=0.1, slope_angle=15,
    )
    result = calculate_factor_of_safety(params)
    assert result["fs"] > 1.5
    assert result["risk_level"] == RiskLevel.STABLE


def test_hazard_slope():
    """Fs < 1.0 for steep, saturated slope — should classify as HAZARD."""
    params = SoilParameters(
        cohesion=5, friction_angle=20,
        soil_density=2000, moisture=0.45, slope_angle=45,
        pore_pressure_ratio=0.4,
    )
    result = calculate_factor_of_safety(params)
    assert result["fs"] < 1.0
    assert result["risk_level"] == RiskLevel.HAZARD


def test_warning_zone():
    """1.0 < Fs ≤ 1.5 should classify as WARNING."""
    params = SoilParameters(
        cohesion=10, friction_angle=25,
        soil_density=1800, moisture=0.3, slope_angle=30,
        pore_pressure_ratio=0.1,
    )
    result = calculate_factor_of_safety(params)
    assert 1.0 < result["fs"] <= 1.5
    assert result["risk_level"] == RiskLevel.WARNING


def test_flat_slope_returns_stable():
    """Zero slope angle — tau = 0 — should return infinite Fs (STABLE)."""
    params = SoilParameters(
        cohesion=15, friction_angle=30,
        soil_density=1800, moisture=0.2, slope_angle=0,
    )
    result = calculate_factor_of_safety(params)
    assert result["risk_level"] == RiskLevel.STABLE


def test_rainfall_reduces_stability():
    """Heavy rainfall should reduce Factor of Safety."""
    dry = SoilParameters(
        cohesion=15, friction_angle=30,
        soil_density=1800, moisture=0.15, slope_angle=25,
    )
    wet = apply_rainfall_impact(dry, rainfall_mm=80, duration_hours=6)
    assert calculate_factor_of_safety(wet)["fs"] < calculate_factor_of_safety(dry)["fs"]


def test_rainfall_caps_moisture():
    """Moisture should not exceed 0.45 regardless of rainfall."""
    params = SoilParameters(
        cohesion=15, friction_angle=30,
        soil_density=1800, moisture=0.4, slope_angle=25,
    )
    wet = apply_rainfall_impact(params, rainfall_mm=500, duration_hours=24)
    assert wet.moisture <= 0.45


def test_components_present():
    """Result should always include all stress component keys."""
    params = SoilParameters(
        cohesion=15, friction_angle=30,
        soil_density=1800, moisture=0.2, slope_angle=20,
    )
    result = calculate_factor_of_safety(params)
    for key in ("normal_stress", "pore_pressure", "shear_stress",
                "cohesion_contribution", "friction_contribution"):
        assert key in result["components"]
