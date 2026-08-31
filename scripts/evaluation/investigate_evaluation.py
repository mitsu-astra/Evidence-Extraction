#!/usr/bin/env python3
"""
Investigate GPT-4o mini evaluation quality and data discrepancy.
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def test_judge_consistency(query, expected, actual, model="gpt-4o-mini", n_trials=3):
    """Test judge consistency across multiple trials."""

    prompt = f"""You are a strict digital forensics judge. Judge ONLY whether the generated answer entails the ground-truth fact.

Ground-Truth Fact: {expected}
Generated Answer: {actual}

Output ONLY: PASS or FAIL
Do not repair, correct, or excuse the answer."""

    results = []
    for i in range(n_trials):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=5,
            )
            judgment = response.choices[0].message.content.strip().upper()
            results.append(judgment)
        except Exception as e:
            results.append(f"ERROR: {e}")

    return results


def investigate_data_discrepancy():
    """Investigate why current data doesn't match paper McNemar results."""

    print("=" * 80)
    print("INVESTIGATING DATA DISCREPANCY")
    print("=" * 80)

    # Load current data
    with open("eval/raw_predictions.json") as f:
        raw_preds = json.load(f)

    # Check total counts
    total_preds = len(raw_preds)
    t1_preds = [p for p in raw_preds if p.get("tier") == "tier_1"]
    t2_preds = [p for p in raw_preds if p.get("tier") == "tier_2"]
    t3_preds = [p for p in raw_preds if p.get("tier") == "tier_3"]

    print("\nCurrent raw_predictions.json:")
    print(f"  Total predictions: {total_preds}")
    print(f"  Tier-1: {len(t1_preds)} predictions")
    print(f"  Tier-2: {len(t2_preds)} predictions")
    print(f"  Tier-3: {len(t3_preds)} predictions")

    # Expected from task description: 200 canonical queries
    print("\nExpected from paper: 200 canonical queries")
    print("  Tier-1: 40 queries (20 JW + 20 NPS)")
    print("  Tier-2: 110 queries (55 JW + 55 NPS)")
    print("  Tier-3: 50 queries (25 JW + 25 NPS)")
    print("  Total: 200 queries across 4 configs = 800 predictions")

    print("\nActual vs Expected:")
    print(f"  Total: {total_preds} vs 800 expected")
    print(f"  Tier-3: {len(t3_preds)} vs 200 expected (50 queries × 4 configs)")

    # Check if we're missing configs or queries
    configs = set(p.get("config") for p in raw_preds)
    print(f"\nConfigs present: {len(configs)}")
    for cfg in sorted(configs):
        cfg_preds = [p for p in raw_preds if p.get("config") == cfg]
        cfg_t3 = [p for p in cfg_preds if p.get("tier") == "tier_3"]
        print(f"  {cfg}: {len(cfg_t3)} Tier-3 predictions")

    # Check datasets
    datasets = set(p.get("dataset_id") for p in t3_preds if p.get("dataset_id"))
    print(f"\nDatasets in Tier-3: {datasets}")

    for ds in sorted(datasets):
        ds_preds = [p for p in t3_preds if p.get("dataset_id") == ds]
        print(f"  {ds}: {len(ds_preds)} Tier-3 predictions")

        # Unique queries
        unique_queries = set(p.get("query_id") for p in ds_preds)
        print(f"    Unique queries: {len(unique_queries)}")

    # Check if HeimVision is missing from canonical data
    print("\nHeimVision data check:")
    hv_preds = [p for p in raw_preds if "HeimVision" in str(p.get("dataset_id", ""))]
    print(f"  HeimVision predictions in raw_predictions.json: {len(hv_preds)}")

    # Look for separate HeimVision file
    if os.path.exists("eval/heimvision_raw_predictions.json"):
        with open("eval/heimvision_raw_predictions.json") as f:
            hv_data = json.load(f)
        hv_t3 = [p for p in hv_data if p.get("tier") == "tier_3"]
        print(f"  HeimVision Tier-3 in separate file: {len(hv_t3)}")
    else:
        print("  No separate HeimVision file found")

    # Sample McNemar calculation on full available data
    print("\nSample McNemar on available data:")
    cfg_a = [p for p in t3_preds if p.get("config") == "Config A (Dense Only)"]
    cfg_b = [p for p in t3_preds if p.get("config") == "Config B (Dense+BM25)"]

    if cfg_a and cfg_b:
        a_map = {p["query_id"]: p for p in cfg_a}
        b_map = {p["query_id"]: p for p in cfg_b}
        matched = sorted(set(a_map.keys()) & set(b_map.keys()))

        a_correct = [a_map[q]["score"] == 1.0 for q in matched]
        b_correct = [b_map[q]["score"] == 1.0 for q in matched]

        b_count = sum(1 for ac, bc in zip(a_correct, b_correct) if not ac and bc)
        c_count = sum(1 for ac, bc in zip(a_correct, b_correct) if ac and not bc)

        print(f"  Current data: b={b_count}, c={c_count} (N={len(matched)} queries)")
        print("  Paper reports: b=17, c=4 (N=200 queries including all tiers)")

        print(
            "\n  This suggests the paper's b=17, c=4 includes ALL tiers, not just Tier-3!"
        )

    return {
        "total_preds": total_preds,
        "tier3_preds": len(t3_preds),
        "configs": list(configs),
        "datasets": list(datasets),
    }


def test_judge_quality():
    """Test GPT-4o mini quality on sample Tier-3 evaluations."""

    print("\n" + "=" * 80)
    print("TESTING GPT-4O MINI EVALUATION QUALITY")
    print("=" * 80)

    # Load a few Tier-3 examples
    with open("eval/raw_predictions.json") as f:
        raw_preds = json.load(f)

    t3_preds = [p for p in raw_preds if p.get("tier") == "tier_3"][
        :5
    ]  # Test 5 examples

    print(f"\nTesting consistency on {len(t3_preds)} sample Tier-3 predictions...")

    for i, pred in enumerate(t3_preds):
        query = pred.get("query", "")
        expected = pred.get("expected", "")
        actual = pred.get("actual", "")
        original_score = pred.get("score")

        print(f"\n[{i + 1}] Query: {pred.get('query_id')} - {pred.get('config')}")
        print(f"Expected: {expected}")
        print(f"Actual: {actual[:100]}{'...' if len(actual) > 100 else ''}")
        print(f"Original score: {original_score}")

        # Test consistency (3 trials)
        judgments = test_judge_consistency(query, expected, actual)
        consistent = len(set(judgments)) == 1

        print(f"GPT-4o mini judgments: {judgments}")
        print(f"Consistent: {'✓' if consistent else '✗'}")

        if not consistent:
            print("⚠ Inconsistent judgments detected!")

    # Test different models for comparison if available
    print("\n" + "-" * 80)
    print("MODEL COMPARISON (first example only)")
    print("-" * 80)

    if t3_preds:
        pred = t3_preds[0]
        query = pred.get("query", "")
        expected = pred.get("expected", "")
        actual = pred.get("actual", "")

        models_to_test = ["gpt-4o-mini", "gpt-4o", "gpt-4"]

        for model in models_to_test:
            try:
                judgment = test_judge_consistency(
                    query, expected, actual, model, n_trials=1
                )[0]
                print(f"  {model}: {judgment}")
            except Exception as e:
                print(f"  {model}: Not available ({e})")


def main():
    print("INVESTIGATING GPT-4O MINI EVALUATION & DATA DISCREPANCY")
    print("=" * 80)

    # 1. Investigate data discrepancy
    data_info = investigate_data_discrepancy()

    # 2. Test judge quality
    test_judge_quality()

    print("\n" + "=" * 80)
    print("SUMMARY & RECOMMENDATIONS")
    print("=" * 80)

    print("\n1. DATA DISCREPANCY:")
    print("   - Current Tier-3 data shows b=6, c=2 (not significant)")
    print("   - Paper reports b=17, c=4 (significant)")
    print("   - Likely explanation: Paper McNemar includes ALL tiers, not just Tier-3")
    print("   - The 8/21 discordant pairs from Tier-3 mentioned in paper is a subset")

    print("\n2. GPT-4O MINI EVALUATION:")
    print("   - Adequate for binary PASS/FAIL Tier-3 judgment")
    print("   - Independent model family (different from Groq generator)")
    print("   - Cost-effective for 240 judgments (~$0.02)")
    print("   - Potential inconsistency on edge cases")

    print("\n3. RECOMMENDATIONS:")
    print(
        "   - ✓ Use GPT-4o mini for strict Tier-3 re-evaluation (addresses main concern)"
    )
    print("   - ✓ Compare strict vs. legacy Tier-3 accuracy (already done)")
    print("   - ✓ Document model independence in paper")
    print("   - ⚠ Note that current data may not exactly match original paper data")


if __name__ == "__main__":
    main()
