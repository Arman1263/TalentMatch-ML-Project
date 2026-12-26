# TalentMatch

TalentMatch is a full-stack AI-powered job recommendation platform for candidates and recruiters. It uses FastAPI, SQLAlchemy, PostgreSQL, React, and Vite/MUI.

## Features

- Candidate and recruiter registration with JWT authentication
- Role-based candidate and recruiter dashboards
- Candidate profile, skills, resume upload, activation, deletion, and saved jobs
- PDF and DOCX resume text extraction
- Job search with location, employment type, skill, and experience filters
- Candidate applications and recruiter application-status management
- Hybrid recommendation engine using TF-IDF, semantic embeddings, and skill overlap
- Match explanations, matched skills, missing skills, and learning recommendations
- Recruiter-owned job CRUD and candidate ranking
- Docker Compose deployment for PostgreSQL, FastAPI, and the React frontend

## Architecture

```text
frontend/  React + TypeScript + MUI
backend/   FastAPI + SQLAlchemy + Alembic
backend/app/services/ml/  TF-IDF, skill extraction, semantic matching
backend/storage/resumes/  Uploaded resume files
infrastructure/           Deployment configuration
```

## Requirements

- Python 3.12+
- Node.js 20+
- PostgreSQL 14+ (or Docker)
- Docker Desktop for the Compose setup

## Local setup

### 1. Configure environment

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Set `DATABASE_URL` and `SECRET_KEY`. The backend reads `backend/.env` by default, so copy values there before running it outside Docker:

```powershell
Copy-Item .env.example backend/.env
```

Replace placeholder secrets before production use.

### 2. Start PostgreSQL

Install and start PostgreSQL locally, then create a database and user. With Docker:

```powershell
docker compose up db -d
```

### 3. Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

API documentation: `http://localhost:8000/docs`

### 4. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Frontend: `http://localhost:5173`

Set `VITE_API_URL` if the backend is not at `http://127.0.0.1:8000`.

## Docker Compose

```powershell
docker compose up --build
```

Services:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

The backend container runs Alembic migrations before starting.

## Environment variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection URL |
| `SECRET_KEY` | JWT signing secret |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access-token lifetime |
| `CORS_ORIGINS` | Comma-separated allowed browser origins |
| `VITE_API_URL` | Frontend API base URL |
| `POSTGRES_PASSWORD` | Docker Compose PostgreSQL password |

## Database migrations

Create a migration after model changes:

```powershell
cd backend
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

Roll back the latest migration:

```powershell
alembic downgrade -1
```

## Recommendation engine

TalentMatch calculates a weighted match score:

- 25% TF-IDF text similarity
- 45% local Sentence Transformer semantic similarity
- 30% required-skill overlap

Semantic matching falls back to a score of zero when the local model cannot be loaded, allowing the TF-IDF and skill components to remain available. Missing resume text, incomplete profiles, and empty job descriptions are handled without crashing. Results include matched skills, missing skills, and learning suggestions.

## Tests

Backend:

```powershell
cd backend
python -m pytest tests -q
```

Frontend:

```powershell
cd frontend
npm run build
npm run lint
```