"""
Database integration tests — require a live PostgreSQL + PostGIS instance.
Run with: pytest tests/integration/test_database.py -v
Skip in CI without DB: pytest tests/unit/ -v
"""
import pytest

@pytest.mark.skip(reason="Requires live PostgreSQL + PostGIS — run manually")
def test_placeholder():
    pass
