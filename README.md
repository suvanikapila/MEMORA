
# MEMORA — Personal AI Memory & Action System

## Overview

MEMORA is an intelligent personal assistant designed to
capture, understand, organize and retrieve information
from emails, documents, notes and calendars.

It aims to identify important commitments, upcoming
deadlines and pending tasks while assisting users in
taking informed actions.

## Core Workflow

Capture → Understand → Remember → Anticipate → Act

## Planned Features

- Email and document ingestion
- Machine learning-based message classification
- Intelligent task and deadline extraction
- Semantic memory and vector search
- Retrieval-Augmented Generation (RAG)
- AI-powered conversational assistant
- Proactive reminders and follow-up detection
- Human-approved automated actions
- Interactive dashboard

## Planned Technology Stack

- Frontend: React, Node.js
- Backend: Python, FastAPI, Uvicorn
- Database: PostgreSQL, Supabase, pgvector
- Machine Learning: scikit-learn, pandas, NumPy
- Generative AI: Gemini API
- Agent Orchestration: LangGraph
- Integrations: Microsoft Graph API
- Version Control: Git and GitHub

## Current Development Status

Phase 1: Backend Foundation

- [x] Development environment setup
- [x] Project scaffolding
- [x] Virtual environment configuration
- [x] FastAPI backend initialization
- [x] Basic API endpoints
- [ ] Database integration
- [ ] Data ingestion pipeline
- [ ] Machine learning pipeline
- [ ] LLM integration
- [ ] Semantic memory and RAG
- [ ] AI agent development
- [ ] Frontend development
- [ ] Deployment

## Running the Backend

Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r backend/requirements.txt
```

Start the backend:

```powershell
python -m uvicorn backend.app.main:app
```

## Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Welcome endpoint |
| GET | /health | Basic health check |
| GET | /docs | Interactive API documentation |

## Project Status

Under active development.
