def get_schema():
    return """
Table: department
Columns:
- id (INTEGER, PRIMARY KEY)
- name (TEXT)
- location (TEXT)

Table: role
Columns:
- id (INTEGER, PRIMARY KEY)
- name (TEXT)

Table: employee
Columns:
- id (INTEGER, PRIMARY KEY)
- first_name (TEXT)
- last_name (TEXT)
- salary (INTEGER)
- bonus (INTEGER)
- email (TEXT)
- phone (TEXT)
- hire_date (DATE)
- experience (INTEGER)
- performance_rating (FLOAT)
- is_active (BOOLEAN)
- dept_id (INTEGER, FOREIGN KEY → department.id)
- role_id (INTEGER, FOREIGN KEY → role.id)

Relationships:
- employee.dept_id = department.id
- employee.role_id = role.id
"""