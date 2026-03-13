from fastapi import APIRouter
from app.models.schemas import SimulateRequest
from app.core.geotechnical import SoilParameters, calculate_factor_of_safety

router = APIRouter()


@router.post("/simulate")
def simulate(request: SimulateRequest):
    """What-if scenario: override any soil parameter and recalculate Fs."""
    base = request.base_request.model_dump()
    base.update(request.what_if)

    params = SoilParameters(
        cohesion=base["cohesion"],
        friction_angle=base["friction_angle"],
        soil_density=base["soil_density"],
        moisture=base["moisture"],
        slope_angle=base["slope_angle"],
        depth=base.get("depth", 1.0),
        pore_pressure_ratio=base.get("pore_pressure_ratio", 0.0),
    )
    result = calculate_factor_of_safety(params)
    return {
        "applied_parameters": base,
        "factor_of_safety":   result["fs"],
        "risk_level":         result["risk_level"].value,
        "components":         result["components"],
    }
