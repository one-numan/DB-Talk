def build_prompt(user_query, schema):
    return f"""
You are a strict SQL generator.

RULES:
- Only output SQL
- Only SELECT queries
- No explanation
- No markdown
- No comments
- Use exact column names
- Use proper JOINs

Schema:
{schema}

User Query:
{user_query}

SQL:
"""