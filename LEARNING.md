
# MEMORA — Engineering Learning Journal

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
# Day 9 — Data-Centric AI and Generative AI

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

# Day 10 — Embeddings and Semantic Memory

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

# Day 11 — Retrieval-Augmented Generation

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

# Day 12 — Advanced RAG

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

Gmail, Outlook and Calendar integration.