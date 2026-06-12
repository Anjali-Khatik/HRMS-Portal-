# Saathios HRMS Portal

A Human Resource Management System (HRMS) consisting of a FastAPI backend and a Next.js frontend for employee onboarding, offboarding, performance, recruitment, and related HR workflows.

## Table of Contents
- Project structure
- Features
- Prerequisites
- Local setup
- Running the services
- Development notes
- Contributing
- License

## Project structure

Top-level folders:

- `saathios-backend/` — Python backend (FastAPI) providing agents, APIs and services.
- `saathios-frontend/` — Next.js frontend application, UI components and pages.

Key folders and files:

- `saathios-backend/main.py` — Backend entrypoint.
- `saathios-backend/requirements.txt` — Python dependencies.
- `saathios-backend/agents/` — Agent implementations for onboarding, offboarding, performance, recruitment, etc.
- `saathios-backend/config/settings.py` — Configuration and environment variables.
- `saathios-frontend/app/` — Next.js app routes and pages (onboarding, offboarding, performance, recruitment, dashboard).
- `saathios-frontend/components/` — React components used across the UI.
- `saathios-frontend/package.json` — Frontend dependencies and scripts.
- `docs/` — HR policies and guides (onboarding_guide.md, offboarding_guide.md, policies, etc.).

## Features

- Modular agents for HR flows (onboarding, offboarding, recruitment, performance reviews).
- Frontend dashboard and per-module pages with reusable components.
- Documentation and HR policy markdown files in `docs/`.

## Prerequisites

- Node.js 18+ and npm or pnpm
- Python 3.10+
- (Optional) A running Postgres/Supabase or other storage if the backend is configured to use one — check `saathios-backend/config/settings.py`.

## Local setup

1. Clone the repository.
2. Backend: create and activate a virtual environment, then install dependencies.

```bash
cd saathios-backend
python -m venv .venv
# Windows PowerShell
. .venv/Scripts/Activate.ps1
# macOS / Linux
# source .venv/bin/activate
pip install -r requirements.txt
```

3. Frontend: install Node dependencies.

```bash
cd ../saathios-frontend
npm install
# or: pnpm install
```

## Running the services

Backend (development):

```bash
cd saathios-backend
uvicorn main:app --reload --port 8000
```

Frontend (development):

```bash
cd saathios-frontend
npm run dev
# then open http://localhost:3000
```

If the backend requires environment variables (database, API keys, Supabase, etc.), populate them per `saathios-backend/config/settings.py` (or any `.env` files you use).

## Development notes

- Agents: see `saathios-backend/agents/` for agent implementations and how they route intents.
- Embeddings & intent routing: `saathios-backend/service/` contains embedding helpers and intent router logic.
- Frontend components: `saathios-frontend/components/` is organized by feature and reusable UI elements under `ui/`.
- Docs: update markdown files in `docs/` when HR policies change.

## Contributing

1. Fork or branch the repository.
2. Create a feature branch and open a pull request describing your changes.
3. Keep changes minimal and self-contained; add tests where applicable.

## License

This project does not include a license file by default. Add a LICENSE file to clarify terms (e.g., MIT, Apache-2.0).

---

If you'd like, I can:

- Expand the README with detailed environment variable guidance.
- Add a `CONTRIBUTING.md` and `LICENSE`.
- Create quick-start scripts for Docker or local dev containers.

Tell me which additions you want and I'll add them.
