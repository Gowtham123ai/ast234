# database.py
import psycopg2
import json
from werkzeug.security import generate_password_hash, check_password_hash
from config import CONNECTION_STRING

def init_db():
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    # Users table now includes subject
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id SERIAL PRIMARY KEY,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT,
        subject TEXT
    )""")

    # Predictions table stays the same
    c.execute("""
    CREATE TABLE IF NOT EXISTS predictions (
        id SERIAL PRIMARY KEY,
        username TEXT,
        student_name TEXT,
        input_json TEXT,
        result TEXT,
        probability REAL,
        explanation TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    conn.close()


def add_user(username, password, role="teacher", subject="General"):
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    password_hash = generate_password_hash(password)
    c.execute("""
        INSERT INTO users (username, password_hash, role, subject)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (username) DO NOTHING
    """, (username, password_hash, role, subject))
    conn.commit()
    conn.close()


def validate_user(username, password):
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("SELECT password_hash, role, subject FROM users WHERE username=%s", (username,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    password_hash, role, subject = row
    if check_password_hash(password_hash, password):
        return {"role": role, "subject": subject}
    return None


def save_prediction(username, student_name, input_json, result, probability, explanation):
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("""
        INSERT INTO predictions (username, student_name, input_json, result, probability, explanation)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (username, student_name, json.dumps(input_json), result, float(probability), explanation))
    conn.commit()
    conn.close()


def get_all_predictions():
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("""
        SELECT id, username, student_name, input_json, result, probability, explanation, timestamp
        FROM predictions
        ORDER BY timestamp DESC
    """)
    rows = c.fetchall()
    conn.close()
    columns = ['id','username','student_name','input_json','result','probability','explanation','timestamp']
    return [dict(zip(columns, r)) for r in rows]
def get_all_users():
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("SELECT username, role, subject FROM users")
    rows = c.fetchall()
    conn.close()
    return [{"username": r[0], "role": r[1], "subject": r[2]} for r in rows]

def delete_user(username):
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE username=%s", (username,))
    conn.commit()
    conn.close()

def clear_predictions():
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("DELETE FROM predictions")
    conn.commit()
    conn.close()

def clear_non_admins():
    conn = psycopg2.connect(CONNECTION_STRING)
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE role != 'admin'")
    conn.commit()
    conn.close()
