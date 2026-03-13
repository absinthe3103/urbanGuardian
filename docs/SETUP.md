# Manual Setup Guide — Urban Foundation Guardian

## Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ with PostGIS extension

## Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # fill in your API keys
uvicorn app.main:app --reload   # http://localhost:8000
```

## Frontend

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

## Database

```sql
CREATE DATABASE geodb;
\c geodb
CREATE EXTENSION postgis;
```

## Run Tests

```bash
cd backend
pytest tests/unit/ -v
pytest --cov=app --cov-report=html
```
