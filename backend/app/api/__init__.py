from fastapi import APIRouter
from app.api import analyze, zones, simulate

router = APIRouter()
router.include_router(analyze.router, tags=["Analysis"])
router.include_router(zones.router,   tags=["Zones"])
router.include_router(simulate.router, tags=["Simulation"])
