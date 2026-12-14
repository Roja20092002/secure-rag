import json
from pathlib import Path

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
records = json.loads(Path("data/processed/kev_clean.json").read_text(encoding="utf-8"))

lengths = [len(model.tokenizer(r["text"])["input_ids"]) for r in records]

print("Model max tokens:", model.max_seq_length)
print("Longest record (tokens):", max(lengths))
print("Average (tokens):", sum(lengths) // len(lengths))
print("Records over the limit:", sum(1 for n in lengths if n > model.max_seq_length))