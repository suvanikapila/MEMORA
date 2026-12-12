
# MEMORA — Engineering Learning Handbook

**Snapshot: 12 December 2026 | Day 15, Module 2**

This handbook preserves the chronological learning record. Earlier limitations and next milestones describe their historical stage, not current project status. See README.md for the current implementation. Concepts studied are not necessarily features implemented.

## Contents

- Days 1–3: Backend, database, security and ETL
- Days 4–8: NLP, ML, evaluation, serving and deep learning
- Days 9–12: Data-centric AI, LLMs, embeddings and RAG
- Days 13–15: OAuth, synchronization, companion and agent orchestration
- Technical reference: formulas, design decisions and interview revision


## Day 1 — 2 December 2026

### Objective

Set up the development environment and implement
the initial backend foundation.

### Concepts Covered

#### Development Environment
- IDE and terminal
- LLMs and AI agents
- Python interpreter
- PATH environment variable
- Node.js and npm
- Package managers

#### Version Control
- Git and GitHub
- Local repositories
- Branches
- Staging area
- Commits
- Git configuration

#### Python Engineering
- Virtual environments
- Dependencies
- Dependency conflicts
- Python modules and packages
- __init__.py
- requirements.txt
- Reproducibility

#### Backend Engineering
- Client-server architecture
- APIs and REST
- HTTP and HTTPS
- HTTP methods
- CRUD operations
- HTTP status codes
- API endpoints
- Routing and decorators
- JSON
- Serialization and deserialization
- FastAPI
- Uvicorn and ASGI
- Localhost and ports
- Swagger UI and OpenAPI

#### Security
- .gitignore
- Protecting API keys and credentials
- Keeping private data out of Git

### Practical Work Completed

- Configured the development environment
- Initialized the Git repository
- Created the project directory structure
- Created and activated a virtual environment
- Installed FastAPI and Uvicorn
- Created the first backend application
- Implemented home and health endpoints
- Started the local backend server

### Errors Encountered

Error:
Attribute "app" not found in module
"backend.app.main".

Debugging approach:
- Inspected the Python source file
- Verified the application object
- Tested the Python import independently
- Restarted Uvicorn without auto-reload

### Concepts to Revise

- HTTP status codes
- Python decorators
- API routing
- JSON boolean and null values
- Serialization and deserialization

### Key Takeaway

FastAPI defines the application and its request
handling logic, while Uvicorn runs the application
and handles network communication.

## Day 2 - Backend and Database Engineering
Date: December 2-3, 2026

### Python Concepts
- Type hints and runtime validation
- Custom exceptions
- Exception chaining
- Try, except and finally
- Generators and yield
- Dictionary unpacking
- Context managers
- Datetime and UTC timestamps
- SHA-256 hashing

### Software Engineering
- Modular architecture
- Separation of concerns
- Single Responsibility Principle
- DRY principle
- Dependency injection
- Refactoring
- Serialization

### REST API Concepts
- CRUD operations
- POST, GET, PUT, PATCH and DELETE
- Request and response models
- Path and query parameters
- HTTP status codes
- Idempotency
- Duplicate detection

### Database Concepts
- Relational and non-relational databases
- PostgreSQL and vector databases
- Primary and foreign keys
- Database constraints
- Normalization
- ACID properties
- Transactions
- Commit and rollback
- Database indexing
- Connection pooling
- ORM and database drivers
- Database migrations
- Row Level Security

### SQLAlchemy Concepts
- DeclarativeBase
- ORM models
- Mapped columns
- Engine and session factory
- Session lifecycle
- Object change tracking
- Flush and commit
- Query construction
- IntegrityError handling

### Practical Implementation
- Created Supabase PostgreSQL database
- Configured secure environment variables
- Established database connectivity
- Created information table
- Implemented session management
- Migrated all six endpoints to PostgreSQL
- Implemented database-level duplicate detection
- Removed temporary dictionary storage
- Completed manual integration testing

### Current Limitations
- No user authentication
- Single-user prototype
- No automated testing
- No concurrent update protection
- No semantic search
- No external information integrations

### Milestone
MEMORA now supports persistent information storage,
retrieval, filtering, updating and deletion through
a modular REST API.

## Day 3 — Backend Reliability, Security and ETL

Date: 5 December 2026

### Concepts Learned

- Unit testing and integration testing
- Pytest fixtures and mocking
- Dependency overrides
- Application logging and log rotation
- Authentication vs authorization
- Password hashing and salting
- Argon2
- JSON Web Tokens
- JWT signature and expiration validation
- Bearer token authentication
- User-level data isolation
- Database schema migrations
- Alembic revision management
- Foreign keys and cascade deletion
- Composite unique constraints
- Circular imports and debugging
- ETL pipelines
- Binary file handling
- Multipart form data
- UTF-8 encoding and decoding
- Unicode normalization
- Regular expressions
- PDF text extraction vs OCR

### Practical Achievements

- Implemented user authentication.
- Migrated the database to support user ownership.
- Protected information endpoints.
- Implemented PDF and TXT ingestion.
- Created 75 automated tests.
- Completed manual integration testing.

### Important Lessons

Database migrations and ORM models must remain synchronized.

Authentication identifies the user, while authorization
determines what that user is allowed to access.

Mocked tests cannot replace real database integration tests.

Stored text should preserve semantic meaning.
Model-specific preprocessing should be performed separately.

### Next Milestone

Natural Language Processing and Machine Learning.
## Day 4 — Machine Learning and NLP Foundations

### Concepts Learned
- Supervised and multiclass classification
- Dataset preparation and exploratory data analysis
- Class balance and shortcut learning
- Stratified train-test splitting
- Data leakage and reproducibility
- Tokenization and n-grams
- Bag of Words and TF-IDF
- Sparse matrices and L2 normalization
- Bayes theorem and Laplace smoothing
- Logistic Regression, sigmoid and softmax
- Cross-entropy loss and gradient descent
- L1 and L2 regularization
- Scikit-learn pipelines
- Cross-validation and baseline models
- Accuracy, precision, recall and F1-score
- Confusion matrix and error analysis

### Practical Achievements
- Created a labelled classification dataset
- Implemented text vectorization
- Compared five ML configurations
- Selected the best model using macro-F1
- Prepared evaluation and interpretability scripts

### Key Observations
- TF-IDF improved Logistic Regression performance.
- Naive Bayes performed competitively.
- Unknown words can produce meaningless predictions.
- Correct predictions do not guarantee high confidence.
- Small datasets can produce unstable evaluation results.
## Day 5 - Advanced Machine Learning and Model Optimization

### Learning Objectives

- Understand major classical machine learning algorithms.
- Understand model complexity and generalization.
- Learn hyperparameter optimization techniques.
- Compare classification algorithms experimentally.
- Save trained models for future backend integration.

### Concepts Covered

#### Regression

- Linear Regression
- Ordinary Least Squares
- Gradient Descent
- Polynomial Regression
- MAE, MSE, RMSE and R-squared
- Bias-variance trade-off
- Underfitting and overfitting
- Ridge Regression (L2 regularization)
- Lasso Regression (L1 regularization)
- Elastic Net (L1 + L2 regularization)

#### Support Vector Machines

- Hyperplanes and decision boundaries
- Support vectors
- Maximum margin classification
- Hard margin and soft margin
- Slack variables
- Hinge loss and squared hinge loss
- Regularization parameter C
- Kernel trick
- Linear, Polynomial, RBF and Sigmoid kernels
- Gamma parameter
- One-vs-Rest and One-vs-One classification

#### Decision Trees

- Root, internal and leaf nodes
- Entropy
- Information Gain
- Gini Impurity
- ID3, C4.5 and CART
- Pre-pruning and post-pruning
- Cost-complexity pruning

#### Ensemble Learning

- Bootstrap sampling
- Bagging
- Random Forest
- Out-of-Bag evaluation
- Boosting
- AdaBoost
- Gradient Boosting
- XGBoost
- LightGBM
- CatBoost
- Stacking and meta-learners
- Feature importance and interpretability

#### K-Nearest Neighbours

- Lazy learning and eager learning
- Parametric and non-parametric learning
- Euclidean distance
- Manhattan distance
- Minkowski distance
- Chebyshev distance
- Hamming distance
- Cosine similarity and cosine distance
- Dot product
- Feature scaling
- Weighted KNN
- Curse of dimensionality
- Nearest-neighbour search
- KD-Tree, Ball Tree, ANN, HNSW and IVFFlat

#### Hyperparameter Optimization

- Parameters vs hyperparameters
- GridSearchCV
- RandomizedSearchCV
- Bayesian optimization
- Exploration vs exploitation
- Successive Halving
- Learning curves
- Validation curves
- Nested cross-validation
- Pipeline hyperparameter optimization
- Multiple evaluation metrics

#### Model Engineering

- Generalization gap
- Model serialization
- Joblib
- Model metadata
- Model traceability
- Out-of-vocabulary detection
- Model abstention
- Independent model evaluation

### Practical Implementation

Created the following experiments:

- `ml/experiments/regression_experiment.py`
- `ml/experiments/advanced_model_comparison.py`

Implemented:

- Comparison of seven regression configurations.
- Comparison of nine classification algorithms.
- Stratified 4-fold cross-validation.
- Hyperparameter optimization of the top three classifiers.
- Automated model selection using Macro-F1.
- Generalization gap analysis.
- Automated CSV and visualization reports.
- Serialization of the selected ML pipeline.
- Model metadata generation.

### Regression Experiment Results

| Model | Train R2 | Test R2 |
|---|---:|---:|
| Linear Regression | 0.2571 | 0.5354 |
| Polynomial Degree 2 | 0.8268 | 0.8651 |
| Polynomial Degree 5 | 0.8339 | 0.8731 |
| Polynomial Degree 15 | 0.8591 | 0.8370 |
| Ridge | 0.8343 | 0.8748 |
| Lasso | 0.8257 | 0.8750 |
| Elastic Net | 0.8203 | 0.8800 |

Elastic Net achieved the highest test R2 on the experimental
split, while Lasso achieved the lowest MAE.

### Classification Experiment Results

- Previous best model: Logistic Regression
- Previous best CV Macro-F1: 68.87%
- New development candidate: Linear SVM
- Tuned CV Macro-F1: 72.55%
- Tuned CV Accuracy: 73.96%
- Overall improvement: 3.68 percentage points
- Hyperparameter configurations evaluated: 48
- Total model fits: 231
- Experiment runtime: 15.12 seconds

### Key Learnings

- Increasing model complexity does not always improve performance.
- Regularization can improve generalization.
- Perfect training accuracy can indicate overfitting.
- Linear classifiers are effective for sparse text features.
- More features do not necessarily improve classification.
- Hyperparameters must be optimized using validation data.
- Preprocessing should be performed inside ML pipelines.
- Cosine similarity is important for text retrieval and RAG.
- Dataset quality is as important as algorithm selection.
- Model serialization avoids unnecessary retraining during inference.
- Unknown vocabulary can lead to meaningless predictions.
- Development CV scores are not independent test scores.

### Pending Improvements

- Expand and diversify the classification dataset.
- Study unsupervised learning and dimensionality reduction.
- Perform independent model evaluation.
- Implement model abstention and uncertainty handling.
- Integrate the trained classifier with FastAPI.

### Day 5 Outcome

Completed advanced classical machine learning experimentation,
hyperparameter optimization and development candidate selection.

MEMORA now has a serialized classification pipeline that can
be evaluated further and integrated into the backend.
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

### Historical next milestone

Day 7 - ML Backend Integration

- Reusable inference service.
- Persistent classification metadata.
- Automatic document classification.
- Graceful failure handling.
- Model versioning.
- User feedback and category correction.
- Automated integration testing.


## Day 7: ML Model Serving and Backend Integration

### Concepts Learned

| Concept | Understanding |
|---------|---------------|
| Training | Learning model parameters from data |
| Inference | Using a trained model for predictions |
| Model Serving | Making inference available to applications |
| Serialization | Saving and restoring trained models |
| Model Versioning | Tracking deployed model versions |
| Model Lifecycle | Loading, validating and serving models |
| Defensive Programming | Validating inputs and dependencies |
| Graceful Degradation | Maintaining functionality during failures |
| Fault Isolation | Preventing one component failure from affecting others |
| Transaction Boundaries | Separating independent database operations |
| Abstention | Rejecting unreliable predictions |
| Human-in-the-loop | Allowing users to correct AI decisions |
| Stale Predictions | Predictions based on outdated information |
| Regression Testing | Checking existing functionality after changes |
| Parameterized Testing | Testing multiple inputs with reusable logic |
| Deterministic Testing | Testing behaviour with controlled inputs |
| Fault Injection | Simulating failures to verify reliability |
| Observability | Monitoring system behaviour and performance |
| Cold Start | Initial model loading and initialization |
| Warm Inference | Prediction using an already loaded model |
| Tail Latency | Latency of the slowest portion of requests |

### Practical Implementation

- Integrated a calibrated scikit-learn classifier with FastAPI.
- Implemented a reusable ML inference service.
- Extended PostgreSQL schema with ten AI metadata columns.
- Applied Alembic migration 0003.
- Integrated automatic classification into ingestion.
- Implemented category correction and manual reclassification.
- Added ML service health monitoring.
- Created automated ML service and integration tests.
- Implemented inference performance benchmarking.

### Key Engineering Decisions

1. Load the model once per server process.
2. Store original information before performing inference.
3. Preserve model predictions separately from user corrections.
4. Abstain instead of forcing unreliable classifications.
5. Reclassify information when its textual content changes.
6. Avoid logging private user information.
7. Keep model training separate from production inference.

### Key Learning Outcome

Understood how to transform an offline machine learning
experiment into a persistent, API-driven ML application
with uncertainty handling, user feedback, testing and
performance monitoring.
## Day 8 — Deep Learning and Generative AI

### Concepts Covered

| Topic | Concepts |
|---|---|
| Neural Networks | Perceptron, ANN, MLP |
| Forward Propagation | Weights, biases, logits |
| Backpropagation | Chain rule, gradients |
| Activation Functions | ReLU, Sigmoid, Tanh, GELU, Softmax |
| Loss Functions | MSE, MAE, BCE, Cross-Entropy |
| Optimizers | SGD, Momentum, RMSProp, Adam, AdamW |
| Regularization | Dropout, L1, L2, Early Stopping |
| Normalization | BatchNorm, LayerNorm, RMSNorm |
| Sequential Models | RNN, LSTM, GRU |
| Attention | Query, Key, Value, Self-Attention |
| Transformers | Multi-Head Attention, Positional Encoding |
| Language Models | BERT, GPT, T5 |
| LLM Training | Pretraining, SFT, RLHF, DPO |
| LLM Inference | Temperature, Top-k, Top-p |
| Tokenization | BPE, WordPiece, Unigram |
| Prompt Engineering | Zero-shot, Few-shot, Structured Prompts |
| Model Adaptation | Transfer Learning, PEFT, LoRA, QLoRA |
| Model Compression | Quantization, Pruning, Distillation |
| PyTorch | Tensors, DataLoader, nn.Module, Autograd |
| Evaluation | Learning Curves, Macro-F1, Checkpoints |

### Practical Implementation

- Implemented a CPU-compatible PyTorch MLP.
- Developed custom training and evaluation loops.
- Implemented dropout and early stopping.
- Generated evaluation reports and visualizations.
- Compared neural and classical classification approaches.

### Key Engineering Decisions

- Deep learning does not automatically outperform
  classical machine learning.
- Reliable data is essential for generalization.
- Synthetic evaluation is insufficient to establish
  real-world reliability.
- Large language models will be accessed through
  pretrained APIs instead of training from scratch.
- Final model selection requires authentic evaluation.
## Day 9 — Data-Centric AI and Generative AI

## Concepts Learned

| Concept | Understanding |
|---|---|
| Data-centric AI | Improving AI through better data quality |
| Dataset provenance | Tracking the origin of training data |
| PII redaction | Removing personally identifiable information |
| Exact deduplication | Detecting identical records using hashing |
| Near deduplication | Detecting similar records using text similarity |
| Weak supervision | Generating preliminary labels using rules |
| Human annotation | Assigning manually verified labels |
| Active learning | Prioritizing informative samples for annotation |
| Pseudo-labelling | Using model predictions as preliminary labels |
| Cohen's Kappa | Measuring agreement between annotators |
| LLM API | Accessing remotely hosted language models |
| SDK | Software development kit for API interaction |
| Prompt engineering | Designing instructions for language models |
| Zero-shot prompting | Performing tasks without examples |
| Few-shot prompting | Performing tasks using supplied examples |
| Structured generation | Producing machine-readable model responses |
| JSON Schema | Defining expected output structure |
| Pydantic | Validating generated data |
| Hallucination | Generating unsupported information |
| Grounding | Connecting generated information to source evidence |
| Prompt injection | Untrusted input attempting to alter instructions |
| Exponential backoff | Increasing waiting time between retries |
| Graceful degradation | Maintaining functionality during failures |
| Token consumption | Measuring LLM input and output usage |
| LLMOps | Operating and monitoring LLM-powered systems |
| Hybrid AI | Combining classical ML and generative AI |

## Practical Implementation

- Acquired and analysed the annotated Enron dataset.
- Developed an authentic email preprocessing pipeline.
- Prepared a human annotation workflow.
- Integrated the Gemini API.
- Successfully executed the first LLM inference.
- Developed structured information extraction schemas.
- Implemented a reusable LLM service.
- Implemented evidence verification and privacy controls.
- Prepared synthetic extraction evaluation scenarios.

## Engineering Challenges Encountered

### HTTP 503 — Service Unavailable

Gemini models experienced temporary high demand.

Learned the importance of:

- Retry mechanisms
- Model alternatives
- Request timeouts
- Graceful degradation
- External dependency management

### HTTP 400 — Schema Compatibility

The response_schema interface rejected the
additionalProperties constraint generated by Pydantic.

Changed the generation configuration to use
response_json_schema while retaining strict local validation.

### Unstructured LLM Output

Natural language responses were unsuitable for
reliable backend processing.

Developed a structured JSON extraction pipeline
with Pydantic validation.

## Engineering Decisions

- Retain classical ML for lightweight classification.
- Use generative AI for complex information extraction.
- Keep authentic private data out of external APIs.
- Require explicit authorization for external processing.
- Preserve source evidence for extracted information.
- Never execute actions directly from unverified LLM output.
- Separate model inference from business logic.

## Pending Verification

- Authentic dataset preprocessing results.
- Human annotation and privacy review.
- Formal structured extraction accuracy evaluation.
- Automated hallucination and prompt injection tests.
- Persistent storage of extracted information.

## Day 9 Outcome

Developed the foundation of a hybrid AI system
combining classical machine learning, deep learning
and generative AI.

## Day 10 — Embeddings and Semantic Memory

## Concepts Covered

- Sparse and dense representations
- Embedding matrices
- Word2Vec: CBOW and Skip-gram
- Negative sampling
- GloVe and FastText
- Contextual embeddings
- Sentence Transformers
- Contrastive learning
- Triplet loss and InfoNCE
- Bi-encoders and cross-encoders
- Cosine similarity
- Euclidean and Manhattan distance
- Dot product and vector normalization
- Gemini embedding models
- Vector databases and pgvector
- Exact and approximate nearest-neighbour search
- HNSW and IVFFlat
- Document chunking and overlap
- Persistent semantic memory
- Atomic transactions and row-level locking
- Idempotency and stale memory detection
- Semantic search and metadata filtering
- BM25 and hybrid retrieval fundamentals
- Precision@K, Recall@K, MRR, MAP and NDCG
- Retrieval threshold calibration

## Practical Implementation

- Word embedding experiments
- Sentence embedding experiments
- Vector similarity experiments
- Gemini embedding service
- Chunking service
- Alembic migration 0004
- SQLAlchemy vector model
- Persistent memory service
- Semantic search service
- Retrieval evaluation experiment
- Semantic memory API router

## Verified Results

Gemini retrieval experiment:

- Top-1 Accuracy: 1.0
- Recall@3: 1.0
- MRR@3: 1.0
- Document batch latency: 2066.895 ms
- Query batch latency: 1207.776 ms

Chunking experiment:

- Original document: 4936 characters
- Generated chunks: 5
- Non-whitespace content coverage: 100%
- All chunking tests passed

## Pending Verification

- Persistent memory integration tests
- Database retrieval metrics
- API integration tests
- Independent retrieval evaluation
- Production similarity threshold calibration

## Next Milestone

Retrieval-Augmented Generation (RAG)

## Day 11 — Retrieval-Augmented Generation

## Concepts Covered

- RAG fundamentals and architecture
- RAG vs fine-tuning
- Naive, advanced and agentic RAG
- Context windows and token budgets
- Context construction
- Grounded generation
- Prompt engineering
- Structured LLM outputs
- Source attribution
- Citation validation
- Hallucination mitigation
- Prompt injection
- Abstention mechanisms

## Implementation

- RAG schemas
- Context construction service
- Gemini RAG generation service
- Citation validation
- RAG API integration
- Token and latency monitoring

## Day 12 — Advanced RAG

## Concepts Covered

- Lexical retrieval
- BM25 ranking
- Hybrid search
- Reciprocal Rank Fusion
- Bi-encoders vs cross-encoders
- Cross-encoder reranking
- Conversational RAG
- Query rewriting
- Retrieval relevance
- Context precision and recall
- Faithfulness
- Answer correctness
- RAG evaluation frameworks

## Implementation

- BM25 lexical search service
- Hybrid retrieval service
- Local MiniLM reranking service
- Conversational query rewriting
- Advanced RAG endpoint
- Automated RAG tests

## Verification

- Record actual automated test results
- Record functional evaluation outcomes
- Independent real-world benchmark pending
- Faithfulness evaluation pending

## Next Milestone

Google Gmail, Calendar and Tasks integration (Outlook deferred because of authorization constraints).

## Day 13 — OAuth and Google integrations

### Theory and implementation

OAuth 2.0 delegates scoped access without giving MEMORA the Google password. The authorization code flow redirects to Google, receives a short-lived code and exchanges it for tokens. State protects against request forgery; PKCE binds the code to a verifier using a SHA-256 challenge. Access tokens authorize API calls; refresh tokens obtain replacement access tokens. OAuth is not itself the same as authentication; MEMORA maintains its own JWT login.

Implemented Google web OAuth client, Gmail read-only, Calendar read/write scopes and Tasks access. `connected_account.py` stores encrypted tokens and account metadata; `oauth_state.py` stores hashed state, encrypted verifier and expiry. Migration 0005 adds these entities. Fernet provides authenticated encryption at rest for tokens; its key must remain separate from the database. The service consumes state once, validates scopes, refreshes expiring tokens and handles invalid grants. HTTPX fetches Gmail messages, upcoming calendar events and incomplete tasks. Gmail MIME parsing prefers plain text; HTML fallback is limited. Calendar times carry offsets; Google Tasks due dates are date-only.

**Design lesson:** OAuth consent is not permission to transmit personal data to an LLM. These are separate authorization boundaries. Testing-mode refresh tokens may expire; disconnect/reconnect and concurrency need careful handling. Outlook was deferred after university-account authorization failure; do not claim Microsoft integration.

## Day 14 — Persistent synchronization, scheduling and desktop capture

### Synchronization and identity

A content hash identifies exact normalized content, whereas an external identity identifies the same remote object across edits. Use `(user_id, provider, account, source, external_id)` for upserts; task identity includes list ID and task ID. Migration 0006 adds external metadata and the task source. The service normalizes external records, locks the account/record, inserts or updates, preserves user corrections, resets stale classification and reports counts. Repeat sync observed five unchanged records and zero failures.

Idempotency means repeating an operation has the same intended effect. Upsert is useful for sync, but remote POST creation is not automatically idempotent. An HTTP timeout can occur after a provider has already created an object; blindly retrying can duplicate it. Reconciliation compares remote and local state. Selected deletes and task completions are reconciled immediately; create/update are normally picked up later. Remote success and local failure cannot be rolled back as a single database transaction.

### Scheduling and concurrency

APScheduler BackgroundScheduler runs interval jobs in the backend process. `max_instances=1`, coalescing and misfire handling reduce overlap; a process-local lock coordinates manual sync and direct Google actions. Each job uses its own database session. Environment allowlists restrict scheduled users. Successful automatic sync was observed on 12 December. This is not a durable distributed scheduler: multiple workers would require distributed locking, persistent jobs and recovery. A reminder engine is still pending.

### Windows companion

Watchdog observes create/modify/move events in a selected inbox directory. A queue decouples callbacks from upload processing. The processor validates file type, size and path, waits for stable size/mtime, computes SHA-256 and uploads through an authenticated HTTPX client. The server remains the authority for duplicate detection. Plyer notifications and pystray controls provide local feedback; threading events coordinate pause and stop. Credentials are entered interactively and the JWT is kept in memory.

Startup notification was observed. Full tray and document regression remains pending. The companion must remain running; it has no durable queue, automatic startup or persistent retry ledger. Pause may drop events, in-flight uploads may finish, and expired JWTs require login. File stability checks reduce but do not eliminate races. Only authorized folder monitoring is in scope.

## Day 15 — Agentic AI (Modules 1–2)

### Concepts

An LLM generates or classifies language; an agent coordinates state, decisions and tools to accomplish a goal. A workflow is an explicit graph of steps. LangGraph provides StateGraph, nodes, edges, conditional routing, START/END and optional checkpointing. A state schema defines information shared between nodes; a node returns updates, and conditional edges determine the next step. A compiled graph can be invoked with initial state.

### Implementation

- `agents/state.py`: typed state with authenticated user ID, message, consent, intent, selected tool, approval flags, status and response.
- `schemas/agent.py`: validated request, classification and response schemas.
- `agents/intent_router.py`: Gemini structured intent classification, brief rationale, consent gate and failure handling.
- `agents/graph.py`: classification node, conditional routes, information/action/clarification nodes and compiled `memora_graph`.
- `api/agent.py`: authenticated POST `/agent/chat`, initial state construction and response mapping.

Information routes select RAG, extraction or general response. Action routes select Google Calendar, Google Tasks or reminder service and mark approval required. Unsupported or ambiguous requests receive clarification; no-consent requests stop before external inference. No actual tool is invoked by these nodes yet. The rationale is a short classification explanation, not a guarantee of correct reasoning.

### Verification and debugging

Five manual scenarios reported passed: calendar action, memory recall, task action, ambiguous request and denied external consent. An import error showed Python could locate `api/agent.py` but could not import `router`; ensure the router is defined and saved. The file `agents/graph.py` exports the variable `memora_graph`; a separate `memora_graph.py` is unnecessary. Verify imports independently and inspect `app.openapi()['paths']` before restarting Uvicorn. The Gemini client is initialized using `rag_service.initialize()` and `rag_service.client`, not an assumed `get_client()` method.

### Next modules

Actual tool execution, structured action planning, human approval, persistent checkpointing and agent evaluation. Approval flags alone are not an approval mechanism. A future approval record should bind the authenticated user to the exact validated action, expire appropriately and prevent replay.

## Technical reference — mathematical foundations

| Concept | Formula / interpretation |
|---|---|
| TF-IDF | tf(t,d) × idf(t); smoothed sklearn IDF = ln((1+n)/(1+df))+1 |
| Naive Bayes | P(c given x) proportional to P(c) times product of conditional feature probabilities; multinomial model uses token counts |
| Logistic regression | sigmoid(z)=1/(1+exp(-z)); multiclass softmax normalizes exp(logits) |
| Cross-entropy | -sum(y_i log(p_i)); penalizes low probability on the true class |
| SVM | minimize 0.5||w||² + C sum(max(0,1-y_i(w·x_i+b))) for linear soft-margin hinge formulation |
| Entropy / Gini | -sum(p log2 p) / 1-sum(p²); splitting reduces weighted impurity |
| Regression | MAE=mean(abs(y-yhat)); MSE=mean((y-yhat)²); RMSE=sqrt(MSE); R²=1-SSE/SST |
| Regularization | Ridge adds L2 squared norm; Lasso adds L1 norm; Elastic Net combines both |
| Precision / Recall | TP/(TP+FP) and TP/(TP+FN) |
| F1 / Macro-F1 | 2PR/(P+R); macro averages per-class F1 equally |
| Calibration | Brier score compares probabilities with one-hot outcomes; ECE sums bin-weighted absolute confidence/accuracy gaps |
| Selective risk | Errors among accepted predictions / accepted predictions; coverage = accepted / all |
| K-Means | Minimize sum of squared distances to assigned centroids |
| Silhouette | (b-a)/max(a,b), where a is within-cluster and b nearest other-cluster mean distance |
| PCA / SVD | PCA maximizes projected variance; SVD factors X=UΣVᵀ; TruncatedSVD works directly with sparse features |
| Attention | softmax(QKᵀ/sqrt(d_k))V |
| Cosine similarity | (a·b)/(||a|| ||b||); equals dot product for unit vectors |
| BM25 | sum of IDF × f(k1+1)/(f+k1(1-b+b·dl/avgdl)); balances frequency and length |
| RRF | sum over rankings of 1/(k+rank); MEMORA uses k=60 |
| Recall@K | relevant retrieved in top K / total relevant |
| MRR@K | mean reciprocal rank of first relevant result, zero if none in top K |
| NDCG@K | DCG divided by ideal DCG; DCG=sum((2^rel-1)/log2(rank+1)) |

### Engineering decisions and interview revision

**Why PostgreSQL instead of only a vector database?** Relational constraints and transactions manage identity, ownership, timestamps and external actions; pgvector adds semantic retrieval in the same store. Embeddings are not a substitute for exact structured facts.

**Why group-aware validation?** Template-related documents can leak across random splits, exaggerating generalization. Fit preprocessing and calibration within the appropriate training folds; reserve independent data for final evaluation.

**Why retain classical ML?** Sparse linear models are lightweight, interpretable and CPU-friendly. Deep learning is an experiment, not automatically an improvement. Calibration and abstention help manage uncertainty but do not guarantee correctness.

**Why RAG rather than fine-tuning for personal memory?** Retrieval supplies changing private facts at inference time; fine-tuning changes weights and does not reliably maintain current factual records. Hybrid retrieval combines exact terms and semantic similarity; cross-encoders score query-document pairs more deeply but cost more computation.

**Why separate planning from execution?** Generated text is untrusted. Validate structured parameters, resolve dates/timezones, check ownership and obtain approval before external writes. Use idempotency and audit records to handle retries and partial failures.

**How do you test this system?** Unit tests cover normalization, hashing, schemas and routing; mocked integration tests cover API contracts and failures; real database/provider tests verify persistence and authorization. ML needs independent benchmark and calibration metrics; RAG needs relevance, faithfulness and answer correctness; agents need intent accuracy, tool selection, approval bypass and side-effect tests.

**What is the main limitation today?** The components are implemented at different verification levels. Synthetic evaluation does not establish real-world accuracy, agent routing is not tool execution, and scheduled synchronization is not proactive reminders. Production security, durable automation, frontend and deployment remain unfinished.
