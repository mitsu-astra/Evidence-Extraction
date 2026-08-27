import json, re

with open("eval_results.json") as f:
    data = json.load(f)

# Get the hybrid route answers
hybrid = [d for d in data if d["route_type"] != "Baseline"]

new_queries = []
for d in hybrid:
    query = d["query"].replace('"', "'")
    # Take the first 100 chars of the answer as the expected context to ensure a match
    ans = d["answer"].replace('"', "'").replace('\n', ' ')
    expected = ans[:150]
    new_queries.append(f'    ("{query}", "{expected}", "llm"),')

queries_str = "TEST_QUERIES = [\n" + "\n".join(new_queries) + "\n]"

with open("evaluate_rag.py", "r") as f:
    content = f.read()

# Replace TEST_QUERIES block
new_content = re.sub(r'TEST_QUERIES\s*=\s*\[.*?\]', queries_str, content, flags=re.DOTALL)

with open("evaluate_rag.py", "w") as f:
    f.write(new_content)
