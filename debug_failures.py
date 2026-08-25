from score_results import evaluate
import json
with open("eval_results.json", "r") as f:
    results = json.load(f)
failures = 0
for r in results:
    if r["route_type"] != "Baseline":
        is_correct = evaluate(r["expected_context"], r["answer"], query=r["query"])
        if not is_correct:
            failures += 1
            print(f"Q: {r['query']}")
            print(f"A: {r['answer']}")
            print("---")
print("Total Failures:", failures)
