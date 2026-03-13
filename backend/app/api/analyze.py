from fastapi import APIRouter
from fastapi.responses import Response
from app.models.schemas import AnalyzeRequest, AnalyzeResponse, GridAnalyzeRequest, GridAnalyzeResponse
from app.core.geotechnical import (
    SoilParameters, calculate_factor_of_safety, analyze_grid, apply_rainfall_impact,
)
from app.ai.advisor import generate_engineering_recommendations
from app.ai.report import generate_pdf_report

router = APIRouter()


def _req_to_params(r: AnalyzeRequest) -> SoilParameters:
    return SoilParameters(
        cohesion=r.cohesion,
        friction_angle=r.friction_angle,
        soil_density=r.soil_density,
        moisture=r.moisture,
        slope_angle=r.slope_angle,
        depth=r.depth,
        pore_pressure_ratio=r.pore_pressure_ratio,
    )


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_single(request: AnalyzeRequest):
    params = _req_to_params(request)
    result = calculate_factor_of_safety(params)

    ai_recs = None
    if request.include_ai_recommendations:
        ai_recs = generate_engineering_recommendations(params, result) or None

    # Rainfall scenarios
    scenarios = {}
    for label, mm in [("no_rain", 0), ("moderate_rain_50mm", 50), ("heavy_rain_100mm", 100)]:
        if mm == 0:
            scenarios[label] = {"fs": result["fs"], "risk_level": result["risk_level"].value}
        else:
            wet_params = apply_rainfall_impact(params, mm, 6)
            wet_result = calculate_factor_of_safety(wet_params)
            scenarios[label] = {"fs": wet_result["fs"], "risk_level": wet_result["risk_level"].value}

    return {
        "factor_of_safety": result["fs"],
        "risk_level":        result["risk_level"].value,
        "components":        result["components"],
        "ai_recommendations": ai_recs,
        "rainfall_scenarios": scenarios,
    }


@router.post("/analyze/grid", response_model=GridAnalyzeResponse)
def analyze_grid_endpoint(request: GridAnalyzeRequest):
    grid = [[_req_to_params(cell) for cell in row] for row in request.cells]
    heatmap = analyze_grid(grid).tolist()
    flat = [v for row in heatmap for v in row]
    stable  = sum(1 for v in flat if v > 1.5)
    warning = sum(1 for v in flat if 1.0 < v <= 1.5)
    hazard  = sum(1 for v in flat if v <= 1.0)
    return {
        "heatmap": heatmap,
        "risk_summary": {"stable": stable, "warning": warning, "hazard": hazard},
    }


@router.post("/analyze/report")
def generate_report(request: AnalyzeRequest):
    params = _req_to_params(request)
    result = calculate_factor_of_safety(params)
    ai_recs = generate_engineering_recommendations(params, result)
    analysis = {
        "factor_of_safety":   result["fs"],
        "risk_level":         result["risk_level"].value,
        "ai_recommendations": ai_recs,
    }
    pdf_bytes = generate_pdf_report(analysis, request.model_dump())
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=geotechnical_report.pdf"},
    )
