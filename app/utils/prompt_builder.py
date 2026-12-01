def build_prompt(user_query, schema,limit):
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
- Limit results to at most {limit} rows (use LIMIT {limit} unless an aggregation like COUNT/SUM is asked)
Schema:
{schema}

User Query:
{user_query}

SQL:
"""