# SecureSprint

AI-powered, security-first agile project management platform.

## Stack
- **Backend**: FastAPI, SQLAlchemy, PostgreSQL, JWT auth, RBAC
- **Frontend**: React, TypeScript, Tailwind CSS
- **AI**: Task breakdown, sprint planning, security recommendations (Claude API, with offline fallback)

## Quick start (Docker)

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
```

- Backend: http://localhost:8000 (docs at `/docs`)
- Frontend: http://localhost:5173

## Local dev (without Docker)

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

## Key features
- Multi-workspace + RBAC (owner/admin/security_lead/member/viewer)
- Kanban board with drag-and-drop
- Sprint planning
- OWASP Top 10 checklist tracking
- Vulnerability tracker with severity/CVSS
- Risk assessment (likelihood x impact scoring)
- Audit log of all sensitive actions
- AI: feature → task breakdown, sprint plan suggestions, security recommendations

## Project structure
```
backend/app/
  models/     SQLAlchemy models
  schemas/    Pydantic request/response schemas
  routers/    API endpoints
  services/   AI + audit logic
  core/       config, security (JWT/bcrypt), auth deps
frontend/src/
  pages/      route-level views
  components/ shared UI + layout
  context/    auth state
  lib/        API client
```
