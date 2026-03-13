from app.core.geotechnical import SoilParameters, apply_rainfall_impact


def test_no_rainfall_unchanged():
    params = SoilParameters(
        cohesion=15, friction_angle=30,
        soil_density=1800, moisture=0.2, slope_angle=25,
    )
    result = apply_rainfall_impact(params, rainfall_mm=0, duration_hours=0)
    assert result.moisture == params.moisture
    assert result.pore_pressure_ratio == params.pore_pressure_ratio


def test_heavy_rain_increases_pore_pressure():
    params = SoilParameters(
        cohesion=15, friction_angle=30,
        soil_density=1800, moisture=0.1, slope_angle=25,
    )
    result = apply_rainfall_impact(params, rainfall_mm=100, duration_hours=6)
    assert result.pore_pressure_ratio > params.pore_pressure_ratio
