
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