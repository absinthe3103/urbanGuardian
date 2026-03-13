import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry
from app.core.database import Base


class TerrainZone(Base):
    __tablename__ = "terrain_zones"

    id         = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name       = Column(String(255), nullable=False)
    location   = Column(Geometry("Polygon", srid=4326), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class SoilSample(Base):
    __tablename__ = "soil_samples"

    id             = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    zone_id        = Column(UUID(as_uuid=True), ForeignKey("terrain_zones.id"))
    coordinates    = Column(Geometry("Point", srid=4326), nullable=False)
    soil_density   = Column(Float, nullable=False)
    moisture       = Column(Float, nullable=False)
    cohesion       = Column(Float, nullable=False)
    friction_angle = Column(Float, nullable=False)
    slope_angle    = Column(Float, nullable=False)
    depth          = Column(Float, default=1.0)
    sampled_at     = Column(DateTime, default=datetime.utcnow)


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id                  = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sample_id           = Column(UUID(as_uuid=True), ForeignKey("soil_samples.id"))
    factor_of_safety    = Column(Float, nullable=False)
    risk_level          = Column(String(10), nullable=False)
    ai_recommendations  = Column(JSON)
    rainfall_mm         = Column(Float, default=0)
    calculated_at       = Column(DateTime, default=datetime.utcnow)
