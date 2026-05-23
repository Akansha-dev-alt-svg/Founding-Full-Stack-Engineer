# Lightweight LLM Inference Logging MVP - Architecture

## 1) Goals and Constraints

This project is intentionally scoped as a production-style MVP:

- One deployable backend service (`FastAPI`) plus one frontend app (`React + Vite`)
- Clear separation between chat logic and inference logging
- Near-real-time ingestion without introducing Kafka/Redis too early
- Minimal but practical schema for conversations, messages, and inference logs

Primary optimization: ship quickly with clean boundaries that can evolve.

## 2) High-Level Design

### Components

1. `frontend` (`React + Vite`)
- Minimal chat UI
- Supports creating/resuming conversations
- Sends user messages to backend chat API
- Renders conversation history and assistant responses

2. `backend` (`FastAPI`)
- Chat API handles user input + short context lookup
- Provider abstraction calls model providers (starting with OpenAI-compatible provider)
- Logging wrapper around provider calls captures inference metadata
- Async log publisher pushes events to an in-process queue
- Background ingestion worker validates/transforms events and persists inference logs

3. `database` (`SQLite` for local default, PostgreSQL via Docker compose)
- Stores conversations, messages, inference logs

## 3) Request + Logging Flow

1. Frontend sends `POST /api/chat/{conversation_id}/messages`.
2. Chat service loads recent conversation context (bounded window).
3. Provider wrapper executes LLM call.
4. Logging middleware captures:
- provider/model
- latency
- token usage
- status/error
- input/output preview
- session/conversation IDs
- timestamps
5. Log event is enqueued asynchronously (non-blocking best effort).
6. Background ingestion worker consumes events, validates, normalizes metadata, stores to `inference_logs`.
7. Chat response is returned to UI immediately; logging failures do not block chat.

## 4) Why This Shape

- **Queue over direct DB writes from chat path:** keeps chat latency lower and isolates ingestion concerns.
- **In-process queue over external broker:** enough for MVP, fewer moving parts, easy to replace later.
- **Provider interface from day one:** avoids locking chat endpoints to one SDK implementation.
- **Bounded context window:** manages token cost and latency while preserving recent turn quality.

## 5) Data Model

### `conversations`
- `id` (UUID/string)
- `title` (nullable)
- `status` (`active` or `cancelled`)
- `created_at`, `updated_at`

### `messages`
- `id`
- `conversation_id` (FK)
- `role` (`user` | `assistant` | `system`)
- `content`
- `sequence_number`
- `created_at`

### `inference_logs`
- `id`
- `conversation_id` (indexed)
- `message_id` (nullable FK to user message)
- `provider`, `model`
- `status` (`success` | `error`)
- `latency_ms`
- `prompt_tokens`, `completion_tokens`, `total_tokens`
- `input_preview`, `output_preview`
- `error_type`, `error_message`
- `requested_at`, `completed_at`, `ingested_at`
- `metadata_json` (JSON text/JSONB for extra extracted metadata)

## 6) API Surface (MVP)

- `POST /api/conversations` -> create conversation
- `GET /api/conversations` -> list recent conversations
- `GET /api/conversations/{id}` -> get conversation with messages
- `POST /api/chat/{conversation_id}/messages` -> send user message + receive assistant reply
- `POST /api/conversations/{id}/cancel` -> cancel conversation
- `GET /api/metrics/summary` -> simple operational counters (optional lightweight dashboard input)

## 7) Failure Handling Assumptions

- If ingestion queue is full, drop log event and increment a local dropped counter.
- If ingestion DB write fails, retry a few times with backoff in worker loop.
- If provider fails, return structured error to client and still attempt logging with `status=error`.
- Conversation cancellation prevents new user messages but keeps history readable.

## 8) Scaling Path

- Move from in-process queue to Redis/Kafka when multiple backend replicas are required.
- Move from SQLite to PostgreSQL in local/staging parity and better concurrent writes.
- Split ingestion worker into separate process only when sustained throughput requires it.
- Add tracing/metrics (OpenTelemetry + Prometheus) once operational complexity justifies it.
