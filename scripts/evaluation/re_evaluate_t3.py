import json
import os
import sys
import time

from dotenv import load_dotenv
from scipy.stats import binomtest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)

load_dotenv()

import os

from openai import OpenAI


def llm_judge_with_retry(claim, answer):
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)

    prompt = f"""You are a strict, impartial digital forensics judge.

Ground-truth claim:
"{claim}"

System answer:
"{answer}"

Evaluation Rubric:
- Output strictly PASS if the System Answer fully entails the Ground-Truth Claim without missing information, hallucinating, or providing partial paths/identifiers.
- Output strictly FAIL if the System Answer is missing information, hallucinates, provides partial paths/identifiers, or is otherwise inaccurate. Do not attempt to repair or excuse minor inaccuracies.

Output strictly one word: PASS or FAIL."""

    max_retries = 6
    for attempt in range(max_retries):
        try:
            # Throttle to respect 15 RPM limit (1 request every 4 seconds)
            time.sleep(4.1)
            response = client.chat.completions.create(
                model="o4-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=10,
            )
            result = response.choices[0].message.content.strip().upper()
            result = result.strip(".,;\"'")
            if result == "PASS":
                return 1.0
            return 0.0
        except Exception as e:
            err_str = str(e)
            if "429" in err_str:
                wait_time = (2**attempt) * 5
                print(
                    f"Rate limited (429). Retrying in {wait_time}s... ({attempt + 1}/{max_retries})",
                    flush=True,
                )
                time.sleep(wait_time)
            else:
                print(f"Judge error: {e}", flush=True)
                return 0.0
    return 0.0


def re_evaluate():
    print("Loading predictions...")

    with open("eval/raw_predictions.json", "r") as f:
        canonical_preds = json.load(f)

    with open("eval/heimvision_raw_predictions.json", "r") as f:
        heimvision_preds = json.load(f)

    print(
        "Re-evaluating Tier 3 queries using strict binary judge (Gemini 3.5 Flash)..."
    )

    def process_predictions(preds):
        updated_preds = []
        for i, p in enumerate(preds):
            if p["tier"] == "tier_3" or p["tier"] == "Tier 3":
                claim = p["expected"]
                answer = p["actual"]
                new_score = llm_judge_with_retry(claim, answer)
                p["score"] = new_score
                if "is_correct" in p:
                    p["is_correct"] = bool(new_score)
                print(f"[{i + 1}/{len(preds)}] Tier-3 Query re-evaluated.")
            updated_preds.append(p)
        return updated_preds

    print("Processing Canonical subset...")
    canonical_updated = process_predictions(canonical_preds)
    print("Processing HeimVision subset...")
    heimvision_updated = process_predictions(heimvision_preds)

    with open("eval/raw_predictions.json", "w") as f:
        json.dump(canonical_updated, f, indent=2)

    with open("eval/heimvision_raw_predictions.json", "w") as f:
        json.dump(heimvision_updated, f, indent=2)

    scores_A = {}
    scores_B = {}

    for p in canonical_updated:
        config = p["config"]
        qid = p["query_id"]
        if config.startswith("Config A"):
            scores_A[qid] = p["score"]
        elif config.startswith("Config B"):
            scores_B[qid] = p["score"]

    matched_qids = sorted(list(set(scores_A.keys()).intersection(set(scores_B.keys()))))

    print(
        f"\nRecalculating McNemar Test for Config A vs Config B on {len(matched_qids)} canonical queries."
    )

    outcomes_a = [scores_A[q] for q in matched_qids]
    outcomes_b = [scores_B[q] for q in matched_qids]

    b = sum(1 for x, y in zip(outcomes_a, outcomes_b) if x == 0 and y == 1)
    c = sum(1 for x, y in zip(outcomes_a, outcomes_b) if x == 1 and y == 0)

    if b + c == 0:
        p_value = 1.0
    else:
        p_value = float(
            binomtest(min(b, c), b + c, 0.5, alternative="two-sided").pvalue
        )

    print("=== McNemar Test Results (Canonical N=200) ===")
    print(f"b (Config B correct, Config A incorrect): {b}")
    print(f"c (Config A correct, Config B incorrect): {c}")
    print(f"p-value: {p_value}")


if __name__ == "__main__":
    re_evaluate()
