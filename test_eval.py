import sys
import os
import time

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from rag.rag_engine import query_forensic_report_enhanced

collection = 'forensic_20260823_155125_report'
    
print(f"Using collection: {collection}")

test_queries = [
    ("How many total files were found in the image?", "5009"),
    ("How many deleted files were identified?", "54"),
    ("What are the names of some pdf files?", "taking-charge.pdf"),
    ("Was Tor browser installed on this system?", "Tor"),
    ("Is there any evidence of encryption software?", "TrueCrypt")
]

results = []

for query, expected in test_queries:
    print(f"\nEvaluating: '{query}'")
    
    # Baseline
    ans_base, _ = query_forensic_report_enhanced(collection, query, enable_fast_graph=False)
    base_text = str(ans_base)
    base_hit = expected.lower() in base_text.lower()
    
    time.sleep(4) # Avoid rate limit
    
    # GraphRAG
    ans_graph, _ = query_forensic_report_enhanced(collection, query, enable_fast_graph=True)
    graph_text = str(ans_graph)
    graph_hit = expected.lower() in graph_text.lower()
    
    time.sleep(4) # Avoid rate limit
    
    print(f"  [Baseline] Hit: {base_hit}")
    print(f"             Resp: {base_text[:100].replace(chr(10), ' ')}...")
    print(f"  [GraphRAG] Hit: {graph_hit}")
    print(f"             Resp: {graph_text[:100].replace(chr(10), ' ')}...")
    
    results.append({
        "query": query,
        "base_hit": base_hit,
        "graph_hit": graph_hit
    })

base_score = sum(1 for r in results if r["base_hit"])
graph_score = sum(1 for r in results if r["graph_hit"])

print("\n--- RESULTS ---")
print(f"Baseline Accuracy: {base_score}/{len(test_queries)} ({(base_score/len(test_queries))*100:.1f}%)")
print(f"GraphRAG Accuracy: {graph_score}/{len(test_queries)} ({(graph_score/len(test_queries))*100:.1f}%)")
