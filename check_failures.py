import json
from score_results import evaluate

with open('eval_results.json', 'r') as f:
    results = json.load(f)

print("=== BASELINE FAILURES ===")
for r in results:
    if r['route_type'] == 'Baseline':
        if not evaluate(r['expected_context'], r['answer']):
            print(f"FAILED Q: {r['query']}")
            print(f"EXPECTED (raw): {r['expected_context']}")
            print(f"ANSWER   (raw): {r['answer']}")
            print("---")

print("\n=== AUTO-ROUTED FAILURES ===")
for r in results:
    if r['route_type'] != 'Baseline':
        if not evaluate(r['expected_context'], r['answer']):
            print(f"FAILED Q: {r['query']}")
            print(f"EXPECTED (raw): {r['expected_context']}")
            print(f"ANSWER   (raw): {r['answer']}")
            print("---")
