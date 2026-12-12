# MEMORA — Personal AI Memory & Action System

**Development snapshot: 12 December 2026 | Day 15, Module 2**

MEMORA transforms scattered notes, emails, documents, calendar events and tasks into searchable personal knowledge and actionable information. It combines conventional software engineering, classical machine learning, generative AI, semantic retrieval and agent orchestration.

**Capture → Understand → Remember → Anticipate → Act**

## Problem and objectives

Information scattered across applications increases cognitive workload and makes deadlines and commitments difficult to track. MEMORA aims to consolidate authorized information, classify it, retrieve relevant evidence, extract commitments and ultimately execute approved actions. It is an engineering prototype, not a production-ready autonomous assistant.

## Current capabilities

| Layer | Implementation | Status |
|---|---|---|
| Capture | Manual notes, PDF/TXT ETL, Gmail, Google Calendar, Google Tasks, selected Windows folder | Implemented |
| Understand | Calibrated classical classifier, user correction, Gemini structured extraction service | Implemented; extraction not automatically persisted |
| Remember | PostgreSQL, pgvector, embeddings, semantic and hybrid search, RAG | Implemented; manual indexing and further evaluation required |
| Anticipate | Background Google synchronization | Implemented; proactive deadline reminders pending |
| Act | Direct Google Calendar/Tasks APIs; LangGraph intent routing | Implemented separately; agent execution and approval pending |
| Interface | Swagger UI, Windows tray companion | Implemented; React dashboard pending |

## Architecture

```mermaid
flowchart TD
    N[Manual notes and uploads] --> API[FastAPI]
    G[Google Gmail / Calendar / Tasks] --> SY[OAuth and sync service]
    W[Windows inbox watcher] --> API
    SY --> DB[(PostgreSQL)]
    API --> S[Validation, authentication and services]
    S --> DB
    S --> ML[Calibrated text classifier]
    ML --> DB
    DB --> IDX[Manual chunking and embedding indexing]
    IDX --> V[(pgvector)]
    Q[User question] --> R[Hybrid retrieval and reranking]
    V --> R
    R --> L[Gemini grounded generation]
    L --> A[Answer and sources]
    U[Agent request] --> I[LangGraph intent classifier]
    I --> T[Selected tool and approval requirement]
    T -. Future execution .-> S
    API --> GA[Direct Google action APIs]
    GA --> G
```

The backend is a modular monolith: routers handle HTTP, schemas validate data, services contain business logic, ORM models represent persistence, and dependencies enforce authentication. Training is separated from inference. External model processing requires explicit authorization.

## Technology stack

| Area | Technologies |
|---|---|
| Backend | Python 3.11, FastAPI, Uvicorn, Pydantic, HTTPX |
| Persistence | Supabase PostgreSQL, SQLAlchemy, Psycopg, Alembic, pgvector |
| Security | Argon2, JWT, OAuth 2.0, PKCE, Fernet, SHA-256 |
| Data and ML | Pandas, NumPy, scikit-learn, TF-IDF, Joblib |
| Deep learning | PyTorch CPU MLP (experimental) |
| Generative AI | Google Gemini SDK, JSON Schema |
| Retrieval | Gemini embeddings, rank-bm25, Sentence Transformers, MiniLM cross-encoder |
| Orchestration | LangGraph, langchain-core, APScheduler |
| Desktop | watchdog, plyer, pystray, Pillow |
| Quality | Pytest, Git, application logging |
| Planned | React/Vite, Docker, CI/CD, deployment and monitoring |

## Repository layout

```text
MEMORA/
├── backend/
│   ├── app/
│   │   ├── api/           # HTTP routers
│   │   ├── agents/        # state.py, intent_router.py, graph.py
│   │   ├── models/        # ORM entities
│   │   ├── schemas/       # request/response contracts
│   │   ├── services/      # ML, RAG, Google, persistence
│   │   ├── dependencies/  # authentication
│   │   ├── utils/         # hashing, security, encryption
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── companion/             # Windows watcher, API client, tray
├── migrations/            # Alembic revisions
├── ml/                    # datasets, experiments, artifacts, reports
├── frontend/              # planned dashboard
├── data/
├── docs/
├── .env.example
├── .gitignore
├── README.md
└── LEARNING.md
```

## Backend and data engineering

- Authenticated CRUD with Pydantic validation, dependency injection and appropriate HTTP status codes.
- PostgreSQL identity keys, foreign keys, composite uniqueness, constraints, UTC timestamps, connection pooling and transaction rollback.
- Per-user ownership filters and SHA-256 exact deduplication of normalized title, content and source; timestamps and IDs excluded.
- PDF/TXT ETL with pypdf, Unicode normalization and regex cleaning; 5 MB, 100 PDF pages and 20,000 extracted characters; no OCR.
- Original information is committed before classification; model failures do not erase the original record.
- Imported records use provider/account/source/external identity for synchronization. Changed content resets model metadata; user category corrections are preserved.

### Database model

| Entity | Responsibility |
|---|---|
| User | Identity, email, password hash, active status |
| Information | Owner, title, content, source, hash, timestamps, classification metadata, external identity and sync metadata |
| MemoryChunk | Parent information, chunk offsets, hashes, embedding vector and version metadata |
| ConnectedAccount | Google account identity, encrypted OAuth tokens, scopes, expiration and sync status |
| OAuthState | Hashed single-use state, encrypted PKCE verifier, expiry |

Supported sources: `note`, `email`, `document`, `calendar`, `task`.

Migration history: 0001 baseline; 0002 authentication and ownership; 0003 classification metadata; 0004 semantic memory; 0005 OAuth accounts/state; 0006 external information identity and task source.

## Machine learning and NLP

Six categories: academic, career, finance, meeting, personal and general. Uncertain inputs can abstain as unknown. TF-IDF represents sparse text features; the calibrated classical classifier is the default serving model. Confidence, margin, recognized vocabulary, model version and latency are stored alongside predictions. User corrections are separate from model predictions. Classification lifecycle: pending → classified / abstained / failed.

### Historical development experiments

The initial 120-document synthetic dataset used an 80:20 stratified split and four-fold CV on development data. These are historical development scores, not independent real-world test results.

### Baseline Model Comparison

| Algorithm | CV Accuracy | CV Macro-F1 |
|---|---:|---:|
| Logistic Regression | 71.88% | 68.87% |
| Linear SVM | 70.83% | 67.95% |
| Naive Bayes | 70.83% | 67.90% |
| RBF SVM | 69.79% | 66.59% |
| KNN | 64.58% | 62.33% |
| Random Forest | 41.67% | 37.91% |
| Gradient Boosting | 37.50% | 34.52% |
| Decision Tree | 35.42% | 32.92% |
| AdaBoost | 23.96% | 22.14% |

### Hyperparameter Optimization Results

| Model | Baseline F1 | Tuned F1 | Improvement |
|---|---:|---:|---:|
| Linear SVM | 67.95% | 72.55% | +4.60 pp |
| Logistic Regression | 68.87% | 71.28% | +2.41 pp |
| Naive Bayes | 67.90% | 69.56% | +1.66 pp |

### Selected Development Candidate

TF-IDF + Linear SVM

- Development CV Accuracy: 73.96%
- Development CV Macro-F1: 72.55%
- Total dataset samples: 120
- Development samples: 96
- Excluded previous test samples: 24
- Number of categories: 6
- Cross-validation folds: 4
- Hyperparameter configurations evaluated: 48
- Total model fits: 231
- Experiment runtime: 15.12 seconds

### Best Hyperparameters

- Classifier: LinearSVC
- C: 10
- N-gram range: (1, 1)
- Sublinear TF: False

The later dataset contains 600 synthetic development documents, 120 held-out synthetic benchmark documents and 16 diagnostic inputs. Group-aware splitting, sigmoid calibration, threshold selection, selective accuracy and risk-coverage evaluation reduce avoidable reliability errors. Final benchmark metrics must be taken from the generated reports rather than inferred from the earlier CV scores.

The experimental PyTorch MLP uses TF-IDF (up to 5,000 features), hidden layers 128/64, ReLU, dropout, cross-entropy, AdamW and early stopping. It is not the default deployed classifier. The Enron preparation workflow analyzed 1,702 annotated emails (1,591 unique after deduplication), but weak labels are not verified ground truth; authentic retraining remains pending.

Artifacts and experiment reports are under `ml/artifacts/` and `ml/reports/`. Run trusted local experiments using `python ml/experiments/regression_experiment.py`, `python ml/experiments/advanced_model_comparison.py` and `python ml/experiments/deep_learning_classifier.py`.

## Generative AI and semantic memory

Gemini structured extraction produces summaries, categories, tasks, deadlines, events, entities and uncertainties. Pydantic validates the schema; evidence checks reject unsupported quotations. This does not prove semantic correctness. The extraction service is not yet an automatic ingestion stage.

Semantic memory uses 768-dimensional normalized Gemini embeddings, boundary-aware character chunks (1,200 characters, 200 overlap), batched indexing and cosine similarity. Content hashes and model/chunking versions protect against stale retrieval. Atomic replacement and parent row locks protect indexing consistency. Search is user-scoped and exact, not ANN-indexed.

Advanced RAG combines semantic and BM25 retrieval using reciprocal rank fusion (k=60), optional local MiniLM reranking, conversational query rewriting, context deduplication and budgeting, and structured answers with validated source IDs. Citation validity is not proof of faithfulness. Conversation history is client-managed.

## Google integration and Windows companion

OAuth authorization uses state, PKCE, encrypted tokens, refresh handling and explicit scopes. Gmail inbox, upcoming primary-calendar events and incomplete tasks are fetched within configurable limits. Synchronization upserts by external identity and reports created, updated, unchanged and failed counts. APScheduler periodically synchronizes allowlisted users while the single backend process is running. A process-local lock prevents overlapping sync/action operations.

Direct Google APIs support calendar create/update/delete and task create/update/complete/delete. Local reconciliation handles selected successful deletes/completions; other changes are picked up by subsequent bounded sync. Remote success and local failure are possible and require reconciliation. Direct action APIs are authenticated, but the agent approval workflow is not yet implemented.

The Windows companion monitors only a user-selected inbox folder for PDF/TXT files, waits for stable writes, hashes files, uploads through authenticated HTTP and provides notifications and tray controls. It requires a running backend and companion process; it is not unrestricted device surveillance. Pause/resume, retry and shutdown behavior need additional testing.

## Agentic AI — current milestone

`POST /agent/chat` invokes a LangGraph state machine. Gemini classifies the request into recall, extract, calendar_action, task_action, reminder, general, clarification or unsupported. Conditional edges select an information, action or clarification node. External processing is disabled by default. Action routes return `requires_approval: true` without executing anything.

```mermaid
flowchart LR
    START --> Classify
    Classify -->|Information| Info[Select retrieval/extraction/general tool]
    Classify -->|Action| Action[Select calendar/task/reminder tool]
    Classify -->|Ambiguous| Clarify[Request clarification]
    Classify -->|No consent or failure| END
    Info --> END
    Action --> END
    Clarify --> END
```

Actual agent tool execution, structured plans, durable approval and checkpointing are next milestones.

## Setup (Windows PowerShell)

From the repository root, use Python 3.11 and a PostgreSQL database with pgvector available.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
Copy-Item .env.example .env
```

Configure `.env` using the actual project template and settings. Never commit credentials. The database URL uses `postgresql+psycopg://USERNAME:PASSWORD@HOST:5432/postgres?sslmode=require`; URL-encode passwords. Configure the JWT secret using the name expected by the authentication service. Optional cloud features require `GEMINI_API_KEY`, `GEMINI_MODEL`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`, `TOKEN_ENCRYPTION_KEY` and `APP_TIMEZONE`. Google OAuth requires enabled Gmail, Calendar and Tasks APIs, a web OAuth client and registered callback `http://localhost:8000/auth/google/callback`. Testing-mode refresh tokens may expire.

For an existing legacy database, verify its baseline before applying migrations; do not blindly stamp it. For a new compatible database:

```powershell
alembic upgrade head
alembic current
python -m uvicorn backend.app.main:app --no-access-log
```

Use one backend process for the current scheduler. Swagger: http://localhost:8000/docs; ReDoc: http://localhost:8000/redoc; OpenAPI: http://localhost:8000/openapi.json. Register/login and authorize protected endpoints before use.

Optional background sync settings: `AUTO_SYNC_ENABLED`, `AUTO_SYNC_USER_IDS`, `AUTO_SYNC_INTERVAL_SECONDS` (300), `AUTO_SYNC_EMAIL_LIMIT` (20), `AUTO_SYNC_CALENDAR_DAYS` (30), `AUTO_SYNC_TASK_LIMIT` (50). Enable only for authorized users. Companion settings include `COMPANION_API_URL`, `COMPANION_WATCH_DIR`, `COMPANION_SCAN_EXISTING`, `COMPANION_RECURSIVE`, `COMPANION_MAX_FILE_SIZE_MB`, `COMPANION_FILE_SETTLE_SECONDS`. Run `python -m companion.main` in a second activated terminal and follow the consent/login prompts.

## API reference

| Method | Path | Purpose |
|---|---|---|
| GET | `/`, `/health` | Application status |
| POST | `/auth/register`, `/auth/login` | Account and token |
| POST | `/ingest` | Store information |
| GET | `/notes`, `/notes/{note_id}` | List/retrieve |
| PUT/PATCH/DELETE | `/notes/{note_id}` | Modify/delete |
| POST | `/documents/upload` | PDF/TXT ETL |
| GET | `/ml/health` | Model health |
| POST | `/notes/{note_id}/classify` | Reclassify |
| PATCH | `/notes/{note_id}/category` | User correction |
| POST/GET/DELETE | `/notes/{note_id}/memory` | Index/status/remove memory |
| POST | `/search/semantic`, `/rag/ask` | Search and grounded QA |
| POST | `/auth/google/connect` | Start OAuth |
| GET | `/auth/google/callback` | OAuth callback |
| GET/DELETE | `/integrations/google/status` / disconnect route | Account management (verify disconnect path in Swagger) |
| GET | `/integrations/google/emails`, `/calendar`, `/tasks` (same prefix) | Fetch external information |
| POST | `/integrations/google/sync` | Persist synchronized information |
| POST | `/integrations/google/calendar/events` | Create event |
| PATCH/DELETE | `/integrations/google/calendar/events/{event_id}` | Update/delete event |
| POST | `/integrations/google/tasks` | Create task |
| PATCH/DELETE | `/integrations/google/tasks/{task_id}` | Update/delete task |
| POST | `/integrations/google/tasks/{task_id}/complete` | Complete task |
| GET | `/scheduler/status` | Scheduler status |
| POST | `/agent/chat` | Intent routing |

Swagger is the authoritative current request/response contract.

Example ingestion: `{"title":"Technical interview","content":"Prepare machine learning concepts.","source":"note"}`. Example agent request: `{"message":"Schedule a project meeting tomorrow at 10 AM","allow_external_processing":true}`. The latter selects google_calendar and requires approval; it creates no event.

## Evaluation and verification

| Evidence | Result / qualification |
|---|---|
| Early CRUD tests | 31 passed at the recorded early milestone |
| Backend reliability | 75 tests created at Day 3; current full suite result not established |
| Synthetic embedding benchmark | Top-1 1.0, Recall@3 1.0, MRR@3 1.0 on ten controlled queries |
| Chunking | 4,936 characters, five chunks, 100% non-whitespace coverage in experiment |
| Initial Gemini inference | 5.949 s, 192 input and 177 output tokens (one sample) |
| Google sync | Repeat sync: five unchanged, zero created/updated/failed in observed run |
| Scheduler | Successful automatic sync observed |
| Companion | Startup notification observed; full regression pending |
| Agent | Five manual routing/consent scenarios reported passed on 12 Dec |

Run `python -m pytest -q` using a safe test configuration; avoid destructive tests against real personal data. Mocked tests do not establish live database or provider reliability. Review `ml/reports/` for experiment-specific results.

## Security and limitations

Argon2 password hashing, expiring signed JWTs, ownership filters, encrypted OAuth tokens, SSL database connections, parameterized ORM queries and explicit cloud-processing consent are implemented. RLS is enabled on relevant tables, but privileged backend connections can bypass it; application ownership checks remain essential. Never commit private datasets, tokens, `.env`, logs or personal documents. Do not load untrusted Joblib/PyTorch artifacts.

Remaining limitations: no production rate limiting, email verification, password recovery or token revocation; exact rather than semantic deduplication; hard deletion; no automatic memory indexing; synthetic ML benchmarks and unverified authentic labels; synchronous cloud calls and quota dependence; no guaranteed prompt-injection resistance; bounded sync without comprehensive remote deletion reconciliation; process-local scheduler and companion with no durable queue; no agent execution, durable approval, proactive reminder engine or frontend yet. No production deployment or comprehensive security audit has been established.

## Roadmap

1. Complete agent tool execution, planning, approval and persistent state.
2. Implement proactive reminders and durable automation.
3. Build React dashboard and connect authenticated APIs.
4. Add deployment, CI/CD, observability and reproducible evaluation.
5. Conduct integration, security and real-world quality testing.

Microsoft Outlook integration was deferred because of account authorization constraints. WhatsApp is outside the current scope.

## Learning and author

See [LEARNING.md](LEARNING.md) for the engineering handbook, historical experiments, formulas and debugging lessons.

**Suvani Kapila** — B.E. Computer Science and Engineering (AI & ML), Chandigarh University. [GitHub profile](https://github.com/suvanikapila).
