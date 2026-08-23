import re

with open("backend/web/forensic_web_app.py", "r") as f:
    content = f.read()

bad_pattern = r"        try:\n                query,\n                top_k=top_k,\n                use_llm=use_llm,\n                chat_history=chat_history,\n            \)  # type: ignore\[misc\]\n        except Exception as rag_err:"

good_code = """        chat_id = (data.get('chat_id') or '').strip()
        if not chat_id:
            chat_id = str(uuid.uuid4())
        chat_history = rag_chat_sessions.get(chat_id, [])

        try:
            from backend.rag.rag_engine import query_forensic_report_enhanced
            ans, meta = query_forensic_report_enhanced(
                collection_name,
                query,
                top_k=top_k,
                enable_fast_graph=use_graph_rag,
            )
            result = {
                "answer": ans,
                "context": meta.get("context_chunks", []),
                "collection": collection_name,
                "rejected": meta.get("rejected", False)
            }
        except Exception as rag_err:"""

new_content = re.sub(bad_pattern, good_code, content)

with open("backend/web/forensic_web_app.py", "w") as f:
    f.write(new_content)
