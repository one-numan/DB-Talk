# DB-Talk — Software Requirements Specification (SRS)

## 1. Introduction

### 1.1 Purpose
This document defines the functional, non-functional, interface, and safety requirements for **DB-Talk**, a local Text-to-SQL REST API that converts natural-language questions into SQLite `SELECT` queries using a local LLM.

### 1.2 Scope
DB-Talk provides:
- A REST API (`GET /`, `POST /query`) built with FastAPI.
- Natural-language to SQL translation via Ollama (`qwen2.5-coder:1.5b`).
- Automated SQL sanitization, validation, single-retry recovery, and bounded SQLite execution.
- A sample HR/Employee database (`seed_data.py`) for local testing and demonstrations.

---

## 2. Functional Requirements

| ID | Requirement | Current Status |
| :--- | :--- | :--- |
| **FR-1** | System shall expose a health-check endpoint `GET /` returning service status JSON. | Implemented (`main.py`) |
| **FR-2** | System shall expose `POST /query` accepting `user_query` (2–500 chars, stripped) and `limit` (1–500, default 50), rejecting unknown fields with HTTP `422`. | Implemented (`request_models.py`, `routes.py`) |
| **FR-3** | System shall supply database table, column, and relationship context to the LLM prompt. | Implemented statically (`schema_service.py`) |
| **FR-4** | System shall generate SQL using local Ollama model `qwen2.5-coder:1.5b`. | Implemented (`llm_service.py`) |
| **FR-5** | System shall strip markdown formatting and extract the `SELECT` statement from raw LLM output. | Implemented (`clean_sql`) |
| **FR-6** | System shall validate that generated SQL starts with `SELECT` and contains no destructive keywords (`DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE`). | Implemented (`validate_sql`) |
| **FR-7** | System shall retry SQL generation once with a stricter prompt if initial validation fails. | Implemented (`retry_prompt`) |
| **FR-8** | System shall execute validated SQL against `app/db/database.db`, fetch at most `limit` rows, and close DB resources in `finally`. | Implemented (`sql_service.py`) |
| **FR-9** | System shall support dynamic schema introspection and RAG-based table filtering for larger databases. | Planned (`rag_service.py`, `schema_service.py`) |

---

## 3. Non-Functional Requirements

- **NFR-1 (Privacy & Cost):** All inference and database execution must run locally without sending database schemas or queries to external cloud APIs.
- **NFR-2 (Resource Efficiency):** Must operate on consumer hardware with 8GB RAM (using quantized 1.5B model and 4096 context length).
- **NFR-3 (Safety):** Database writes/mutations via the `/query` endpoint must be prevented; response row counts must be bounded (`limit <= 500`).
- **NFR-4 (Reliability — Target):** LLM HTTP requests should include timeouts and graceful error responses when Ollama is unavailable *(planned improvement)*.
- **NFR-5 (Maintainability):** Modular service architecture (`api`, `models`, `services`, `utils`) with clear docstrings and OpenAPI `/docs` support.

---

## 4. External Interface Requirements

### 4.1 API Contract
- **Endpoint:** `POST /query`
- **Request (`application/json`):**
  ```json
  {
    "user_query": "How many employees work in IT?",
    "limit": 50
  }
  ```
- **Success Response (`200 OK`):**
  ```json
  {
    "sql": "SELECT COUNT(*) FROM employee e JOIN department d ON e.dept_id = d.id WHERE d.name = 'IT';",
    "data": [[250]]
  }
  ```
- **Validation Error (`422 Unprocessable Entity`):** Returned automatically by FastAPI/Pydantic for blank queries, out-of-range `limit`, or extra fields.
- **SQL/Execution Error (`200 OK` with `error` field):**
  ```json
  {
    "error": "Failed to generate valid SQL",
    "sql": "..."
  }
  ```

### 4.2 External Services
- **Ollama REST API:** `http://localhost:11434/api/generate` (must be running locally with `qwen2.5-coder:1.5b` pulled).

---

## 5. Assumptions & Constraints
- Python 3.10+ environment with dependencies from `requirements.txt` installed.
- `app/db/database.db` exists (or is generated via `python seed_data.py`).
- Queries are read-only analytical/lookup questions in English matching the `department`, `role`, and `employee` schema.
