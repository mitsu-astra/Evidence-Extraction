import sys
from backend.rag.rag_engine import retrieve_context
print(retrieve_context("forensic_forensic_eval_jimmywilson", "Are there any encrypted files?", top_k=5))
