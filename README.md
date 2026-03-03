# E-Commerce FastAPI Backend

A production-ready scalable e-commerce backend built with Clean Architecture, FastAPI, SQLAlchemy 2.0 (async), Redis, and Celery.

## Features

- **Clean Architecture**: Separated models, schemas, repositories, and services.
- **Async DB via SQLAlchemy 2.0**: High-performance PostgreSQL interface.
- **Authentication**: JWT-based authentication with Bcrypt hashing.
- **Cart System**: High-speed ephemeral cart via Redis.
- **Background Tasks**: Celery workers for sending confirmation emails.
- **Payments**: Stripe Checkout session creation and Webhook verification.
- **Security**: Rate limiting, CORS, dependency injection.

## Project Architecture & Flow

```mermaid
graph TD;
    API_Request-->Router
    Router-->Dependencies
    Dependencies-->AuthService/Redis
    Router-->Services
    Services-->Repositories
    Repositories-->Database/PostgreSQL
    Services-->CeleryWorker
```

## How to Run locally using Docker

1. **Clone the repository.**
2. **Rename environment file**
   ```bash
   cp .env.example .env
   ```
3. **Run with Docker Compose**
   ```bash
   docker-compose up -d --build
   ```
4. **Initialize Migrations inside DB container (first run only)**
   ```bash
   docker-compose exec api alembic revision --autogenerate -m "init"
   docker-compose exec api alembic upgrade head
   ```
5. **Seed Initial Super Admin User**
   ```bash
   docker-compose exec api python -m scripts.seed
   ```

## Local Development (Without Docker)

You will need a local PostgreSQL database and Redis server running.
1. `python -m venv venv`
2. `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
3. `pip install -r requirements.txt`
4. Update `.env` with local `localhost` DB/Redis credentials instead of Docker hostnames.
5. Create local postgres DB matching the credentials.
6. `alembic upgrade head`
7. `uvicorn app.main:app --reload`
8. `celery -A app.core.celery_app.celery_app worker --loglevel=info`

## Swagger API Documentation
Open `http://localhost:8000/api/v1/openapi.json` or `http://localhost:8000/docs`.

### Example Request (Products)
```bash
curl -X GET "http://localhost:8000/api/v1/products/?skip=0&limit=10"
```

## Running Tests
Run pytest from within the api container.
```bash
docker-compose exec api pytest
```
