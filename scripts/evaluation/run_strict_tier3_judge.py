#!/usr/bin/env python3
"""
Execute strict Tier-3 re-evaluation on all 60 queries (50 canonical + 10 HeimVision).
Uses OpenAI (o2-mini or available model) as independent judge (different family from Groq generator).
Groq is used as fallback if OpenAI unavailable.
"""

import json
import os
import sys

from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

load_dotenv()

from eval.strict_tier3_judge import StrictTier3Judge


def main():
    """Main entry point: Re-evaluate all Tier-3 predictions with strict judge."""

    print("=" * 80)
    print("STRICT TIER-3 RE-EVALUATION WITH INDEPENDENT JUDGE (o2-mini)")
    print("=" * 80)

    # Initialize judge
    print("\n[Step 1] Initializing strict binary judge...")
    judge = StrictTier3Judge(judge_model="auto")  # Auto-select: OpenAI > Groq > Gemini
    print(f"Judge Model Family: {judge.model_family}")
    print(f"Judge Model: {judge.model_used}")
    print("Temperature: 0.0 (deterministic)")
    print("Max Tokens: 10 (binary response only)")

    if "OpenAI" in judge.model_family:
        print(
            "\n✓ Using OpenAI for independent judgment (different family from Groq generator)."
        )
    elif "Groq" in judge.model_family:
        print(
            "\n⚠ OpenAI unavailable; using Groq (same provider as generator, NOT independent)."
        )
        print("⚠ This will be documented as a constraint in paper.")

    # Load predictions
    print("\n[Step 2] Loading predictions...")
    with open("eval/raw_predictions.json", "r") as f:
        canonical_preds = json.load(f)
    print(f"✓ Loaded {len(canonical_preds)} canonical predictions")

    with open("eval/heimvision_raw_predictions.json", "r") as f:
        heimvision_preds = json.load(f)
    print(f"✓ Loaded {len(heimvision_preds)} HeimVision predictions")

    # Judge predictions
    print("\n[Step 3] Applying strict Tier-3 judge...")
    print("(This may take several minutes due to API rate limits...)")
    canonical_updated = judge.judge_batch(canonical_preds)
    heimvision_updated = judge.judge_batch(heimvision_preds)

    # Save updated predictions
    print("\n[Step 4] Saving strict judgments...")
    with open("eval/strict_tier3_predictions_canonical.json", "w") as f:
        json.dump(canonical_updated, f, indent=2)
    print("✓ Saved to eval/strict_tier3_predictions_canonical.json")

    with open("eval/strict_tier3_predictions_heimvision.json", "w") as f:
        json.dump(heimvision_updated, f, indent=2)
    print("✓ Saved to eval/strict_tier3_predictions_heimvision.json")

    # Summary statistics
    print("\n[Step 5] Summary Statistics...")
    print("=" * 80)

    canonical_tier3 = [p for p in canonical_updated if p.get("tier") == "tier_3"]
    heimvision_tier3 = [p for p in heimvision_updated if p.get("tier") == "tier_3"]

    print("\nTier-3 Query Coverage:")
    print(f"  Canonical (50 queries × 4 configs): {len(canonical_tier3)} predictions")
    print(f"  HeimVision (10 queries × 4 configs): {len(heimvision_tier3)} predictions")
    print(
        f"  TOTAL: {len(canonical_tier3) + len(heimvision_tier3)} Tier-3 predictions evaluated"
    )

    # Strict accuracy by dataset
    canonical_pass = sum(1 for p in canonical_tier3 if p["strict_score"] == 1.0)
    heimvision_pass = sum(1 for p in heimvision_tier3 if p["strict_score"] == 1.0)

    print("\nStrict Tier-3 Accuracy by Dataset:")
    print(
        f"  Canonical: {canonical_pass}/{len(canonical_tier3)} ({100 * canonical_pass / len(canonical_tier3):.1f}%)"
    )
    print(
        f"  HeimVision: {heimvision_pass}/{len(heimvision_tier3)} ({100 * heimvision_pass / len(heimvision_tier3):.1f}%)"
    )

    # Accuracy by config (canonical only, for McNemar)
    configs = [
        "Config A (Dense Only)",
        "Config B (Dense+BM25)",
        "Config C (Dense+Graph)",
        "Config D (Tri-Modal)",
    ]
    config_names = ["Config A", "Config B", "Config C", "Config D"]

    print("\nStrict Tier-3 Accuracy by Configuration (Canonical N=50):")
    for cfg, cfg_name in zip(configs, config_names):
        cfg_preds = [p for p in canonical_tier3 if p.get("config") == cfg]
        cfg_pass = sum(1 for p in cfg_preds if p["strict_score"] == 1.0)
        if cfg_preds:
            print(
                f"  {cfg_name}: {cfg_pass}/{len(cfg_preds)} ({100 * cfg_pass / len(cfg_preds):.1f}%)"
            )

    # Judge model metadata
    print("\nJudge Model Metadata (for reproducibility):")
    print(f"  Model: {judge.model_used}")
    print(f"  Provider: {judge.model_family}")
    print("  Temperature: 0.0")
    print("  Max Tokens: 10")
    print("  Prompt: Strict binary PASS/FAIL, proposition entailment evaluation")
    print("  Retry Logic: 3 attempts with exponential backoff on errors")

    print("\n" + "=" * 80)
    print("STRICT TIER-3 RE-EVALUATION COMPLETE")
    print("=" * 80)

    return {
        "canonical_preds": canonical_updated,
        "heimvision_preds": heimvision_updated,
        "judge_model": judge.model_used,
        "judge_family": judge.model_family,
    }


if __name__ == "__main__":
    main()
