#!/usr/bin/env python3
"""Quick aggregation of Tier-3 strict re-evaluation results."""

import json

from scipy.stats import binom


def mcnemar(a_correct, b_correct):
    b = sum(1 for ac, bc in zip(a_correct, b_correct) if not ac and bc)
    c = sum(1 for ac, bc in zip(a_correct, b_correct) if ac and not bc)
    if b + c == 0:
        return 0, 0, 1.0
    p = 2.0 * binom.cdf(min(b, c), b + c, 0.5)
    return b, c, p


print("\n" + "=" * 80)
print("TIER-3 STRICT RE-EVALUATION RESULTS")
print("=" * 80)

# Load data
with open("eval/strict_tier3_predictions_canonical.json") as f:
    can_all = json.load(f)
canonical = [p for p in can_all if p.get("tier") == "tier_3"]

with open("eval/strict_tier3_predictions_heimvision.json") as f:
    hv_all = json.load(f)
heimvision = [p for p in hv_all if p.get("tier") == "tier_3"]

judge = canonical[0].get("strict_judge_model", "unknown") if canonical else "unknown"

print(f"\nJudge Model: {judge}")
print(f"Canonical Tier-3: {len(canonical)} predictions")
print(f"HeimVision Tier-3: {len(heimvision)} predictions")

# Canonical by config
print("\n[Canonical Accuracy by Configuration]")
configs = [
    ("Config A (Dense Only)", "A"),
    ("Config B (Dense+BM25)", "B"),
    ("Config C (Dense+Graph)", "C"),
    ("Config D (Tri-Modal)", "D"),
]

for cfg_full, cfg_short in configs:
    preds = [p for p in canonical if p.get("config") == cfg_full]
    if preds:
        strict_pass = sum(1 for p in preds if p.get("strict_score") == 1.0)
        legacy_pass = sum(
            1 for p in preds if p.get("score") == 1.0
        )  # Use 'score' field for legacy
        print(
            f"  Config {cfg_short}: {strict_pass}/50 strict ({100 * strict_pass / 50:.1f}%) vs {legacy_pass}/50 legacy ({100 * legacy_pass / 50:.1f}%)"
        )

# McNemar: Config A vs B
print("\n[McNemar Test: Config A vs B (N=50 queries)]")
cfg_a = [p for p in canonical if p.get("config") == "Config A (Dense Only)"]
cfg_b = [p for p in canonical if p.get("config") == "Config B (Dense+BM25)"]

if cfg_a and cfg_b:
    a_map = {p["query_id"]: p for p in cfg_a}
    b_map = {p["query_id"]: p for p in cfg_b}

    qids = sorted(set(a_map.keys()) & set(b_map.keys()))

    # Strict
    a_strict = [a_map[q]["strict_score"] == 1.0 for q in qids]
    b_strict = [b_map[q]["strict_score"] == 1.0 for q in qids]
    b_s, c_s, p_s = mcnemar(a_strict, b_strict)

    # Legacy (use 'score' field from original predictions)
    a_leg = [a_map[q].get("score", 0.0) == 1.0 for q in qids]
    b_leg = [b_map[q].get("score", 0.0) == 1.0 for q in qids]
    b_l, c_l, p_l = mcnemar(a_leg, b_leg)

    print(
        f"  STRICT:  b={b_s}, c={c_s}, p={p_s:.4f} {'✓ SIGNIFICANT' if p_s < 0.05 else '✗ NOT SIGNIFICANT'}"
    )
    print(f"    A: {sum(a_strict)}/50 ({100 * sum(a_strict) / 50:.1f}%)")
    print(f"    B: {sum(b_strict)}/50 ({100 * sum(b_strict) / 50:.1f}%)")

    print(
        f"  LEGACY:  b={b_l}, c={c_l}, p={p_l:.4f} {'✓ SIGNIFICANT' if p_l < 0.05 else '✗ NOT SIGNIFICANT'}"
    )
    print(f"    A: {sum(a_leg)}/50 ({100 * sum(a_leg) / 50:.1f}%)")
    print(f"    B: {sum(b_leg)}/50 ({100 * sum(b_leg) / 50:.1f}%)")

print("\n" + "=" * 80)
