import os

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer

load_dotenv()

model = SentenceTransformer("all-MiniLM-L6-v2")

SQL = """
SELECT cve_id, vendor, product, 1 - (embedding <=> %s) AS score
FROM kev_chunks
ORDER BY embedding <=> %s
LIMIT %s
"""


def search(question, k=5):
    emb = model.encode(question, normalize_embeddings=True)
    with psycopg.connect(os.environ["DATABASE_URL_LOCAL"]) as conn:
        register_vector(conn)
        return conn.execute(SQL, (emb, emb, k)).fetchall()


if __name__ == "__main__":
    for q in [
        "remote code execution in a Java logging library",
        "Microsoft Exchange server attacks",
        "CVE-2021-44228",
    ]:
        print(f"\nQ: {q}")
        for cve_id, vendor, product, score in search(q):
            print(f"  {score:.2f}  {cve_id}  {vendor} / {product}")