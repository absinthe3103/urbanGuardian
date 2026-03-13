from unittest.mock import patch
from app.core.geotechnical import SoilParameters, RiskLevel, calculate_factor_of_safety
from app.ai.advisor import generate_engineering_recommendations


def test_stable_slope_skips_ai():
    """AI should NOT be called for stable slopes (Fs > 1.5)."""
    params = SoilParameters(
        cohesion=20, friction_angle=35,
        soil_density=1800, moisture=0.1, slope_angle=15,
    )
    result = calculate_factor_of_safety(params)
    with patch("app.ai.advisor.call_llm_api") as mock_llm:
        output = generate_engineering_recommendations(params, result)
        mock_llm.assert_not_called()
    assert output == {}
