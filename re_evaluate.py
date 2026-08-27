import json, os
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY") or "REDACTED_GROQ_API_KEY",
    base_url="https://api.groq.com/openai/v1"
)

with open("eval_results.json") as f:
    data = json.load(f)

baseline = [d for d in data if d["route_type"] == "Baseline"]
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
        return "YES" in resp.choices[0].message.content.upper()
    except Exception as e:
        return False

with ThreadPoolExecutor(max_workers=10) as exe:
    b_scores = list(exe.map(score_item, baseline))
    h_scores = list(exe.map(score_item, hybrid))

b_c = sum(b_scores)
h_c = sum(h_scores)

print(f"Baseline LLM Judge: {b_c}/{len(baseline)} ({(b_c/len(baseline))*100:.1f}%)")
print(f"Hybrid LLM Judge: {h_c}/{len(hybrid)} ({(h_c/len(hybrid))*100:.1f}%)")
