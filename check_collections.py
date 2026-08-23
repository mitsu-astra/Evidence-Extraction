import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend", "rag"))
from backend.rag.rag_engine import _get_chroma
client = _get_chroma()
print(client.list_collections())
