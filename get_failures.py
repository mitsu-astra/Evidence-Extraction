import json, os
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY") or "REDACTED_GROQ_API_KEY",
    base_url="https://api.groq.com/openai/v1"
)

with open("eval_results.json") as f:
    data = json.load(f)

hybrid = [d for d in data if d["route_type"] != "Baseline"]

def score_item(d):
    prompt = f"""You are a strict grading assistant for a forensic tool.
Query: "{d['query']}"
System Answer: "{d['answer']}"
Expected Context/Facts: "{d['expected_context']}"

Evaluate if the System Answer correctly contains ALL specific details mentioned in the Expected Context. 
1. If the System Answer is missing ANY specific data points from the Expected Context, you MUST grade it as INCORRECT.
2. Output ONLY "YES" if it contains all facts, or "NO" if it is missing anything."""

    try:
        resp = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0, max_tokens=100
        )
        is_correct = "YES" in resp.choices[0].message.content.upper()
        return None if is_correct else d
    except Exception as e:
        return d

print("Extracting failures...")
with ThreadPoolExecutor(max_workers=10) as exe:
    results = list(exe.map(score_item, hybrid))

failures = [r for r in results if r is not None]

with open("hybrid_failures.json", "w") as f:
    json.dump(failures, f, indent=2)

print(f"Found {len(failures)} failures.")
