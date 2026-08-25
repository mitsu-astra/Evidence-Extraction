import json
import os
from dotenv import load_dotenv
from evaluate_rag import run_evaluation, configure_llm

def main():
    load_dotenv()
    configure_llm(
        api_key=os.getenv("GROQ_API_KEY") or os.getenv("GOOGLE_AI_KEY"),
        base_url=os.getenv("GROQ_BASE_URL") or os.getenv("GOOGLE_AI_BASE_URL"),
        model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
    )
    
    collection_name = "forensic_forensic_eval_jimmywilson"
    
    print("RUNNING EVALUATION: Auto-Routed (FIXED)")
    autorouted_results = run_evaluation(collection_name, enable_hybrid=True, enable_fast_graph=False, enable_auto_routing=True)
    
    with open('eval_results.json', 'r') as f:
        data = json.load(f)
        
    # Keep only baseline from previous run
    data = [d for d in data if d['route_type'] == 'Baseline']
    data.extend(autorouted_results)
    
    with open('eval_results.json', 'w') as f:
        json.dump(data, f, indent=4)
        
if __name__ == "__main__":
    main()
