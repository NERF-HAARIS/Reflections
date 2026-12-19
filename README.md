# Reflections

An honest, evidence-grounded GenAI annual reckoning assistant for individuals and teams.

## Architecture

- **`frontend/`**: Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, Zustand, TanStack Query, Framer Motion
- **`backend/`**: FastAPI, LangGraph, SQLAlchemy 2.0 (async), Alembic, PostgreSQL 16 + `pgvector` (Neon)
- **Deployment**: Vercel Hobby (`frontend/`) + Render Free Web Service (`backend/`) + Neon Free PostgreSQL
