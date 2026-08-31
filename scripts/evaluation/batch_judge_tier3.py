#!/usr/bin/env python3
"""
Efficient batch processing of Tier-3 judgments with rate limiting and error recovery.
"""

import json
import os
import sys
import time

from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key.startswith("gsk_"):
    print("ERROR: No valid OpenAI API key found")
    sys.exit(1)

client = OpenAI(api_key=api_key)
MODEL = "gpt-4o-mini"

print(f"Using model: {MODEL}")
print("API Budget: ~$5")
print("Judge: gpt-4o-mini (independent, different from generator Llama 3.1 70B)")


def judge_single(query: str, expected: str, actual: str) -> tuple[float, str]:
    """Judge a single prediction. Returns (score, judgment)."""

    prompt = f"""You are a strict digital forensics judge. Judge ONLY whether the generated answer entails the ground-truth fact.

Ground-Truth Fact: {expected}
Generated Answer: {actual}

Output ONLY: PASS or FAIL
Do not repair, correct, or excuse the answer."""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=5,
        )

        judgment = response.choices[0].message.content.strip().upper()
        judgment = judgment.split("\n")[0].strip(".,;\"'")

        score = 1.0 if judgment == "PASS" else 0.0
        return score, judgment

    except Exception as e:
        print(f"Error: {e}")
        return 0.0, "ERROR"


def main():
    print("\n" + "=" * 80)
    print("BATCH TIER-3 JUDGMENT")
    print("=" * 80)

    # Load predictions
    print("\nLoading predictions...")
    with open("eval/raw_predictions.json", "r") as f:
        canonical = json.load(f)

    with open("eval/heimvision_raw_predictions.json", "r") as f:
        heimvision = json.load(f)

    # Filter Tier-3 only
    canonical_t3 = [p for p in canonical if p.get("tier") == "tier_3"]
    heimvision_t3 = [p for p in heimvision if p.get("tier") == "tier_3"]

    print(f"Canonical Tier-3: {len(canonical_t3)}")
    print(f"HeimVision Tier-3: {len(heimvision_t3)}")
    print(f"Total: {len(canonical_t3) + len(heimvision_t3)} predictions to judge")

    # Judge and preserve legacy scores
    print("\nJudging predictions with strict binary evaluator...")

    judgment_results = []  # Store just the new judgments
    total_t3 = len(canonical_t3) + len(heimvision_t3)

    for i, pred in enumerate(canonical_t3 + heimvision_t3):
        if (i + 1) % 10 == 0 or i == total_t3 - 1:
            print(f"  [{i + 1}/{total_t3}] {pred['query_id']} ({pred['config']})...")

        query = pred.get("query", "")
        expected = pred.get("expected", "")
        actual = pred.get("actual", "")

        score, judgment = judge_single(query, expected, actual)

        judgment_results.append(
            {
                "query_id": pred["query_id"],
                "config": pred["config"],
                "strict_score": score,
                "strict_judgment": judgment,
                "legacy_score": pred.get("score", 0.0),  # Preserve from original
            }
        )

        if i < total_t3 - 1:
            time.sleep(1.0)

    # Merge judgments back into predictions
    print("\nMerging strict judgments with original predictions...")

    judgment_map = {}
    for jr in judgment_results:
        key = (jr["query_id"], jr["config"])
        judgment_map[key] = jr

    def merge_pred(pred):
        key = (pred.get("query_id"), pred.get("config"))
        if key in judgment_map:
            jr = judgment_map[key]
            pred["strict_score"] = jr["strict_score"]
            pred["strict_judgment"] = jr["strict_judgment"]
            pred["strict_judge_model"] = MODEL
            pred["legacy_score"] = jr["legacy_score"]
        return pred

    canonical_updated = [merge_pred(p.copy()) for p in canonical]
    heimvision_updated = [merge_pred(p.copy()) for p in heimvision]

    # Save results
    print("\nSaving results...")

    with open("eval/strict_tier3_predictions_canonical.json", "w") as f:
        json.dump(canonical_updated, f, indent=2)

    with open("eval/strict_tier3_predictions_heimvision.json", "w") as f:
        json.dump(heimvision_updated, f, indent=2)

    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)

    canonical_t3_strict = [p for p in canonical_updated if p.get("tier") == "tier_3"]
    heimvision_t3_strict = [p for p in heimvision_updated if p.get("tier") == "tier_3"]

    can_pass = sum(1 for p in canonical_t3_strict if p.get("strict_score") == 1.0)
    hv_pass = sum(1 for p in heimvision_t3_strict if p.get("strict_score") == 1.0)

    print("\nStrict Tier-3 Accuracy:")
    print(
        f"  Canonical: {can_pass}/{len(canonical_t3_strict)} ({100 * can_pass / len(canonical_t3_strict):.1f}%)"
    )
    print(
        f"  HeimVision: {hv_pass}/{len(heimvision_t3_strict)} ({100 * hv_pass / len(heimvision_t3_strict):.1f}%)"
    )

    print("\nFiles saved:")
    print("  eval/strict_tier3_predictions_canonical.json")
    print("  eval/strict_tier3_predictions_heimvision.json")

    print("\nNext: Run eval/compute_tier3_statistics.py to generate final statistics")


if __name__ == "__main__":
    main()
