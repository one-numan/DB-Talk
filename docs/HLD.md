# DB-Talk — High-Level Design (HLD)

## 1. System Overview
**DB-Talk** is a single-node, local **Text-to-SQL** API service that translates natural-language questions into validated `SELECT` SQL statements, executes them against a local SQLite database, and returns structured JSON results.

### Design Goals
- **Local & Private:** Zero external cloud LLM APIs; runs offline using Ollama (`qwen2.5-coder:1.5b`).
- **Low Resource Footprint:** Designed for 8GB RAM laptops (`OLLAMA_CONTEXT_LENGTH=4096`, `qwen2.5-coder:1.5b`).
- **Safe Execution:** Enforces `SELECT`-only queries, blocks destructive keywords, and caps returned rows via `limit`.
- **Modular Separation:** Clear separation between API routes, request schemas, prompt engineering, LLM client, and SQL execution.

---

## 2. High-Level Architecture

```mermaid
flowchart LR
    Client["Client / Swagger UI"] -->|POST /query| API["FastAPI Gateway\n(main.py + routes.py)"]
    API -->|Validate Payload| Model["Pydantic Schema\n(QueryRequest)"]
    API -->|user_query, limit| Service["SQL Orchestrator\n(sql_service.py)"]
    Service -->|Get Tables & FKs| Schema["Schema Service\n(schema_service.py)"]
    Service -->|Format Rules + Schema| Prompt["Prompt Builder\n(prompt_builder.py)"]
    Service -->|HTTP POST /api/generate| Ollama["Local Ollama Server\n(qwen2.5-coder:1.5b)"]
    Ollama -->|Raw SQL Text| Service
    Service -->|Clean & Validate\n+ 1x Retry| Service
    Service -->|Execute SELECT| DB[("SQLite DB\napp/db/database.db")]
    DB -->|Rows fetchmany| Service
    Service -->|JSON sql + data| Client
```

---

## 3. Core Subsystems

| Layer | Module(s) | Responsibility |
| :--- | :--- | :--- |
| **Entry & Transport** | `main.py`, `app/api/routes.py` | Bootstraps FastAPI + Uvicorn; exposes `GET /` and `POST /query`. |
| **Input Validation** | `app/models/request_models.py` | Enforces `user_query` bounds, strips whitespace, forbids extra keys, validates `limit`. |
| **Schema Context** | `app/services/schema_service.py` | Supplies table names, column types, and foreign-key relationships. |
| **Prompt Engineering** | `app/utils/prompt_builder.py` | Builds deterministic, SQL-only instructions with schema and row `limit`. |
| **LLM Inference** | `app/services/llm_service.py` | Communicates with Ollama REST API (`localhost:11434`). |
| **SQL Guardrails & Execution** | `app/services/sql_service.py` | Cleans LLM output, validates safety, retries once on failure, executes on SQLite. |
| **Future RAG Layer** | `app/services/rag_service.py` | Planned table/column filtering for large multi-table schemas. |

---

## 4. Key Architectural Decisions & Tradeoffs

1. **Local Small LLM (`qwen2.5-coder:1.5b`) vs Cloud LLMs:**
   - *Pros:* Zero cost, data privacy, works offline.
   - *Tradeoff:* Lower reasoning accuracy on complex multi-join queries compared to large models; mitigated by strict prompting, small schema, and retry logic.
2. **SQLite File DB vs Client-Server RDBMS:**
   - *Pros:* Zero setup, fast local reads, portable `database.db`.
   - *Tradeoff:* Single-writer concurrency; acceptable since DB-Talk only executes read (`SELECT`) queries at runtime.
3. **Dual `limit` Enforcement (Prompt + `fetchmany`):**
   - Prompt instructs the model to add `LIMIT {limit}`, while `cursor.fetchmany(limit)` guarantees bounded memory/payload size even if the LLM omits `LIMIT`.
4. **Validation Before Execution:**
   - All generated SQL passes through `clean_sql()` and `validate_sql()` before touching SQLite.

---

## 5. Scalability & Evolution Path

- **Current State (Single Node MVP):** Synchronous Ollama HTTP call, static schema string, no caching.
- **Next Stage (Level 3–4):**
  - Replace `requests` with `httpx.AsyncClient` + timeouts so FastAPI's event loop is non-blocking.
  - Dynamic schema introspection from `sqlite_master` + `rag_service.py` table filtering for larger schemas.
  - Read-only SQLite URI (`?mode=ro`) and AST/token-based SQL validation.
  - Response caching (in-memory/Redis) for repeated natural-language queries.
