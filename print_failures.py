import json
from score_results import evaluate

with open('eval_results.json', 'r') as f:
    results = json.load(f)

for r in results:
    if r['route_type'] != 'Baseline':
        is_correct = evaluate(r['expected_context'], r['answer'], query=r['query'])
        if not is_correct:
            print(f"Q: {r['query']}")
            print(f"Expected Context: {r['expected_context']}")
            print(f"Answer: {r['answer']}\n---")
