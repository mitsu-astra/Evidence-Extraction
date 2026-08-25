from evaluate_rag import configure_llm
from backend.rag.rag_engine import _llm_client, _get_llm, _get_router_client
import os

configure_llm(
    api_key=os.getenv("GROQ_API_KEY") or os.getenv("GOOGLE_AI_KEY"),
    base_url="https://api.groq.com/openai/v1",
    model=os.getenv("LLM_MODEL", "gemini-3.6-flash")
)
print("LLM Client Base URL:", _get_llm().base_url)
print("Router Client Base URL:", _get_router_client().base_url)
