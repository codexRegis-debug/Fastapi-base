## Fastapi-base (FastAPI + SQLAlchemy + PostgreSQL)

A lightweight, self-hosted Backend-as-a-Service (BaaS) inspired by Supabase. Built with FastAPI, SQLAlchemy, and PostgreSQL, it gives you instant REST APIs, user authentication, and database management out of the box.

# Features

• Auto-Generated CRUD APIs: Expose PostgreSQL tables over REST with automatic filtering, pagination, and OpenAPI docs.
• Built-in Auth: Ready-to-use JWT authentication, user signup/login, and role-based access control.
• Async Database Layer: Powered by SQLAlchemy 2.0 and asyncpg for high-concurrency PostgreSQL queries.
• Schema Migrations: Version-controlled database changes using Alembic.
• Docker Ready: Spin up the API and PostgreSQL database together in seconds.

Tech Stack

• Framework: FastAPI
• ORM & Migrations: SQLAlchemy 2.0 + Alembic
• Database: PostgreSQL
• Auth: JWT (Python-JOSE / Passlib)

Quick Start


1. Clone & Configure

bash
git clone https://github.com/codexRegis-debug/Fastapi-base.git
cd Fastapi-base
cp .env.example .env
Use code with caution.

2. Run with Docker (Recommended)

bash
docker-compose up --build
Use code with caution.
The API will be live at http://localhost:8000 and interactive docs at http://localhost:8000/docs.

3. Local Setup (Manual)

bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
Use code with caution.

Project Structure

Show Code
Download diagram SVG

License

MIT
