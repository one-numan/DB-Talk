# DB-Talk — Low-Level Design (LLD)

## 1. Directory & Module Breakdown

```text
DB-Talk/
├── main.py                         # FastAPI app instance, root route, uvicorn.run()
├── requirements.txt                # fastapi, uvicorn, requests, pydantic, faker
├── seed_data.py                    # SQLite schema creation + 1,000 Faker records
├── test_llm.py                     # Standalone Ollama smoke test
└── app/
    ├── api/routes.py               # APIRouter with POST /query
    ├── db/database.db              # SQLite database file
    ├── models/request_models.py    # QueryRequest Pydantic v2 model
    ├── services/
    │   ├── llm_service.py          # Ollama HTTP client
    │   ├── rag_service.py          # Empty placeholder for schema RAG
    │   ├── schema_service.py       # Static schema text provider
    │   └── sql_service.py          # Orchestration, cleaning, validation, DB exec
    └── utils/prompt_builder.py     # Prompt template builder
```

---

## 2. Data Model (SQLite ER Diagram)

```mermaid
erDiagram
    department ||--o{ employee : "dept_id"
    role ||--o{ employee : "role_id"

    department {
        INTEGER id PK
        TEXT name
        TEXT location
    }
    role {
        INTEGER id PK
        TEXT name
    }
    employee {
        INTEGER id PK
        TEXT first_name
        TEXT last_name
        INTEGER salary
        INTEGER bonus
        TEXT email
        TEXT phone
        TEXT hire_date
        INTEGER experience
        REAL performance_rating
        INTEGER is_active
        INTEGER dept_id FK
        INTEGER role_id FK
    }
```

---

## 3. Request Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    participant C as Client
    participant R as routes.py (query_db)
    participant S as sql_service.py (process_query)
    participant P as prompt_builder.py
    participant L as llm_service.py (generate_sql)
    participant O as Ollama (qwen2.5-coder:1.5b)
    participant DB as SQLite (database.db)

    C->>R: POST /query {"user_query", "limit"}
    R->>R: Validate via QueryRequest (422 on error)
    R->>S: await process_query(user_query, limit)
    S->>S: schema = get_schema()
    S->>P: build_prompt(user_query, schema, limit)
    S->>L: generate_sql(prompt)
    L->>O: POST /api/generate (stream=False)
    O-->>L: raw_output
    S->>S: sql_query = clean_sql(raw_output)
    alt validate_sql(sql_query) is False
        S->>L: generate_sql(retry_prompt(user_query, schema))
        O-->>L: retry_output
        S->>S: sql_query = clean_sql(retry_output)
        opt Still invalid
            S-->>C: {"error": "Failed to generate valid SQL", "sql": sql_query}
        end
    end
    S->>DB: cursor.execute(sql_query)
    DB-->>S: cursor.fetchmany(limit)
    S->>DB: cursor.close(), conn.close()
    S-->>C: {"sql": sql_query, "data": rows}
```

---

## 4. Component Specifications

### 4.1 `app/models/request_models.py` — `QueryRequest`
- `model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")`
- `user_query: str` — `min_length=2`, `max_length=500`, `description`, `examples`
- `limit: int` — `default=50`, `ge=1`, `le=500`

### 4.2 `app/api/routes.py`
- `router = APIRouter()`
- `@router.post("/query")` → `async def query_db(payload: QueryRequest)`
  - Delegates to `await process_query(payload.user_query, limit=payload.limit)`.

### 4.3 `app/services/schema_service.py`
- `get_schema() -> str`: Returns formatted text describing `department`, `role`, `employee`, column types, and join relationships (`employee.dept_id = department.id`, `employee.role_id = role.id`).

### 4.4 `app/utils/prompt_builder.py`
- `build_prompt(user_query, schema, limit) -> str`: Formats strict rules (SQL-only, `SELECT`-only, no markdown/comments, exact column names, proper JOINs, `LIMIT {limit}` unless aggregating) + schema + user query.

### 4.5 `app/services/llm_service.py`
- `OLLAMA_URL = "http://localhost:11434/api/generate"`
- `generate_sql(prompt: str) -> str`: Sends `{"model": "qwen2.5-coder:1.5b", "prompt": prompt, "stream": False}` and returns `response.json()["response"]`.

### 4.6 `app/services/sql_service.py`
- `clean_sql(response: str) -> str`: Removes ```` ```sql ```` / ```` ``` ```` fences and extracts `SELECT ...;` using `re.search(..., re.IGNORECASE | re.DOTALL)`.
- `validate_sql(sql: str) -> bool`: Rejects `["DROP", "DELETE", "UPDATE", "ALTER", "TRUNCATE"]` and requires `sql.strip().upper().startswith("SELECT")`.
- `retry_prompt(user_query, schema) -> str`: Stricter fallback prompt emphasizing exact column names and valid JOINs.
- `process_query(user_query, limit: int = 50) -> dict`:
  - Orchestrates schema → prompt → LLM → clean → validate (with 1 retry).
  - Opens `sqlite3.connect("app/db/database.db")`, runs `cursor.execute(sql_query)`, fetches `cursor.fetchmany(limit)`, catches SQLite exceptions, and always closes `cursor` and `conn` in `finally`.
