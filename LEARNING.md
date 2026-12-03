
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
