import json
import os
import re
import sys

# Ensure we can import rag_engine components
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend", "rag"))
try:
    from backend.rag.rag_engine import _get_chroma
except ImportError:
    # If fails, mock it or load direct
    pass

import chromadb

client = chromadb.PersistentClient(path="./chromadb_store")
collection = client.get_collection("forensic_forensic_eval_jimmywilson")

with open("evaluate_rag.py", "r") as f:
    text = f.read()

# Extract queries: ("Query", "Expected context", "eval_type")
matches = re.findall(
    r"\(\s*[\"\']([^\"\']+)[\"\']\s*,\s*[\"\']([^\"\']+)[\"\']\s*,\s*[\"\']([^\"\']+)[\"\']\s*\)",
    text,
)

dataset = []
for idx, (query, expected, eval_type) in enumerate(matches):
    # Determine Tier
    tier = "tier_1"
    if any(
        kw in query.lower()
        for kw in ["how many", "count", "total", "average", "size", "sum"]
    ):
        tier = "tier_1"
    elif any(
        kw in query.lower() for kw in ["hash", "sha-256", "path", "extension", "named"]
    ):
        tier = "tier_2"
    else:
        tier = "tier_3"

    # To find relevant chunks, we query ChromaDB and check if the chunk text contains the expected context.
    # We do a broad retrieve and filter.
    results = collection.query(query_texts=[expected], n_results=50)

    relevant_ids = []
    if results and results["documents"] and results["ids"]:
        for i, doc in enumerate(results["documents"][0]):
            chunk_id = results["ids"][0][i]
            # Since expected strings were truncated, we check if the truncated expected string is in the doc.
            if expected.lower() in doc.lower():
                relevant_ids.append(chunk_id)

    # If still none found, do a more aggressive token search
    if not relevant_ids:
        tokens = [t for t in expected.lower().split() if len(t) > 3]
        for i, doc in enumerate(results["documents"][0]):
            chunk_id = results["ids"][0][i]
            if tokens and all(tok in doc.lower() for tok in tokens[:3]):
                relevant_ids.append(chunk_id)

    # We create the structure
    dataset.append(
        {
            "id": f"Q{idx + 1:03d}",
            "tier": tier,
            "query": query,
            "ground_truth_facts": [expected],  # we'll refine this for F1
            "relevant_chunk_ids": relevant_ids,
        }
    )

# Ensure we have 100
print(f"Extracted {len(dataset)} queries.")

os.makedirs("eval", exist_ok=True)
with open("eval/benchmark_dataset.json", "w") as f:
    json.dump(dataset, f, indent=2)
print("Saved to eval/benchmark_dataset.json")
