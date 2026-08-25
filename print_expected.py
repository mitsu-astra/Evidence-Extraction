import json
with open('eval_results.json', 'r') as f:
    results = json.load(f)
for r in results:
    if r['route_type'] != 'Baseline' and "truecrypt present" in r['expected_context'].lower():
        print(f"Q: {r['query']} \nE: {r['expected_context']}\nA: {r['answer']}")
