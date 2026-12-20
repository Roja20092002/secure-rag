import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Query
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"
resources = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    resources["embedder"] = SentenceTransformer(MODEL_NAME)  # runs once at startup
    yield
    resources.clear()


app = FastAPI(title="SecureRAG", lifespan=lifespan)

SEARCH_SQL = """
SELECT cve_id, vendor, product, content, 1 - (embedding <=> %s) AS score
FROM kev_chunks
ORDER BY embedding <=> %s
LIMIT %s
"""


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        row = conn.execute(
            "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
        ).fetchone()
    return {"db": "ok", "pgvector_version": row[0]}



@app.get("/search")
def search(
    q: str = Query(..., min_length=3, max_length=300),
    k: int = Query(5, ge=1, le=20),
):
    emb = resources["embedder"].encode(q, normalize_embeddings=True)
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        register_vector(conn)
        rows = conn.execute(SEARCH_SQL, (emb, emb, k)).fetchall()

    return {
        "query": q,
        "results": [
            {
                "cve_id": cve_id,
                "vendor": vendor,
                "product": product,
                "score": round(float(score), 3),
                "content": content,
            }
            for cve_id, vendor, product, content, score in rows
        ],
    }