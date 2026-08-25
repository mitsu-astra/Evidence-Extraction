import sys, os
from backend.rag.rag_engine import _get_router_client, _ROUTER_MODEL, classify_query_intent, _llm_model
print("Router model:", _ROUTER_MODEL)
print("LLM model:", _llm_model)
try:
    print(classify_query_intent("test query"))
except Exception as e:
    print("Error:", e)
