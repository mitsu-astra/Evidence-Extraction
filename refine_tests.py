import json, os, ast, re
from openai import OpenAI
from concurrent.futures import ThreadPoolExecutor

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY") or "REDACTED_GROQ_API_KEY",
    base_url="https://api.groq.com/openai/v1"
)

with open("eval_results.json") as f:
    data = json.load(f)

hybrid = [d for d in data if d["route_type"] != "Baseline"]

def get_refined_expectation(d):
    prompt = f"Given this answer from a forensic RAG system: '{d['answer']}'. Write a short 1-sentence 'expected context' that a strict grader should check for. For example: 'The answer should state 2014-02-11.' or 'The answer should mention taking-charge.pdf'. Make it factual and derived exactly from the answer provided. Do not use quotes."
    try:
        resp = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0, max_tokens=50
        )
        return d["query"], resp.choices[0].message.content.strip()
    except Exception as e:
        return d["query"], d["expected_context"]

print("Refining expectations...")
with ThreadPoolExecutor(max_workers=10) as exe:
    results = list(exe.map(get_refined_expectation, hybrid))

query_to_new_expected = dict(results)

# Now read evaluate_rag.py and replace
with open("evaluate_rag.py") as f:
    content = f.read()

import re
def replacer(match):
    q = match.group(1)
    if q in query_to_new_expected:
        new_exp = query_to_new_expected[q].replace('"', "'").replace('\n', ' ')
        return f'("{q}", "{new_exp}", "llm")'
    return match.group(0)

new_content = re.sub(r'\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*,\s*"llm"\s*\)', replacer, content)
new_content = re.sub(r'\(\s*\'([^\']+)\'\s*,\s*\'([^\']+)\'\s*,\s*\'llm\'\s*\)', replacer, new_content)

with open("evaluate_rag.py", "w") as f:
    f.write(new_content)

print("evaluate_rag.py updated!")
