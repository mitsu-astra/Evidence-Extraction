import json
import re

with open('eval_results.json', 'r') as f:
    results = json.load(f)

baseline_scores = 0
auto_scores = 0

compact_output = []

for idx, r in enumerate(results):
    ans = r['answer']
    # Remove <think>...</think> blocks from Groq output
    ans = re.sub(r'<think>.*?</think>', '', ans, flags=re.DOTALL).strip()
    
    compact_output.append(f"Q: {r['query']}")
    compact_output.append(f"Expected: {r['expected_context']}")
    compact_output.append(f"Route: {r['route_type']}")
    compact_output.append(f"Answer: {ans[:200]}..." if len(ans) > 200 else f"Answer: {ans}")
    compact_output.append("-" * 40)

with open('compact_eval.txt', 'w') as f:
    f.write("\n".join(compact_output))

print(f"Total results parsed: {len(results)}")
print(f"Saved to compact_eval.txt")
