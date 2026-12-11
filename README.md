
# MEMORA — Personal AI Memory & Action System

## Overview

MEMORA is an intelligent personal memory and action system designed
to capture, understand, organize, retrieve and act upon information
from multiple sources.

The system aims to transform scattered information from emails,
documents, notes and calendars into structured, searchable and
actionable knowledge using Machine Learning, Natural Language
Processing and Generative AI.

MEMORA follows five core principles:

**Capture → Understand → Remember → Anticipate → Act**

## Problem Statement

Individuals receive large amounts of information through emails,
documents, messages, notes and calendar events. Managing this
information manually can lead to forgotten tasks, missed deadlines,
inefficient information retrieval and increased cognitive workload.

MEMORA aims to address these challenges through a centralized,
AI-powered personal information management system.

## Project Objectives

- Capture information from multiple authorized sources.
- Store and organize information persistently.
- Automatically classify incoming information.
- Extract important facts, tasks and deadlines.
- Enable semantic search and contextual information retrieval.
- Generate context-aware responses using LLMs.
- Identify upcoming deadlines and pending tasks.
- Assist users through intelligent reminders and AI agents.
- Perform authorized actions with user approval.
- Maintain information privacy and security.

## Current Features

### Backend Engineering

- RESTful API using FastAPI.
- Modular and maintainable backend architecture.
- Pydantic request and response validation.
- Complete CRUD operations.
- Path and query parameter validation.
- Custom exception handling.
- Appropriate HTTP status codes.
- Dependency injection.
- Automatic interactive API documentation.

### Database Engineering

- Persistent PostgreSQL storage using Supabase.
- SQLAlchemy Object Relational Mapping (ORM).
- Automatic database-generated primary keys.
- Database-level integrity constraints.
- Transaction management with commit and rollback.
- Database connection pooling.
- Independent database sessions for each request.
- Row Level Security enabled.
- UTC creation and modification timestamps.

### Information Management

- Manual information ingestion.
- Information retrieval using unique IDs.
- Source-based information filtering.
- Full and partial information updates.
- Permanent information deletion.
- SHA-256 based exact duplicate detection.
- Database-level uniqueness enforcement.
- Preservation of timestamps for unchanged information.

## System Architecture

### Current Architecture

    Client / Swagger UI
            |
            v
    FastAPI API Layer
            |
            v
    Pydantic Validation
            |
            v
    Service Layer
            |
            v
    SQLAlchemy ORM
            |
            v
    Psycopg Database Driver
            |
            v
    Supabase PostgreSQL Database

### Planned AI Architecture

    Information Sources
    (Emails, Notes, Documents, Calendar)
            |
            v
    Information Ingestion Pipeline
            |
            v
    Data Cleaning and Preprocessing
            |
            v
    ML-Based Information Classification
            |
            v
    LLM-Based Information Extraction
            |
            v
    Structured and Vector Storage
            |
            v
    Semantic Search and RAG
            |
            v
    AI Agent and Action Management
            |
            v
    User Dashboard and Notifications

## Technology Stack

### Currently Implemented

| Technology | Purpose |
|------------|---------|
| Python 3.11 | Backend programming |
| FastAPI | REST API development |
| Uvicorn | ASGI application server |
| Pydantic | Data validation |
| PostgreSQL | Relational database |
| Supabase | Cloud database hosting |
| SQLAlchemy | Object Relational Mapping |
| Psycopg | PostgreSQL database driver |
| python-dotenv | Environment configuration |
| hashlib | SHA-256 hashing |
| Git | Version control |

### Planned Technologies

| Technology | Purpose |
|------------|---------|
| Pandas | Data processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine learning |
| TF-IDF | Text feature extraction |
| Gemini API | Generative AI and LLM integration |
| pgvector | Vector storage and similarity search |
| LangGraph | AI agent orchestration |
| Microsoft Graph API | Outlook and calendar integration |
| OAuth 2.0 | Authorized external integrations |
| React | Frontend development |
| Vite | Frontend build tooling |
| Pytest | Automated testing |
| Alembic | Database migrations |
| Docker | Containerization |
| GitHub Actions | CI/CD automation |

## Project Structure

    MEMORA/
    |
    |-- backend/
    |   |-- __init__.py
    |   |-- init_db.py
    |   |-- requirements.txt
    |   |
    |   |-- app/
    |   |   |-- __init__.py
    |   |   |-- main.py
    |   |   |-- database.py
    |   |   |-- exceptions.py
    |   |   |
    |   |   |-- api/
    |   |   |   |-- __init__.py
    |   |   |   |-- notes.py
    |   |   |
    |   |   |-- models/
    |   |   |   |-- __init__.py
    |   |   |   |-- information.py
    |   |   |
    |   |   |-- schemas/
    |   |   |   |-- __init__.py
    |   |   |   |-- information.py
    |   |   |
    |   |   |-- services/
    |   |   |   |-- __init__.py
    |   |   |   |-- note_service.py
    |   |   |
    |   |   |-- utils/
    |   |       |-- __init__.py
    |   |       |-- hashing.py
    |   |
    |   |-- tests/
    |
    |-- frontend/
    |-- data/
    |-- docs/
    |-- .env
    |-- .env.example
    |-- .gitignore
    |-- README.md
    |-- LEARNING.md

## Database Schema

### Information Table

| Column | Data Type | Description |
|--------|-----------|-------------|
| note_id | BIGINT | Auto-generated primary key |
| title | VARCHAR(200) | Information title |
| content | TEXT | Raw textual information |
| source | VARCHAR(20) | Information source |
| content_hash | VARCHAR(64) | Unique SHA-256 hash |
| created_at | TIMESTAMPTZ | Record creation timestamp |
| updated_at | TIMESTAMPTZ | Last modification timestamp |

### Database Constraints

- Primary key constraint on note_id.
- Unique constraint on content_hash.
- NOT NULL constraints on required columns.
- CHECK constraints for supported information sources.
- CHECK constraints for title and content lengths.
- Automatic identity-based ID generation.

### Supported Information Sources

- note
- email
- document
- calendar

Currently, these sources can be supplied through manual ingestion.
Automated email, document and calendar integrations are planned.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Application information |
| GET | /health | Application health check |
| POST | /ingest | Create new information |
| GET | /notes | List and filter information |
| GET | /notes/{note_id} | Retrieve specific information |
| PUT | /notes/{note_id} | Replace existing information |
| PATCH | /notes/{note_id} | Partially update information |
| DELETE | /notes/{note_id} | Delete information |

## HTTP Status Codes

| Status Code | Meaning |
|-------------|---------|
| 200 | Successful retrieval or update |
| 201 | Information created successfully |
| 204 | Information deleted successfully |
| 404 | Information not found |
| 409 | Duplicate information conflict |
| 422 | Request validation error |
| 500 | Internal server error |

## Duplicate Detection

MEMORA uses SHA-256 hashing to identify exact duplicate information.

The duplicate detection process includes:

1. Validate and normalize incoming information.
2. Extract the title, content and source.
3. Serialize the selected fields deterministically.
4. Generate a SHA-256 hash.
5. Store the hash alongside the information.
6. Enforce uniqueness through PostgreSQL.
7. Return HTTP 409 when duplicate information is detected.

Timestamps and record IDs are excluded from hash generation.

This ensures that submitting identical normalized information at
different times does not create duplicate records.

The current implementation detects exact duplicates rather than
semantically similar information.

## Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Supabase PostgreSQL database
- A terminal or command prompt

### 1. Open the project directory

    cd MEMORA

### 2. Create a virtual environment

Windows:

    py -3.11 -m venv .venv

Linux or macOS:

    python3.11 -m venv .venv

### 3. Activate the virtual environment

Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Linux or macOS:

    source .venv/bin/activate

### 4. Install dependencies

    python -m pip install -r backend/requirements.txt

### 5. Configure environment variables

Create a .env file in the project root.

Add the PostgreSQL connection string:

    DATABASE_URL="postgresql+psycopg://USERNAME:PASSWORD@HOST:5432/postgres?sslmode=require"

Replace the placeholders with your own database credentials.

For Supabase, use the appropriate connection string from the
project dashboard. URL-encode special characters in the password
when necessary.

Never commit the .env file to version control.

### 6. Initialize the database

    python -m backend.init_db

Expected output:

    Database tables created successfully

### 7. Start the backend server

    python -m uvicorn backend.app.main:app --reload

The application will be available at:

http://127.0.0.1:8000

## API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI specification: http://127.0.0.1:8000/openapi.json

## Example API Usage

### Create Information

POST /ingest

    {
        "title": "Technical Interview",
        "content": "Prepare machine learning concepts.",
        "source": "note"
    }

### Example Response

    {
        "note_id": 1,
        "data": {
            "title": "Technical Interview",
            "content": "Prepare machine learning concepts.",
            "source": "note",
            "created_at": "2026-12-03T10:00:00Z",
            "updated_at": "2026-12-03T10:00:00Z"
        },
        "message": "Information stored successfully"
    }

The ID and timestamps above are illustrative.

### Retrieve Information

    GET /notes/1

### Filter Information

    GET /notes?source=email&limit=10

### Replace Information

PUT /notes/1

    {
        "title": "Updated Interview",
        "content": "Prepare Python and machine learning.",
        "source": "note"
    }

### Partially Update Information

PATCH /notes/1

    {
        "title": "AI/ML Technical Interview"
    }

### Delete Information

    DELETE /notes/1

## Testing

The following operations have been manually tested:

- Information creation.
- Information retrieval.
- Source-based filtering.
- Duplicate detection.
- Full information replacement.
- Partial information updates.
- Timestamp preservation.
- Information deletion.
- Database persistence after server restart.
- Invalid request handling.
- Nonexistent record handling.
- Transaction rollback during duplicate conflicts.

Automated unit and integration testing using Pytest is planned.

## Security and Privacy

MEMORA follows a privacy-conscious development approach.

Current security measures include:

- Environment-based credential management.
- Exclusion of credentials from version control.
- Encrypted database connections using SSL.
- Request validation.
- Database integrity constraints.
- Row Level Security enabled on the information table.
- SQLAlchemy parameterized query construction.
- Transaction rollback during failed operations.

Planned security improvements include:

- User authentication and authorization.
- User-specific information isolation.
- OAuth-based external integrations.
- Least-privilege database access.
- API rate limiting.
- Audit logging.
- Stronger database certificate verification.
- Explicit user approval for external actions.

The current application is a single-user development prototype.
It should only be used with synthetic or non-sensitive information
until authentication and authorization are implemented.

## Development Roadmap

### Phase 1 — Backend and Data Engineering

- [x] Development environment setup
- [x] Git initialization
- [x] FastAPI backend
- [x] Modular architecture
- [x] Request and response validation
- [x] CRUD operations
- [x] SHA-256 duplicate detection
- [x] PostgreSQL integration
- [x] SQLAlchemy ORM
- [x] Database session management
- [x] Persistent information storage
- [x] Manual integration testing
- [ ] Automated testing
- [ ] Application logging
- [ ] Database migrations
- [ ] Information ingestion pipelines
- [ ] Document processing

### Phase 2 — Machine Learning and NLP

- [ ] Dataset preparation
- [ ] Text preprocessing
- [ ] Feature engineering
- [ ] TF-IDF vectorization
- [ ] Information classification
- [ ] Logistic Regression
- [ ] Naive Bayes
- [ ] Model evaluation
- [ ] Model comparison
- [ ] ML pipeline integration

### Phase 3 — Generative AI and Intelligent Memory

- [ ] LLM integration
- [ ] Prompt engineering
- [ ] Structured information extraction
- [ ] Text embeddings
- [ ] Vector database integration
- [ ] Semantic similarity search
- [ ] Retrieval-Augmented Generation (RAG)
- [ ] Context-aware question answering
- [ ] Task and deadline extraction
- [ ] AI agent development
- [ ] Tool calling and action approval

### Phase 4 — Integrations and Deployment

- [ ] Microsoft Graph API integration
- [ ] Outlook email ingestion
- [ ] Calendar integration
- [ ] User authentication
- [ ] Intelligent reminders
- [ ] React frontend
- [ ] Interactive user dashboard
- [ ] Background task processing
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Application monitoring
- [ ] Cloud deployment

## Current Limitations

- Single-user development prototype.
- Manual information ingestion only.
- No authentication or user-level authorization.
- No machine learning models integrated yet.
- No LLM or vector search integration yet.
- Exact duplicate detection only.
- No automated testing framework yet.
- No concurrent update protection.
- Hard deletion without recovery.
- No frontend application yet.

## Learning Objectives

MEMORA is being developed as an end-to-end engineering project
to gain practical experience in:

- Python software engineering
- Backend development
- REST API design
- Database engineering
- Data engineering
- Machine learning
- Natural language processing
- Generative AI
- Retrieval-Augmented Generation
- Agentic AI
- System design
- MLOps and LLMOps
- Cloud deployment

Detailed learning notes and implementation milestones are
maintained in LEARNING.md.

## Project Status

**Active Development**

Current milestone: Persistent backend and database engineering.

The core information management API has been implemented and
integrated with PostgreSQL.

Next milestone: Backend reliability, automated testing and
information ingestion pipelines.

## Author

**Suvani Kapila**

B.E. Computer Science and Engineering (Artificial Intelligence
and Machine Learning)

Chandigarh University

GitHub: https://github.com/suvanikapila

## Backend Milestone — v0.4.0

### Authentication and Security
- User registration and login
- Argon2 password hashing
- JWT-based authentication
- Protected API endpoints
- User-specific data ownership
- User-specific duplicate detection

### Database Management
- PostgreSQL hosted on Supabase
- SQLAlchemy ORM
- Alembic database migrations
- Foreign key relationships
- Composite unique constraints
- Database indexing

### Document Ingestion
- PDF and TXT file uploads
- Text extraction using pypdf
- Unicode normalization
- Regex-based text cleaning
- ETL pipeline
- File size and content validation
- Duplicate document detection

### Reliability
- Automated testing using Pytest
- Mock database sessions
- API, authentication and authorization tests
- Rotating application logs
- Request duration monitoring

### Current Limitations
- Scanned PDFs requiring OCR are not supported.
- Maximum file size is 5 MB.
- Maximum extracted content is 20,000 characters.
- Email verification and password recovery are pending.
- Production security hardening is pending.
- AI-based information understanding is not yet implemented.
## Machine Learning — Initial Classification

MEMORA uses supervised multiclass text classification
to categorize incoming information.

### Dataset
- 120 synthetic labelled samples
- 6 balanced categories
- 80:20 stratified train-test split
- 4-fold stratified cross-validation

### Models Evaluated
- Dummy Classifier
- Multinomial Naive Bayes
- Logistic Regression

### Feature Representation
- Bag of Words
- TF-IDF
- Unigrams and bigrams

### Initial Results
- Selected model: TF-IDF + Logistic Regression
- Cross-validation accuracy: 71.88%
- Cross-validation macro-F1: 68.87%
- Baseline accuracy: 16.67%

### Current Limitations
- Small synthetic training dataset
- Low predicted class probabilities
- Limited contextual understanding
- Out-of-vocabulary words
- Single-label classification
- Real-world generalization not yet established
## Advanced Machine Learning Experimentation

MEMORA includes a consolidated machine learning experimentation
framework for document classification and model optimization.

### Implemented Features

- Linear and Polynomial Regression experiments
- Ridge, Lasso and Elastic Net regularization
- Comparison of nine classification algorithms
- Stratified 4-fold cross-validation
- Hyperparameter optimization using GridSearchCV
- TF-IDF feature optimization
- Bias-variance and generalization gap analysis
- Automated performance reports and visualizations
- Model serialization using Joblib
- Model metadata and traceability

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

### Model Artifacts

- `ml/artifacts/candidate_classifier.joblib`
- `ml/artifacts/candidate_metadata.json`

### Experiment Reports

- `ml/reports/regression_comparison.csv`
- `ml/reports/regression_comparison.png`
- `ml/reports/advanced_baseline_comparison.csv`
- `ml/reports/tuned_model_comparison.csv`
- `ml/reports/advanced_model_comparison.png`
- `ml/reports/generalization_analysis.png`
- `ml/reports/tuning_improvement.png`

### Run Experiments

Regression experiment:

    python ml/experiments/regression_experiment.py

Advanced classification experiment:

    python ml/experiments/advanced_model_comparison.py

### Key Findings

- Linear classifiers performed better than tree-based models
  on the current sparse text dataset.
- Hyperparameter optimization improved development performance.
- Unigrams performed better than unigrams combined with bigrams
  in the selected configurations.
- Perfect training performance did not guarantee generalization.
- Unknown vocabulary can produce unreliable predictions.

### Current Limitations

- Small and synthetic training dataset.
- Significant generalization gaps across multiple classifiers.
- Potential optimism in hyperparameter selection scores.
- Independent evaluation is pending.
- Model abstention and uncertainty handling are not implemented.
- ML pipeline integration with FastAPI is pending.

The serialized model is a development candidate and is not yet
considered production-ready.
## Advanced Machine Learning and Model Reliability

MEMORA includes an advanced document classification pipeline
with uncertainty handling and probability calibration.

### Dataset Engineering

- Expanded development dataset to 600 synthetic documents.
- Six balanced document categories.
- Held-out synthetic benchmark of 120 documents.
- 16 unknown and ambiguous diagnostic inputs.
- Group-based dataset organization to reduce data leakage.
- Automated dataset quality and duplicate checks.
- Preservation of previous dataset versions.

### Unsupervised Learning

- Principal Component Analysis (PCA).
- Truncated Singular Value Decomposition (SVD).
- K-Means clustering.
- Hierarchical clustering.
- DBSCAN.
- Elbow method and silhouette analysis.
- Internal and external clustering evaluation metrics.

### Classification Pipeline

- Logistic Regression.
- Linear Support Vector Machine.
- Multinomial Naive Bayes.
- SVD-based classification.
- Stratified group-aware cross-validation.
- Model selection using Macro-F1.
- Sigmoid probability calibration.
- Out-of-fold probability estimation.

### Model Reliability

- Confidence threshold optimization.
- Confidence margin analysis.
- Unknown vocabulary detection.
- Model abstention for uncertain predictions.
- Coverage and selective accuracy analysis.
- Multiclass ROC-AUC evaluation.
- Brier Score, Log Loss and Expected Calibration Error.
- Model serialization and inference smoke tests.

### Model Artifacts

The training pipeline generates:

- memora_classifier.joblib
- memora_classifier_metadata.json
- Classification and clustering evaluation reports.
- Confusion matrix and ROC curves.
- Calibration and risk-coverage visualizations.

### Current Limitations

- Training and benchmark datasets are synthetic.
- Generated documents contain related template variations.
- Real-world generalization remains unverified.
- Confidence calibration does not guarantee correctness.
- Unknown input detection remains heuristic.
- Backend integration and production monitoring are pending.
- Experimental results require verification.

### Reliability Roadmap

- Real-world dataset validation with explicit consent.
- Hybrid ML and LLM classification.
- Evidence-based structured information extraction.
- Grounded retrieval-augmented generation.
- Secure OAuth integrations.
- Persistent background processing and retries.
- Human approval for consequential agent actions.
- Model monitoring, feedback and versioning.
- Automated end-to-end and security testing.

## Day 6 - Advanced ML Evaluation and Reliability

### Concepts Learned

#### Unsupervised Learning
- Supervised vs unsupervised learning.
- K-Means and K-Means++.
- Centroids, inertia and WCSS.
- Elbow method and silhouette score.
- Hierarchical clustering and linkage methods.
- DBSCAN: core, border and noise points.
- Gaussian Mixture Models.
- Davies-Bouldin and Calinski-Harabasz scores.
- Adjusted Rand Index and Normalized Mutual Information.

#### Dimensionality Reduction
- Curse of dimensionality.
- Feature selection vs feature extraction.
- PCA, covariance, eigenvalues and eigenvectors.
- Explained variance ratio.
- SVD and Truncated SVD.
- Latent Semantic Analysis.
- t-SNE and UMAP.
- Dimensionality reduction inside ML pipelines.

#### Dataset Engineering
- Data-centric vs model-centric AI.
- Data quality and augmentation.
- Class imbalance and class weighting.
- Oversampling, undersampling, SMOTE and ADASYN.
- Hard negatives and ambiguous samples.
- Annotation guidelines.
- Dataset versioning.
- Group-aware splitting and leakage prevention.

#### Advanced Evaluation
- ROC curve and AUC.
- True Positive Rate and False Positive Rate.
- Sensitivity and specificity.
- Precision-Recall curve.
- One-vs-Rest and One-vs-One evaluation.
- Held-out benchmark evaluation.
- Model selection bias and error analysis.

#### Model Reliability
- Decision scores vs probabilities.
- Probability calibration.
- Platt Scaling.
- Isotonic Regression.
- Temperature Scaling.
- Reliability diagrams.
- Brier Score and Expected Calibration Error.
- Out-of-fold predictions.
- Confidence thresholds and margins.
- Model abstention.
- Coverage, selective accuracy and selective risk.
- Aleatoric and epistemic uncertainty.
- Out-of-distribution detection.
- Hybrid AI and model cascading.

### Practical Implementation

- Dataset V2 generation script.
- Automated dataset quality checks.
- PCA and Truncated SVD experiments.
- Clustering algorithm comparison.
- Group-aware classifier comparison.
- Calibrated classification pipeline.
- Confidence threshold selection.
- Held-out benchmark evaluation pipeline.
- Model serialization and metadata generation.
- Inference smoke tests.

### Key Takeaways

- More data does not necessarily mean better data.
- Related samples must remain in the same validation partition.
- ROC-AUC measures ranking ability, not accuracy.
- High confidence does not guarantee correctness.
- Reliable AI systems should abstain when uncertain.
- Synthetic evaluation cannot establish real-world reliability.
- Deployment requires security, monitoring and failure recovery.

### Next Milestone

Day 7 - ML Backend Integration

- Reusable inference service.
- Persistent classification metadata.
- Automatic document classification.
- Graceful failure handling.
- Model versioning.
- User feedback and category correction.
- Automated integration testing.

## Phase 5: ML Model Serving and Intelligent Classification

### Implemented Features

- Reusable ML inference service with startup model loading.
- Model artifact validation and version tracking.
- Automatic classification of ingested notes and documents.
- Confidence and margin-based prediction abstention.
- Persistent AI metadata in PostgreSQL.
- Alembic migration 0003 for classification metadata.
- Graceful degradation when the ML model is unavailable.
- Manual reclassification of existing information.
- Human-in-the-loop category correction.
- Filtering by effective category and classification status.
- Automatic reclassification after content modification.
- Content-hash-based stale prediction protection.
- User ownership enforcement for AI operations.

### New API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | /ml/health | Check ML service availability |
| POST | /notes/{note_id}/classify | Reclassify information |
| PATCH | /notes/{note_id}/category | Correct category |

### Classification Lifecycle

Pending -> Classified / Abstained / Failed

Original information is committed before ML processing,
allowing information ingestion to survive inference failures.

### Testing and Performance

- Backend regression testing.
- ML inference and artifact validation tests.
- Deterministic confidence and margin tests.
- Fault injection and failure-handling tests.
- Mocked API integration and authorization tests.
- Inference latency benchmarking using 600 predictions.
- Mean, median, p95 and p99 latency measurement.

### Current Limitations

- Training and evaluation datasets are synthetic.
- Real-world model validation is pending.
- Inference is currently synchronous.
- Automatic background retries are not implemented.
- User corrections are not yet used for retraining.
- Production load and database integration testing are pending.

Application version: 0.5.0
## Phase 6: Deep Learning Experimentation

MEMORA includes an experimental PyTorch-based
neural network for information classification.

### Features

- Group-aware training and validation splitting
- TF-IDF feature representation
- Multilayer Perceptron architecture
- ReLU activation and dropout regularization
- Cross-entropy loss
- AdamW optimization
- Mini-batch training
- Early stopping and checkpoint restoration
- Independent benchmark evaluation
- Learning curve visualization
- Classical ML versus deep learning comparison
- Model serialization and reload verification

### Experimental Limitations

- Current datasets are synthetic.
- Real-world generalization remains unverified.
- Neural network confidence is not calibrated.
- Classical ML and neural network training
  conditions are not identical.

The existing calibrated classical ML classifier
remains the default backend model.

### Next Phase

Develop an authentic, anonymized and validated
dataset before final model selection.
## Phase 7 — Generative AI and Real-World Data Preparation

### Authentic Dataset Preparation

- Acquired the Berkeley Annotated Enron email dataset.
- Analysed 1,702 annotated email messages.
- Examined 53 original annotation categories.
- Analysed class distribution, missing values,
  document lengths and duplicate records.
- Developed a preprocessing pipeline for:
  - Email parsing
  - Text normalization
  - Quoted-text removal
  - PII redaction
  - Exact duplicate detection
  - Near-duplicate detection
  - Group-aware dataset preparation
  - Weak supervision
  - Human annotation

### Generative AI Integration

- Integrated Google Gemini using the official Python SDK.
- Configured environment-based API authentication.
- Successfully performed cloud-based LLM inference.
- Implemented prompt engineering for information extraction.
- Developed structured JSON generation using JSON Schema.
- Implemented Pydantic-based response validation.
- Developed a reusable LLM extraction service.

### Intelligent Information Extraction

The extraction service supports:

- Document summarization
- Information categorization
- Task extraction
- Deadline extraction
- Event detection
- Named entity extraction
- Relative date interpretation
- Uncertainty reporting
- Source evidence verification

### Reliability and Privacy

- External processing disabled by default.
- Environment-based credential management.
- Request timeout configuration.
- Retry mechanism with exponential backoff.
- API error classification.
- Graceful failure handling.
- Prompt injection mitigation.
- Evidence-based extraction filtering.
- Token consumption and latency monitoring.

### Initial LLM Inference Results

| Metric | Result |
|---|---|
| Model | Gemini 3.5 Flash-Lite |
| Inference latency | 5.949 seconds |
| Input tokens | 192 |
| Output tokens | 177 |
| Total tokens | 369 |
| Approximate output throughput | 29.75 tokens/second |

### Current Limitations

- Authentic dataset privacy and usage review is pending.
- Human-verified dataset labels are pending.
- Authentic dataset retraining is pending.
- Structured extraction accuracy requires formal evaluation.
- Evidence matching does not guarantee semantic correctness.
- External API availability and quotas may vary.
- LLM extraction is not yet integrated into ingestion endpoints.
- Extracted tasks and events are not yet persisted or executed.

## Phase 8 — Semantic Memory and Vector Retrieval

MEMORA introduces persistent semantic memory using
Gemini embeddings and PostgreSQL with pgvector.

### Features

- 768-dimensional Gemini embeddings
- Boundary-aware document chunking with overlap
- Persistent vector storage
- Batched embedding generation
- Cosine similarity search
- User-isolated semantic retrieval
- Source-based metadata filtering
- Stale embedding detection
- Idempotent document indexing
- Atomic embedding persistence
- Cascade deletion
- Explicit external processing authorization

### New API Endpoints

- POST /notes/{note_id}/memory
- GET /notes/{note_id}/memory
- DELETE /notes/{note_id}/memory
- POST /search/semantic

### Retrieval Evaluation

The initial Gemini embedding experiment achieved:

- Top-1 Accuracy: 100%
- Recall@3: 100%
- MRR@3: 1.0

These results were measured on ten controlled synthetic
queries and do not establish real-world retrieval quality.

The chunking service passed its validation experiment.

Database persistence, retrieval integration and API
verification are tracked separately.

### Current Limitations

- Character-based rather than token-aware chunking
- Experimental similarity threshold
- Exact vector search without ANN indexing
- Manual document indexing
- Synchronous external API requests
- Independent retrieval benchmark pending
- Automatic re-indexing and RAG pending

## Phase 9 — Advanced Retrieval-Augmented Generation

MEMORA introduces conversational question answering
over stored personal information using a modular
Retrieval-Augmented Generation pipeline.

### Features

- Semantic retrieval using Gemini embeddings
- Lexical retrieval using BM25
- Hybrid search using Reciprocal Rank Fusion
- Local cross-encoder reranking
- Conversational query rewriting
- Context budgeting and duplicate removal
- Document diversity control
- Structured LLM generation
- Source citations and citation validation
- Insufficient-context abstention
- Explicit external processing authorization
- Token consumption and latency tracking
- Graceful reranking fallback

### Technology

- Google Gemini
- PostgreSQL and pgvector
- rank-bm25
- Sentence Transformers
- MiniLM cross-encoder
- FastAPI and Pydantic

### API

POST /rag/ask

Supports:

- Semantic and hybrid retrieval modes
- Optional reranking
- Conversation history
- Metadata filtering
- Configurable retrieval parameters
- Answers with supporting sources

### Evaluation

- Automated context construction tests
- Citation validation tests
- Privacy authorization tests
- Reciprocal Rank Fusion tests
- Query rewriting tests
- Functional RAG evaluation

### Current Limitations

- Conversation history is client-managed
- BM25 index is rebuilt per request
- Context budget is character-based
- Retrieval thresholds require calibration
- Citation validity does not guarantee faithfulness
- Prompt injection resistance is not guaranteed
- Independent real-world evaluation is pending
- External API availability and quotas apply