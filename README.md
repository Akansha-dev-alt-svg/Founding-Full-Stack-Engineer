# Lightweight LLM Inference Logging MVP

This is a pragmatic full-stack MVP for a chat application with inference observability built in.

It is intentionally designed as a single cohesive project:

- `FastAPI` backend (chat API + ingestion API + background ingestion worker)
- `React + Vite` frontend (minimal chat UI)
- `SQLAlchemy` ORM
- `PostgreSQL` in Docker Compose (with SQLite-friendly defaults for local quick start)

## Why This Design

I kept the architecture simple but intentionally decoupled:

- Chat endpoints do not write inference logs directly.
- A lightweight SDK wrapper captures inference metadata around provider calls.
- The SDK posts log events asynchronously to `/api/ingestion/logs`.
- Ingestion API validates payloads and pushes to an in-process async queue.
- A background worker persists logs to DB with basic retry logic.

This keeps chat response flow and log ingestion concerns separate without introducing Kafka/Redis too early.

## Project Structure

```txt
project-root/
├── frontend/
├── backend/
│   ├── api/
│   ├── services/
│   ├── ingestion/
│   ├── middleware/
│   ├── db/
│   ├── models/
│   ├── providers/
│   └── utils/
├── docker-compose.yml
├── README.md
└── docs/
    └── architecture.md
```

## Features

- Multi-turn chatbot conversations
- Resume conversation from history
- Cancel conversation
- Provider abstraction layer (OpenAI-compatible provider included)
- Inference logging SDK captures:
  - provider/model
  - latency
  - token usage
  - timestamps
  - status/error
  - session + conversation IDs
  - input/output previews
- Async ingestion endpoint + background worker
- Basic metrics summary endpoint

## API Endpoints

- `POST /api/conversations`
- `GET /api/conversations`
- `GET /api/conversations/{id}`
- `POST /api/conversations/{id}/cancel`
- `POST /api/chat/{conversation_id}/messages`
- `POST /api/ingestion/logs`
- `GET /api/metrics/summary`
- `GET /health`

## Environment Setup

Copy `.env.example` to `.env` and fill in:

- `OPENAI_API_KEY`
- Optional provider/model settings
- Optional DB settings

## Run with Docker Compose

```bash
docker compose up --build
```

Apps:

- Frontend: [http://localhost:5173](http://localhost:5173)
- Backend: [http://localhost:8000](http://localhost:8000)

## Run Locally Without Docker

### Backend

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Data Model

Three core tables only:

- `conversations`
- `messages`
- `inference_logs`

Details are documented in [architecture.md](Founding%20Full%20Stack%20Engineer%20at%20Ollive.ai/docs/architecture.md).

## Practical Tradeoffs

- I chose an in-process async queue for ingestion to keep startup complexity low. This is enough for a single backend instance MVP.
- I kept provider integration via plain `httpx` instead of a larger SDK dependency to make behavior explicit and easier to debug.
- The frontend intentionally avoids heavy state management libraries. Basic React state is enough for this scope.
- Local SQLite is easy for first-run development. In compose, Postgres is enabled for more realistic behavior under concurrent writes.

## Failure Handling Assumptions

- If ingestion queue is full, logs are dropped (with counter) to protect chat latency.
- Ingestion worker retries DB writes a few times with short backoff.
- Model failures return API errors to the client and still emit error log events.
- Cancelling a conversation blocks new messages but preserves history.

## Scaling Considerations

When this outgrows MVP shape:

1. Replace in-process queue with Redis Streams or Kafka.
2. Run ingestion worker as a separate process.
3. Move inference log aggregation to OLAP/warehouse path for analytics.
4. Add distributed tracing + structured metrics.

## Future Improvements

- Streaming token responses to frontend
- PII redaction pass before ingestion
- Better conversation titles (derived from first user message)
- Admin dashboard with time-series latency/error charts
