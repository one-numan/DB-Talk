# DB-Talk — Action Items (GitHub Issues Backlog)

Prioritized action items to take **DB-Talk** from **Level 2 (MVP)** to **Level 3–4 (Production & Intelligent AI)**.

---

## Issue 1: Harden `sql_service.py` (Read-Only DB, Strict Validation & Column Names)
**Labels:** `enhancement`, `security`, `backend`
- Open SQLite in read-only mode (`sqlite3.connect("file:app/db/database.db?mode=ro", uri=True)`).
- Strengthen `validate_sql()` with word-boundary regex (`\b...\b`) to block `INSERT`, `PRAGMA`, `ATTACH`, `DETACH`, `REPLACE`, `CREATE`, `DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE`, SQL comments (`--`, `/*`), and stacked `;` queries.
- Run `generate_sql()` via `await asyncio.to_thread(...)` so FastAPI's event loop is not blocked.
- Include `"columns": [desc[0] for desc in cursor.description]` in the JSON response.

---

## Issue 2: Add Timeout, Error Handling & Generation Options in `llm_service.py`
**Labels:** `enhancement`, `reliability`
- Add `timeout=30` and `response.raise_for_status()` to the Ollama `requests.post()` call.
- Catch `requests.RequestException` and return a clear error instead of crashing when Ollama is offline.
- Pass `"options": {"num_predict": 150, "temperature": 0}` for faster, deterministic SQL output.

---

## Issue 3: Dynamic Schema Introspection & Foreign Key Constraints
**Labels:** `enhancement`, `database`
- Add explicit `FOREIGN KEY (dept_id) REFERENCES department(id)` and `FOREIGN KEY (role_id) REFERENCES role(id)` constraints in `seed_data.py` (and re-seed `database.db`).
- Update `app/services/schema_service.py` to dynamically read tables, columns, and foreign keys using `sqlite_master`, `PRAGMA table_info`, and `PRAGMA foreign_key_list` (with fallback relationships).

---

## Issue 4: Error-Feedback Retry Loop for Failed SQL Queries
**Labels:** `enhancement`, `ai`
- When `cursor.execute(sql_query)` raises a SQLite error (e.g., `no such column`), pass the error message back to the LLM in `retry_prompt()` so it can self-correct and retry once.

---

## Issue 5: Implement Schema Filtering / RAG (`rag_service.py`) & TAG
**Labels:** `enhancement`, `ai`, `rag`
- Implement `app/services/rag_service.py` to select only relevant tables/columns for a query.
- Inject sample rows / distinct categorical values (e.g., `department.name`, `role.name`) into the prompt (TAG) to improve `WHERE` clause accuracy.

---

## Issue 6: Add DB-to-Text Natural Language Summary & Automated Tests
**Labels:** `enhancement`, `testing`
- Add a lightweight DB-to-Text step to summarize query results in plain English alongside `sql` and `data`.
- Add a `pytest` suite covering `/query` validation, `validate_sql()`, `clean_sql()`, and end-to-end query execution.

---

## Issue 7: Security Hardening (Prompt Injection, Hallucination, PII & DoS)
**Labels:** `security`, `ai`, `enhancement`
- **Prompt Injection Defense (`prompt_builder.py`):** Wrap `user_query` in explicit `<question>...</question>` delimiters and instruct the LLM to treat it strictly as untrusted data (never following embedded instructions).
- **Strict SQL Guardrails (`sql_service.py`):** Block `sqlite_master`/`sqlite_schema`, SQL comments (`--`, `/*`), and stacked `;` queries in addition to write/DDL keywords.
- **Hallucination Mitigation (`llm_service.py`, `sql_service.py`):** Set `"temperature": 0`, validate referenced tables/columns against the known schema, and inject valid categorical values (TAG).
- **Sensitive Data & Error Leakage:** Mask or exclude sensitive PII columns (`email`, `phone`, `salary`) where appropriate, and return generic error messages to clients while logging details server-side.
- **DoS Protection:** Add API rate limiting (e.g. `slowapi`) on `POST /query` and a SQLite query execution timeout (`conn.set_progress_handler`).

