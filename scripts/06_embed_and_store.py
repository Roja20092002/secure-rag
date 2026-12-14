import json
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()

records = json.loads(Path("data/processed/kev_clean.json").read_text(encoding="utf-8"))

model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(
    [r["text"] for r in records],
    batch_size=64,
    show_progress_bar=True,
    normalize_embeddings=True,
)

rows = [
    (
        r["cve_id"],
        r["vendor"],
        r["product"],
        r["date_added"] or None,  # empty string -> NULL
        r["text"],
        r["required_action"],
        emb,
    )
    for r, emb in zip(records, embeddings)
]

INSERT = """
INSERT INTO kev_chunks
    (cve_id, vendor, product, date_added, content, required_action, embedding)
VALUES (%s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (cve_id) DO UPDATE SET
    content = EXCLUDED.content,
    required_action = EXCLUDED.required_action,
    embedding = EXCLUDED.embedding
"""

with psycopg.connect(os.environ["DATABASE_URL_LOCAL"]) as conn:
    register_vector(conn)
    with conn.cursor() as cur:
        cur.executemany(INSERT, rows)

print(f"Stored {len(rows)} records.")