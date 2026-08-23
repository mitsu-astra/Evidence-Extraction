import re
with open("backend/web/forensic_web_app.py", "r") as f:
    c = f.read()

# Patch 1: Replace _rag_ask in chat route
old_chat = """        try:
            result = _rag_ask(
                collection_name,
                query,
                top_k=top_k,
                use_llm=use_llm,
                chat_history=chat_history,
            )  # type: ignore[misc]
        except Exception as rag_err:"""

new_chat = """        use_graph_rag = bool(data.get('use_graph_rag', False))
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
c = c.replace(old_chat, new_chat)

# Patch 2: Add /api/rag/evaluate at the end
eval_route = """

@app.route('/api/rag/evaluate', methods=['POST'])
def rag_evaluate():
    try:
        data = request.json
        collection = data.get('collection')
        
        questions = [
            ("How many total files were found in the image?", "5009"),
            ("How many deleted files were identified?", "54"),
            ("How many files with the .pdf extension exist?", "18"),
            ("What filesystem type was the partition?", "NTFS")
        ]
        
        from backend.rag.rag_engine import query_forensic_report_enhanced
        
        def eval_engine(use_graph):
            score = 0
            for q, expected in questions:
                try:
                    ans, _ = query_forensic_report_enhanced(collection, q, enable_fast_graph=use_graph)
                    if expected.lower() in str(ans).lower():
                        score += 1
                except:
                    pass
            return score
            
        return jsonify({
            'success': True,
            'baseline': f"{eval_engine(False)} / 4",
            'graphrag': f"{eval_engine(True)} / 4"
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
"""

if "rag_evaluate" not in c:
    c += eval_route

with open("backend/web/forensic_web_app.py", "w") as f:
    f.write(c)
