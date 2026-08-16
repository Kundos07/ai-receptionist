# AI Receptionist — KlinikCare Medical Centre (MVP)

An AI-powered receptionist that lets customers chat naturally to check services,
availability, and book real appointments — validated against a real backend,
with a staff dashboard to monitor bookings and conversations.

## Stack

- **Frontend:** Next.js (React, TypeScript, Tailwind)
- **Backend:** FastAPI (Python)
- **Database:** PostgreSQL (via Docker)
- **AI:** Groq (Llama 3.3 70B) with function/tool calling
- **ORM / Migrations:** SQLAlchemy + Alembic

## Prerequisites

- Python 3.12+
- Node.js 18+
- Docker Desktop

## Setup

### 1. Start the database

```bash
docker compose up -d
```

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\Activate.ps1        # Windows
# source venv/bin/activate       # macOS/Linux

pip install -r requirements.txt

# copy .env.example to .env and fill in your real GROQ_API_KEY
copy .env.example .env

alembic upgrade head
python -m app.scripts.seed        # loads KlinikCare's sample business/services

uvicorn app.main:app --reload --port 8000
```

Backend runs at `http://localhost:8000` (Swagger docs at `/docs`).

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:3000` (chat), `http://localhost:3000/dashboard` (staff view).

## Running tests

```bash
cd backend
python -m pytest tests/ -v
```

## Project structure