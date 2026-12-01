# DB-Talk — Complete Project Guide (Simple Language)

**DB-Talk** ek local **Text-to-SQL** backend system hai. Iska simple matlab hai: aap **aam English me sawaal poochte ho** (jaise *"IT department me kitne employees hain?"*), aur yeh system usko **SQL query** me badal kar **SQLite database** se answer nikaal kar de deta hai — bina kisi paid cloud API ke, 100% aapke local laptop par.

---

## 1. Real-Life Analogy (Samajhne ka Sabse Aasaan Tarika)

Socho aapko ek database se data chahiye, lekin aapko SQL nahi aati:
1. Aap **Waiter (FastAPI `/query`)** ko apna order dete ho English me: *"Top 5 highest paid employees dikhao."*
2. Waiter **Menu Card (`schema_service.py`)** aur **Rules (`prompt_builder.py`)** lekar **Chef (Local AI Model — Ollama `qwen2.5-coder:1.5b`)** ke paas jaata hai.
3. Chef ek **SQL Recipe (`SELECT ...`)** banata hai.
4. **Food Inspector (`validate_sql`)** check karta hai ki recipe safe hai ya nahi (kahin `DROP` ya `DELETE` toh nahi hai!).
5. Agar safe hai, toh **Kitchen (`SQLite database.db`)** se data nikaal kar aapko JSON me serve kar diya jaata hai.

---

## 2. Project End-to-End Example

### Step 1: User Request (`POST /query`)
```json
{
  "user_query": "Show top 3 highest paid employees in IT department",
  "limit": 10
}
```

### Step 2: Pydantic Validation (`app/models/request_models.py`)
- Leading/trailing spaces strip hote hain (`str_strip_whitespace=True`).
- `user_query` ki length `2` se `500` ke beech check hoti hai.
- Extra unknown fields reject ho jaate hain (`extra="forbid"`).
- `limit` default `50` hota hai (range `1` se `500`).

### Step 3: Schema + Prompt Build
`schema_service.py` tables (`department`, `role`, `employee`) aur unke relationships deta hai, aur `prompt_builder.py` ek strict prompt banata hai:
- Only output SQL
- Only `SELECT` queries
- No markdown, no explanation
- `LIMIT 10` rule

### Step 4: Local LLM (`app/services/llm_service.py`)
Ollama (`http://localhost:11434/api/generate`) par `qwen2.5-coder:1.5b` model ko prompt bheja jaata hai.

### Step 5: Clean, Validate & Retry (`app/services/sql_service.py`)
- `clean_sql()` markdown fences (` ```sql `) hata kar `SELECT ...;` extract karta hai.
- `validate_sql()` check karta hai ki query `SELECT` se start ho aur usme `DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE` na ho.
- Agar invalid ho, toh `retry_prompt()` ke saath **1 baar retry** hota hai.

### Step 6: Execute & Response
`app/db/database.db` par query run hoti hai aur `cursor.fetchmany(limit)` se rows fetch hokar return hoti hain:
```json
{
  "sql": "SELECT e.first_name, e.last_name, e.salary FROM employee e JOIN department d ON e.dept_id = d.id WHERE d.name = 'IT' ORDER BY e.salary DESC LIMIT 10;",
  "data": [
    ["John", "Doe", 119800],
    ["Jane", "Smith", 118400],
    ["Alex", "Brown", 117200]
  ]
}
```

---

## 3. Tech Stack & Kyun Chuna?

| Component | Technology | Why? |
| :--- | :--- | :--- |
| **API Framework** | FastAPI + Uvicorn | Fast, async-ready, automatic Pydantic validation & `/docs` UI |
| **Input Validation** | Pydantic v2 (`ConfigDict`, `Field`) | Clean request sanitization (`str_strip_whitespace`, `extra="forbid"`) |
| **Local LLM** | Ollama (`qwen2.5-coder:1.5b`) | Free, private, runs locally on 8GB RAM laptops, code/SQL focused |
| **Database** | SQLite (`app/db/database.db`) | Zero-config file DB, great for local prototypes & fast reads |
| **Dummy Data** | Faker (`seed_data.py`) | Generates 1,000 realistic employee records across departments/roles |

---

## 4. Interview Preparation — Top Questions & Answers

### Q1: Project ko 30 seconds me explain karo.
> *"DB-Talk ek local Text-to-SQL microservice hai jo FastAPI, SQLite, aur Ollama (`qwen2.5-coder:1.5b`) use karta hai. User natural language me query bhejta hai, system database schema ke saath ek strict prompt banata hai, local LLM se SQL generate karwata hai, safety rules (`SELECT`-only, no destructive keywords, 1-step retry) se validate karta hai, aur SQLite par execute karke limited rows JSON me return karta hai."*

### Q2: Agar LLM galat ya dangerous SQL (jaise `DROP TABLE`) generate kar de toh kya hota hai?
> *"Humne defence-in-depth lagaya hai: pehle prompt me strict `SELECT`-only rules diye hain, phir `clean_sql()` se extra text/markdown strip karte hain, aur `validate_sql()` me `DROP`, `DELETE`, `UPDATE`, `ALTER`, `TRUNCATE` ko block karke sirf `SELECT` queries allow karte hain. Agar validation fail ho, toh system stricter `retry_prompt()` se ek baar regenerate karta hai aur phir bhi invalid hone par execution rok deta hai."*

### Q3: Prompt me poora data bhejne ke bajaye sirf schema kyun bhejte hain?
> *"1.5B parameter wale local model ka context window limited hota hai (4096 tokens). Agar poora 1,000-row data bhejenge toh latency badhegi aur RAM/context overflow hoga. Sirf table/column schema aur foreign-key relationships bhejne se prompt chhota, fast, aur accurate rehta hai."*

### Q4: Aapke project me `limit` do jagah kyun use hua hai?
> *"Prompt me `limit` LLM ko batata hai ki SQL me `LIMIT N` lagaye, aur execution layer me `cursor.fetchmany(limit)` ek hard guardrail ki tarah kaam karta hai — taaki agar LLM `LIMIT` lagana bhool bhi jaaye toh API kabhi 1,000 rows dump na kare."*

### Q5: Is project ki current limitations kya hain aur aap isko Level 3–4 par kaise le jaoge?
> *"Abhi schema hardcoded hai, `rag_service.py` placeholder hai, LLM call synchronous `requests` use karta hai bina timeout ke, aur SQL validation string-based hai. Next improvements me main dynamic SQLite schema introspection, read-only SQLite connection (`?mode=ro`), `httpx.AsyncClient` with timeout, token-level SQL validation, RAG schema filtering (bade DBs ke liye), aur DB-to-Text natural language summarization add karunga."*

---

## 5. Related Docs

- [High-Level Design (HLD)](./HLD.md)
- [Low-Level Design (LLD)](./LLD.md)
- [Software Requirements Specification (SRS)](./SRS.md)
- [Maturity & Improvement Roadmap](./Level%20of%20improvement.md)
