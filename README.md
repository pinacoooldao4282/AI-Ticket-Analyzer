# 🤖 AI Support Ticket Analyzer

A modern, portfolio-ready **AI Support Ticket Analyzer** built in Python with **FastAPI**, **SQLite (SQLAlchemy ORM)**, **Pydantic v2**, **pytest**, and a sleek web dashboard interface.

Designed specifically as a showcase project for Python backend developers to demonstrate production-grade architecture, clean code practices, RESTful API design, background AI enrichment, and comprehensive testing in job interviews.

---

## 🌟 Key Features

- **Full Ticket Lifecycle (CRUD)**: Create, view, update, search, filter, and delete customer support tickets.
- **Automated AI Analysis Engine**:
  - **Auto Category Classification**: Categorizes tickets into `Technical`, `Billing`, `Feature Request`, or `General`.
  - **Urgency & Priority Scoring**: Assigns `Low`, `Medium`, `High`, or `Urgent` based on NLP urgency signals.
  - **Short Executive Summaries**: Generates 1-2 sentence summaries for quick triage.
  - **Contextual Draft Responses**: Drafts customized support agent responses ready for copy-paste.
- **Extensible AI Strategy Pattern**:
  - **Default**: Zero-cost, 100% offline rule-based NLP Heuristic Engine (reproducible, instant, zero external API key required).
  - **Pluggable LLM Adapter**: Seamlessly toggles to **OpenAI (GPT-4o-mini)** via environment variables (`AI_MODE=openai`).
- **Real-Time Analytics Dashboard**: Visual summary metrics (open tickets, priority distribution, AI analysis coverage rate).
- **Clean Architecture & Separation of Concerns**: Modular structure separating Routers, Schemas, Models, Services, and Configuration.
- **Robust Quality**: Centralized logging, input validation, custom HTTP error handlers, and automated test suite (`pytest`).

---

## 🏗️ Project Architecture

```
ai-ticket-analyzer/
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI app entrypoint, middleware, static mounting
│   ├── config.py              # Centralized environment settings (Pydantic BaseSettings)
│   ├── logger.py              # Structured logging configuration
│   ├── database.py            # SQLite engine, SessionLocal, and ORM Base setup
│   ├── models/
│   │   ├── __init__.py
│   │   └── ticket.py          # SQLAlchemy ORM model & Enums (Status, Priority, Category)
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── ticket.py          # Pydantic validation & response serialization schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ticket_service.py  # CRUD business logic layer
│   │   └── ai_service.py      # AI Analysis engine (NLP rules + optional LLM)
│   ├── routers/
│   │   ├── __init__.py
│   │   └── tickets.py         # RESTful API Endpoints (/api/v1/tickets)
│   └── static/
│       ├── index.html         # Single Page Dashboard UI
│       ├── styles.css         # Modern styling & design system
│       └── app.js             # Frontend API interaction & DOM logic
├── tests/
│   ├── __init__.py
│   ├── test_tickets_api.py    # Endpoint integration tests & error handling
│   └── test_ai_service.py     # AI NLP unit tests
├── seed_data.py               # Helper script to populate sample support tickets
├── .env.example               # Environment configuration template
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation & interview guide
```

---

## 🛠️ Tech Stack

- **Backend**: Python 3.11+, FastAPI, Uvicorn
- **Database**: SQLite, SQLAlchemy ORM
- **Validation**: Pydantic v2, Pydantic-Settings
- **Testing**: Pytest, HTTPX (`TestClient`)
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism design system), JavaScript (Fetch API)

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ installed on your system.

### 2. Clone & Setup Virtual Environment

```bash
# Navigate into project root directory
cd ai-ticket-analyzer

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment (Optional)

Copy the `.env.example` file to `.env`:

```bash
cp .env.example .env
```

*By default, `AI_MODE=heuristic` works offline without an OpenAI key.*

### 5. Seed Sample Support Tickets

Populate the database with realistic sample tickets to test AI analysis and dashboard widgets immediately:

```bash
python seed_data.py
```

### 6. Run the Application Server

```bash
uvicorn app.main:app --reload
```

Open your browser and navigate to:
- **Web Interface**: `http://127.0.0.1:8000/`
- **Interactive API Docs (Swagger UI)**: `http://127.0.0.1:8000/docs`

---

## 🧪 Running Automated Tests

Run the full pytest suite with verbose output:

```bash
pytest -v
```

All API CRUD, filtering, AI classification accuracy, and custom exception handler tests will execute in an isolated temporary SQLite test database.

---

## 📡 API Endpoint Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/tickets` | Create a new ticket (triggers optional auto AI analysis) |
| `GET` | `/api/v1/tickets` | List tickets (supports filtering by `status`, `priority`, `category`, `search`, and pagination) |
| `GET` | `/api/v1/tickets/{id}` | Get single ticket details |
| `PUT` | `/api/v1/tickets/{id}` | Update ticket attributes |
| `DELETE` | `/api/v1/tickets/{id}` | Delete ticket by ID |
| `POST` | `/api/v1/tickets/{id}/analyze` | Trigger or re-run AI analysis on existing ticket |
| `GET` | `/api/v1/tickets/stats/summary` | Get aggregate metrics (open count, priority breakdown, AI analysis coverage) |

### Example Request Body (`POST /api/v1/tickets`)
```json
{
  "title": "Database connection pool timeout in production cluster",
  "description": "PostgreSQL database pool max limit reached during peak hours with connection pool errors.",
  "auto_analyze": true
}
```

---

## 🎯 Job Interview Discussion Guide

When presenting this project in a Python developer interview, highlight these technical choices:

### 1. Why FastAPI and Pydantic v2?
> *"I selected FastAPI for its high-performance asynchronous capabilities, automated OpenAPI documentation generation, and strict type safety using Pydantic v2. Pydantic validates incoming payloads at the boundary before they hit business logic."*

### 2. How is the AI Engine Architected? (Strategy Pattern)
> *"I implemented the Strategy Pattern in `AITicketAnalyzer`. By default, it uses a zero-cost, deterministic rule-based keyword & NLP heuristic engine. However, the interface allows swapping to an external LLM (like OpenAI GPT-4o) via environment configuration without changing any caller logic in `TicketService`."*

### 3. Layered Separation of Concerns
> *"The project follows clean architecture principles: `routers` handle HTTP requests and dependencies, `schemas` handle data validation and serialization, `models` map ORM tables, and `services` encapsulate business logic and database sessions."*

### 4. Database & Scaling Path
> *"For low complexity and local portability, SQLite with SQLAlchemy was chosen. To scale this system for high-concurrency production workloads, we would migrate the database connection URL to PostgreSQL with AsyncPG and move long-running AI analysis tasks to background workers like Celery or Redis Queue."*
