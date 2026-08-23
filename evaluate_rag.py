import os
import json
import time
from dotenv import load_dotenv
load_dotenv()
import sys

# Ensure we're running from the backend directory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend", "rag"))
from backend.rag.rag_engine import (
    configure_llm, 
    vectorize_and_store,
    query_forensic_report_enhanced,
)

# 4 Realistic queries based on the Jimmy Wilson E01 report
TEST_QUERIES = [
    ("How many total files were found in the image?", "5009"),
    ("How many deleted files were identified?", "54"),
    ("How many files with the .pdf extension exist?", "18"),
    ("What filesystem type was the partition?", "NTFS"),
]

def run_evaluation(collection_name: str, enable_hybrid: bool = False, enable_fast_graph: bool = False):
    print(f"\n{'='*60}")
    print(f"RUNNING EVALUATION (Hybrid: {enable_hybrid} | GraphRAG: {enable_fast_graph})")
    print(f"{'='*60}")
    
    total_latency = 0
    correct_retrievals = 0
    
    for query, expected_substring in TEST_QUERIES:
        start_time = time.time()
        
        answer, metadata = query_forensic_report_enhanced(
            collection_name, 
            query, 
            top_k=10, 
            enable_rewriting=enable_hybrid and not enable_fast_graph, 
            enable_verification=enable_hybrid and not enable_fast_graph,
            enable_fast_graph=enable_fast_graph
        )
        latency = time.time() - start_time
        total_latency += latency
        
        # Scoring Calculation Logic
        print(f"Q: {query}")
        print(f"A: {answer.strip()}")
        
        is_correct = expected_substring.lower() in answer.lower()
        if is_correct:
            correct_retrievals += 1
            
        print(f"---")
        print(f"[SCORING CALCULATION]:")
        print(f"1. Expected Fact (Substring): '{expected_substring}'")
        print(f"2. Found in Answer: {is_correct}")
        print(f"3. Query Latency: {latency:.2f} seconds")
        print(f"Result: {'✅ PASSED' if is_correct else '❌ FAILED'}\n")
        
    avg_latency = total_latency/len(TEST_QUERIES)
    print(f"Summary -> Accuracy: {correct_retrievals}/{len(TEST_QUERIES)} | Avg Latency: {avg_latency:.2f}s")
    return correct_retrievals

def main():
    configure_llm(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url=os.getenv("GROQ_BASE_URL"),
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
    )
    
    report_path = "forensic_report_advanced.json"
    print(f"Loading REAL forensic report: {report_path}")
    
    try:
        with open(report_path, "r", encoding="utf-8") as f:
            real_report = json.load(f)
    except Exception as e:
        print(f"Failed to load real report: {e}")
        return

    # Bypass vectorization since the database already exists
    collection_name = "forensic_forensic_eval_jimmywilson"
    print("Bypassing PyTorch embedding since database already exists...")
    
    print("\n" + "#"*60)
    print("EVALUATION METHODOLOGY: SUBSTRING FACT-CHECKING")
    print("For each query, the script asks the RAG Engine.")
    print("If the required factual data point (e.g., '5009' total files)")
    print("exists in the final LLM string, it gets a 1. Else 0.")
    print("#"*60)

    # Baseline evaluates semantic search WITHOUT the rewrite/verify agents
    run_evaluation(collection_name, enable_hybrid=False, enable_fast_graph=False)
    
    # Enhanced evaluates full Hybrid Search + Rewrite + Verify layers
    run_evaluation(collection_name, enable_hybrid=True, enable_fast_graph=False)
    
    # GraphRAG evaluates Fast Single-Pass generation + Global Graph Injection
    run_evaluation(collection_name, enable_hybrid=True, enable_fast_graph=True)

if __name__ == "__main__":
    main()
