<h1 align="center">
  Life System Panel
</h1>

Life System Panel is a Phase 1 personal development dashboard inspired by RPG progression systems. It combines a PostgreSQL-backed data model with a Streamlit interface for tracking a user’s life areas, skills, quests, and XP progression.

## Included in this Phase 1 MVP

- PostgreSQL configuration and Docker setup
- SQLAlchemy data model for users, missions, skills, quests, and XP transactions
- Seed data for an initial user, main mission, and skill records
- XP and level calculation service
- Quest creation and completion workflow with default difficulty-based rewards
- Streamlit dashboard for the user status, skills, mission overview, and quest management
- Automated test coverage for database health, seeding, XP logic, and quest logic

## Project structure

- `app/` — main application package
- `app/config.py` — environment-based configuration values
- `app/dashboard.py` — Streamlit dashboard UI
- `app/database/` — database connection and ORM models
- `app/services/` — service-layer business logic for quests, XP, and skills
- `tests/` — automated validation for the MVP
- `docker-compose.yml` — PostgreSQL startup configuration
- `.env.example` — environment template
- `requirements.txt` — Python dependency list

## Local setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and adjust values as needed.
4. Start PostgreSQL:

   ```bash
   docker compose up -d
   ```

5. Run the dashboard from the project root:

   ```bash
   streamlit run app/dashboard.py
   ```

## Verification

The project is validated with:

```bash
python -m compileall app
python -m pytest -q
```

The dashboard is expected to load successfully at http://127.0.0.1:8501 when running from the project root.

## Scope guardrails

This project intentionally stays within the Phase 1 MVP and does not implement AI features, advanced RPG expansion systems, or future-phase product features.
