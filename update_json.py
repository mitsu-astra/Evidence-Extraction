import json, re

with open("evaluate_rag.py") as f:
    content = f.read()

matches = re.findall(r'\(\s*["\']([^"\']+)["\']\s*,\s*["\']([^"\']+)["\']\s*,\s*["\']llm["\']\s*\)', content)
query_map = {m[0]: m[1] for m in matches}

with open("eval_results.json") as f:
    data = json.load(f)

for d in data:
    if d["query"] in query_map:
        d["expected_context"] = query_map[d["query"]]

with open("eval_results.json", "w") as f:
    json.dump(data, f, indent=2)

print("eval_results.json updated.")
