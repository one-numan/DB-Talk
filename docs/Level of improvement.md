# DB-Talk — AI Engineering Maturity & Improvement Guide

**Current Project Level:** `2 / 5` *(Working MVP Prototype)*

---

## Maturity Levels (1–5)

### Level 1 — Basic Script / Experiment *(Completed)*
- **What it is:** A standalone script calling an LLM API to print SQL (e.g. `test_llm.py`) without an API server, database execution, or validation.
- **Status:** Crossed — DB-Talk has moved well beyond a single script into a modular FastAPI service.

---

### Level 2 — Working MVP Prototype *(Current Level: 2/5)*
- **What is implemented:**
  - Clean modular layout (`main.py`, `app/api/`, `app/services/`, `app/models/`, `app/utils/`).
  - FastAPI server with `POST /query` endpoint (`app/api/routes.py`).
  - Seeded SQLite database (`seed_data.py`, `app/db/database.db`) with `department`, `role`, and `employee` (1,000 rows).
  - Local Ollama integration (`qwen2.5-coder:1.5b` in `app/services/llm_service.py`).
  - Strict SQL-only prompt (`app/utils/prompt_builder.py`), regex SQL cleaning, basic `SELECT`-only validation, and a 1-step retry (`app/services/sql_service.py`).
- **Why it is still Level 2:**
  - Schema is hardcoded (`app/services/schema_service.py`) instead of dynamically introspected.
  - `app/services/rag_service.py` is empty.
  - SQLite connection in `app/services/sql_service.py` is not closed after execution.
  - SQL validation uses substring checks and does not block `INSERT`, `PRAGMA`, `ATTACH`, or stacked queries (`; DROP ...`).
  - Synchronous `requests.post()` inside `async def` has no timeout or error handling.
  - API returns raw tuples without column names or a natural-language summary.
  - No automated test suite, logging, or caching.

---

### Level 3 — Production-Ready Single-DB Backend *(Next Target)*
To reach **Level 3**, complete these engineering improvements:
- [ ] **Dynamic Schema Extraction:** Read tables, columns, types, and foreign keys directly from SQLite (`sqlite_master`, `PRAGMA table_info`, `PRAGMA foreign_key_list`) in `app/services/schema_service.py`.
- [ ] **Safe DB Execution:** Open SQLite in read-only mode (`file:app/db/database.db?mode=ro`, `uri=True`) and always close connections (`with sqlite3.connect(...) as conn:`).
- [ ] **Stronger SQL Validation:** Reject multiple statements, `INSERT`, `PRAGMA`, `ATTACH`, `REPLACE`, `CREATE`, `ALTER`, `DROP`, `DELETE`, `UPDATE` using token/word-boundary parsing (or `sqlparse` / `sqlglot`).
- [ ] **Async & Resilient LLM Calls:** Use `httpx.AsyncClient` with `timeout` and proper exception handling in `app/services/llm_service.py`.
- [ ] **Error-Feedback Retry:** Pass the actual SQLite execution error back into `retry_prompt()` so the LLM can self-correct column/join mistakes.
- [ ] **Structured Output:** Return column names alongside rows (e.g., list of dicts) instead of raw tuples.
- [ ] **Observability & Tests:** Add structured logging and a `pytest` suite covering API routes, SQL validation, and edge cases.

---

### Level 4 — Intelligent AI System (RAG + TAG + DB-to-Text)
To reach **Level 4**, add intelligence and accuracy layers:
- [ ] **Schema Filtering / RAG (`app/services/rag_service.py`):** Filter relevant tables/columns based on the user's question so prompts stay small and accurate as the database grows.
- [ ] **TAG (Table-Augmented Generation):** Inject sample rows or distinct categorical values (e.g., department names, roles) into the prompt to reduce hallucinations on `WHERE` filters.
- [ ] **DB-to-Text Synthesis:** Summarize query results back into clear natural language alongside the SQL and data.
- [ ] **Query Caching:** Cache frequent natural-language queries and their validated SQL/results.
- [ ] **Evaluation Benchmark:** Measure SQL execution accuracy across basic, `JOIN`, `GROUP BY`, and edge-case queries.

---

### Level 5 — Enterprise-Grade Text-to-SQL Platform
To reach **Level 5**, scale to multi-tenant and enterprise workflows:
- [ ] **Multi-Database Support:** Support PostgreSQL, MySQL, and SQLite via SQLAlchemy / dialect-aware prompting.
- [ ] **Semantic Layer & Embeddings:** Vector search over table/column descriptions, business metrics, and few-shot SQL examples.
- [ ] **Auth & Row-Level Security:** User authentication, role-based table access, and query cost/row limits.
- [ ] **Streaming & Tracing:** Streamed responses, LLM latency/token metrics, and feedback loops from user corrections.
