import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)

STABLE_PAYLOAD = {
    "soil_density": 1800, "moisture": 0.1, "slope_angle": 15,
    "cohesion": 20, "friction_angle": 35, "depth": 1.0,
    "pore_pressure_ratio": 0.0, "include_ai_recommendations": False,
}

HAZARD_PAYLOAD = {
    "soil_density": 2000, "moisture": 0.45, "slope_angle": 45,
    "cohesion": 5, "friction_angle": 20, "depth": 1.0,
    "pore_pressure_ratio": 0.4, "include_ai_recommendations": False,
}


def test_health_check():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_analyze_stable():
    r = client.post("/api/v1/analyze", json=STABLE_PAYLOAD)
    assert r.status_code == 200
    data = r.json()
    assert data["factor_of_safety"] > 1.5
    assert data["risk_level"] == "stable"


def test_analyze_hazard():
    r = client.post("/api/v1/analyze", json=HAZARD_PAYLOAD)
    assert r.status_code == 200
    data = r.json()
    assert data["factor_of_safety"] < 1.0
    assert data["risk_level"] == "hazard"


def test_rainfall_scenarios_present():
    r = client.post("/api/v1/analyze", json=STABLE_PAYLOAD)
    data = r.json()
    assert "no_rain" in data["rainfall_scenarios"]
    assert "heavy_rain_100mm" in data["rainfall_scenarios"]


def test_simulate_endpoint():
    payload = {
        "base_request": STABLE_PAYLOAD,
        "what_if": {"slope_angle": 45, "moisture": 0.45, "pore_pressure_ratio": 0.4},
    }
    r = client.post("/api/v1/simulate", json=payload)
    assert r.status_code == 200
    assert "factor_of_safety" in r.json()
