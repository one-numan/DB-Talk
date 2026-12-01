import sqlite3
from faker import Faker
import random

fake = Faker()

conn = sqlite3.connect("app/db/database.db")
cursor = conn.cursor()

# -------------------
# CREATE TABLES
# -------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS department (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    location TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS role (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS employee (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT,
    last_name TEXT,
    salary INTEGER,
    bonus INTEGER,
    email TEXT,
    phone TEXT,
    hire_date TEXT,
    experience INTEGER,
    performance_rating REAL,
    is_active INTEGER,
    dept_id INTEGER,
    role_id INTEGER
)
""")

# -------------------
# INSERT DATA
# -------------------
departments = ["IT", "HR", "Finance", "Sales"]
roles = ["Manager", "Developer", "Analyst"]

for dept in departments:
    cursor.execute("INSERT INTO department (name, location) VALUES (?, ?)", (dept, fake.city()))

for role in roles:
    cursor.execute("INSERT INTO role (name) VALUES (?)", (role,))

conn.commit()

cursor.execute("SELECT id FROM department")
dept_ids = [x[0] for x in cursor.fetchall()]

cursor.execute("SELECT id FROM role")
role_ids = [x[0] for x in cursor.fetchall()]

for _ in range(1000):
    first = fake.first_name()
    last = fake.last_name()

    cursor.execute("""
    INSERT INTO employee (
        first_name, last_name, salary, bonus,
        email, phone, hire_date, experience,
        performance_rating, is_active,
        dept_id, role_id
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        first,
        last,
        random.randint(30000, 120000),
        random.randint(1000, 20000),
        f"{first.lower()}.{last.lower()}@company.com",
        fake.phone_number(),
        fake.date_between(start_date='-10y', end_date='today'),
        random.randint(0, 10),
        round(random.uniform(1.0, 5.0), 1),
        random.choice([0, 1]),
        random.choice(dept_ids),
        random.choice(role_ids)
    ))

conn.commit()
conn.close()

print("✅ Database seeded")