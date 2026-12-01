import sqlite3
import re
from app.services.llm_service import generate_sql
from app.services.schema_service import get_schema
from app.utils.prompt_builder import build_prompt


def clean_sql(response: str):
    response = response.replace("```sql", "").replace("```", "")

    match = re.search(r"(SELECT .*?;)", response, re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()

    return response.strip()


async def process_query(user_query, limit: int = 50):
    schema = get_schema()

    prompt = build_prompt(user_query, schema,limit)

    raw_output = generate_sql(prompt)
    sql_query = clean_sql(raw_output)

    # 🔁 Retry if invalid
    if not validate_sql(sql_query):
        retry_output = generate_sql(retry_prompt(user_query, schema))
        sql_query = clean_sql(retry_output)

        # If still invalid → stop
        if not validate_sql(sql_query):
            return {
                "error": "Failed to generate valid SQL",
                "sql": sql_query
            }
    # # 🔥 VALIDATION HERE
    # if not validate_sql(sql_query):
    #     return {
    #         "error": "Unsafe or invalid query",
    #         "sql": sql_query
    #     }

    # DB execution
    conn = sqlite3.connect("app/db/database.db")
    cursor = conn.cursor()

    try:
        cursor.execute(sql_query)
        rows = cursor.fetchmany(limit) # Fetch only Limited Rows

        return {
            "sql": sql_query,
            "data": rows
        }

    except Exception as e:
        return {
            "error": str(e),
            "sql": sql_query
        }
    finally:
        cursor.close()
        conn.close()
        
def validate_sql(sql: str):
    forbidden = ["DROP", "DELETE", "UPDATE", "ALTER", "TRUNCATE"]

    for word in forbidden:
        if word in sql.upper():
            return False

    # allow only SELECT
    return sql.strip().upper().startswith("SELECT")



def retry_prompt(user_query, schema):
    return f"""
Generate ONLY valid SQL.

STRICT RULES:
- Only SELECT queries
- No explanation
- Use exact column names from schema
- Fix previous mistakes
- Ensure JOIN conditions are correct

Schema:
{schema}

User Query:
{user_query}

SQL:
"""
