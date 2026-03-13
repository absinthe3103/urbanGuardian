from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.orm import TerrainZone, AnalysisResult
import uuid

router = APIRouter()


@router.get("/zones/{zone_id}/history")
def get_zone_history(zone_id: str, db: Session = Depends(get_db)):
    results = (
        db.query(AnalysisResult)
        .filter(AnalysisResult.sample_id.in_(
            db.query(AnalysisResult.sample_id)  # placeholder join
        ))
        .order_by(AnalysisResult.calculated_at.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": str(r.id),
            "factor_of_safety": r.factor_of_safety,
            "risk_level": r.risk_level,
            "calculated_at": r.calculated_at.isoformat(),
        }
        for r in results
    ]


@router.get("/zones/{zone_id}/heatmap")
def get_zone_heatmap(zone_id: str):
    # Placeholder — returns a mock GeoJSON FeatureCollection
    return {
        "type": "FeatureCollection",
        "features": [],
        "metadata": {"zone_id": zone_id, "note": "PostGIS heatmap endpoint — implement with real data"},
    }
