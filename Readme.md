# DB-Talk

**Text to Query · Query to DB · DB to Text**

A lightweight, local **Text-to-SQL** API built with **FastAPI**, **SQLite**, and **Ollama** (`qwen2.5-coder:1.5b`). Ask questions in plain English, convert them into validated `SELECT` SQL queries using a local LLM, execute them against a SQLite database, and get structured JSON results.

---

## Architecture & Flow

```text
User Query (POST /query)
   │
   ▼
Schema Extraction (app/services/schema_service.py)
   │
   ▼
Prompt Builder (app/utils/prompt_builder.py)
   │
   ▼
Local LLM via Ollama (app/services/llm_service.py → qwen2.5-coder:1.5b)
   │
   ▼
SQL Cleaning & Validation (app/services/sql_service.py)
   │  └─ Invalid? Retry once with stricter prompt
   ▼
SQLite Execution (app/db/database.db)
   │
   ▼
JSON Response ({ "sql": "...", "data": [...] })
```

---

## Project Structure

```text
DB-Talk/
├── main.py                        # FastAPI entry point & Uvicorn runner
├── requirements.txt               # Python dependencies
├── seed_data.py                   # Creates & seeds SQLite tables with sample data
├── test_llm.py                    # Standalone Ollama connectivity test
└── app/
    ├── api/
    │   └── routes.py              # API routes (POST /query)
    ├── db/
    │   └── database.db            # SQLite database
    ├── models/
    │   └── request_models.py      # Pydantic request schemas (QueryRequest)
    ├── services/
    │   ├── llm_service.py         # Ollama /api/generate client
    │   ├── rag_service.py         # Placeholder for schema filtering / RAG
    │   ├── schema_service.py      # Database schema & relationships provider
    │   └── sql_service.py         # SQL cleaning, validation, retry & execution
    └── utils/
        └── prompt_builder.py      # Strict SQL-only prompt template
```

---

## Database Schema

Seeded by `seed_data.py` with 4 departments, 3 roles, and 1,000 sample employees:

- **`department`**: `id`, `name`, `location`
- **`role`**: `id`, `name`
- **`employee`**: `id`, `first_name`, `last_name`, `salary`, `bonus`, `email`, `phone`, `hire_date`, `experience`, `performance_rating`, `is_active`, `dept_id`, `role_id`

**Relationships:**
- `employee.dept_id` → `department.id`
- `employee.role_id` → `role.id`

---

## Setup & Usage

### 1. Prerequisites
- **Python 3.10+**
- **Ollama** installed and running locally

Pull the model and optionally set low-memory environment variables (recommended for 8GB RAM machines):

```bash
ollama pull qwen2.5-coder:1.5b
ollama serve
```

> **Optional Ollama env vars:** `OLLAMA_CONTEXT_LENGTH=4096`, `OLLAMA_KV_CACHE_TYPE=q8_0`

### 2. Install Dependencies

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Seed the Database (Optional)

A pre-seeded `app/db/database.db` is included. To regenerate or add fresh sample data:

```bash
python seed_data.py
```

### 4. Run the API Server

```bash
python main.py
```
Or using Uvicorn directly:
```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000` (interactive docs at `http://127.0.0.1:8000/docs`).

---

## API Reference

### `GET /`
Health check endpoint.

**Response:**
```json
{
  "message": "Text-to-SQL API is running"
}
```

### `POST /query`
Converts a natural-language question into a `SELECT` query, validates it, and executes it against SQLite.

**Request Body:**
```json
{
  "user_query": "Show top 5 highest paid employees in IT department"
}
```

**Response:**
```json
{
  "sql": "SELECT e.first_name, e.last_name, e.salary FROM employee e JOIN department d ON e.dept_id = d.id WHERE d.name = 'IT' ORDER BY e.salary DESC LIMIT 5;",
  "data": [
    ["Alice", "Smith", 119500]
  ]
}
```

---

## Safety & Validation

- Strips markdown code fences and extracts SQL statements via regex.
- Enforces `SELECT`-only queries and blocks destructive keywords (`DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE`).
- Automatically retries once with a stricter prompt if the initial LLM output fails validation.

---

## Roadmap

- [x] Local Ollama integration (`qwen2.5-coder:1.5b`)
- [x] FastAPI `/query` endpoint & SQLite database seeding
- [x] SQL output cleaning, validation, and retry logic
- [ ] Dynamic SQLite schema extraction in `schema_service.py`
- [ ] Schema filtering / RAG in `rag_service.py`
- [ ] Request logging, LLM timeouts, and query caching
- [ ] Automated test suite

---

## License

See [LICENSE](LICENSE).
