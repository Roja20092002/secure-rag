import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

SQL = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS kev_chunks (
    id SERIAL PRIMARY KEY,
    cve_id TEXT UNIQUE NOT NULL,
    vendor TEXT,
    product TEXT,
    date_added DATE,
    content TEXT NOT NULL,
    required_action TEXT,
    embedding vector(384) NOT NULL
);
"""

with psycopg.connect(os.environ["DATABASE_URL_LOCAL"]) as conn:
    conn.execute(SQL)

print("Table kev_chunks is ready.")