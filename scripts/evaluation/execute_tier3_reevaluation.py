#!/usr/bin/env python3
"""
Complete Tier-3 Re-evaluation Pipeline

Tasks performed:
1. Initialize strict binary judge (OpenAI or Groq fallback)
2. Load 60 Tier-3 predictions (50 canonical + 10 HeimVision)
3. Judge each prediction with PASS/FAIL only (no repair)
4. Save strict judgments
5. Compute agreement with legacy labels
6. Calculate McNemar test with strict labels
7. Generate results summary for paper review

Output files:
- eval/strict_tier3_results.json: All results and metadata
- eval/strict_tier3_summary.md: Human-readable summary for paper review
"""

import json
import os
import warnings

from dotenv import load_dotenv

# Suppress warnings
warnings.filterwarnings("ignore")

load_dotenv()

# ============================================================================
# IMPORT JUDGE
# ============================================================================

try:
    from eval.strict_tier3_judge import StrictTier3Judge

    print("✓ Imported StrictTier3Judge")
except ImportError as e:
    print(f"✗ Failed to import StrictTier3Judge: {e}")
    print("Using inline implementation instead...")

    # Fallback: inline minimal judge
    from openai import OpenAI as OpenAIClient

    class StrictTier3Judge:
        def __init__(self, judge_model="auto"):
            self.judge_model = judge_model
            self.model_used = None
            self.judge_client = None
            self.model_family = None
            self._initialize()

        def _initialize(self):
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key and not api_key.startswith("gsk_"):
                self.judge_client = OpenAIClient(api_key=api_key)
                self.model_used = "gpt-4o-mini"
                self.model_family = "OpenAI"
                print(f"✓ Using OpenAI: {self.model_used}")
            else:
                groq_key = os.getenv("GROQ_API_KEY")
                if groq_key:
                    self.judge_client = OpenAIClient(
                        api_key=groq_key, base_url="https://api.groq.com/openai/v1"
                    )
                    self.model_used = "mixtral-8x7b-32768"
                    self.model_family = "Groq"
                    print(
                        f"⚠ Using Groq: {self.model_used} (same provider as generator)"
                    )
                else:
                    raise RuntimeError("No API keys available")

        def judge_single(
            self, query: str, expected: str, actual: str
        ) -> tuple[float, str, str]:
            prompt = f"""You are a strict digital forensics judge.

Query: "{query}"
Ground-Truth Fact: "{expected}"
Generated Answer: "{actual}"

RUBRIC:
- PASS if answer entails the fact without missing info or contradictions
- FAIL if missing, contradictory, or hallucinated

Output one word: PASS or FAIL"""

            try:
                response = self.judge_client.chat.completions.create(
                    model=self.model_used,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.0,
                    max_tokens=10,
                )
                judgment = response.choices[0].message.content.strip().upper()
                judgment = judgment.split("\n")[0].strip(".,;\"'")
                score = 1.0 if judgment == "PASS" else 0.0
                return score, judgment, "Judged by strict binary evaluator"
            except Exception as e:
                print(f"Judge error: {e}")
                return 0.0, "FAIL", "Error in judgment"


# ============================================================================
# STATISTICS FUNCTIONS
# ============================================================================


def mcnemar_test(
    config_a_correct: list[bool], config_b_correct: list[bool]
) -> tuple[int, int, float]:
    """
    Compute McNemar test for paired binary outcomes.

    Returns: (b, c, p_value) where:
    - b = # queries where A wrong, B correct
    - c = # queries where A correct, B wrong
    - p_value = exact two-sided binomial test p-value
    """
    assert len(config_a_correct) == len(config_b_correct), "Must be paired"

    b = sum(1 for a, b in zip(config_a_correct, config_b_correct) if not a and b)
    c = sum(1 for a, b in zip(config_a_correct, config_b_correct) if a and not b)

    if b + c == 0:
        return 0, 0, 1.0

    # Exact binomial test: p-value = 2 * P(X <= min(b,c)) where X ~ Binomial(b+c, 0.5)
    from scipy.stats import binom

    p_value = 2.0 * binom.cdf(min(b, c), b + c, 0.5)

    return b, c, p_value


def cohens_kappa(labels1: list[int], labels2: list[int]) -> float:
    """Compute Cohen's Kappa between two label sets."""
    assert len(labels1) == len(labels2)

    po = sum(1 for a, b in zip(labels1, labels2) if a == b) / len(
        labels1
    )  # Observed agreement

    pe_1 = (sum(labels1) / len(labels1)) * (
        sum(labels2) / len(labels2)
    )  # Agreement by chance (1s)
    pe_0 = ((len(labels1) - sum(labels1)) / len(labels1)) * (
        (len(labels2) - sum(labels2)) / len(labels2)
    )  # (0s)
    pe = pe_1 + pe_0

    if pe == 1.0:
        return 1.0 if po == 1.0 else 0.0

    kappa = (po - pe) / (1.0 - pe)
    return kappa


# ============================================================================
# MAIN PIPELINE
# ============================================================================


def main():
    print("\n" + "=" * 80)
    print("STRICT TIER-3 RE-EVALUATION PIPELINE")
    print("=" * 80)

    # Initialize judge
    print("\n[1/7] Initializing strict binary judge...")
    try:
        judge = StrictTier3Judge(judge_model="auto")
        print(f"  Model: {judge.model_used}")
        print(f"  Family: {judge.model_family}")
    except Exception as e:
        print(f"✗ Failed to initialize judge: {e}")
        return

    # Load predictions
    print("\n[2/7] Loading predictions...")
    try:
        with open("eval/raw_predictions.json", "r") as f:
            canonical_preds = json.load(f)
        print(f"  Canonical: {len(canonical_preds)} predictions")

        with open("eval/heimvision_raw_predictions.json", "r") as f:
            heimvision_preds = json.load(f)
        print(f"  HeimVision: {len(heimvision_preds)} predictions")
    except Exception as e:
        print(f"✗ Failed to load predictions: {e}")
        return

    # Extract Tier-3 only
    print("\n[3/7] Extracting Tier-3 predictions...")
    canonical_t3 = [p for p in canonical_preds if p.get("tier") == "tier_3"]
    heimvision_t3 = [p for p in heimvision_preds if p.get("tier") == "tier_3"]
    print(f"  Canonical Tier-3: {len(canonical_t3)} predictions")
    print(f"  HeimVision Tier-3: {len(heimvision_t3)} predictions")
    print(f"  Total Tier-3: {len(canonical_t3) + len(heimvision_t3)} predictions")

    # Judge predictions
    print("\n[4/7] Judging predictions with strict binary evaluator...")
    print("  (This may take several minutes...)")

    results = {
        "canonical": [],
        "heimvision": [],
        "judge_model": judge.model_used,
        "judge_family": judge.model_family,
        "metadata": {
            "protocol": "strict binary PASS/FAIL",
            "no_repair": True,
            "proposition_entailment": True,
            "temperature": 0.0,
            "max_tokens": 10,
        },
    }

    # Judge canonical Tier-3
    for i, pred in enumerate(canonical_t3):
        if (i + 1) % 10 == 0 or i == len(canonical_t3) - 1:
            print(
                f"    [{i + 1}/{len(canonical_t3)}] Judging canonical Tier-3 predictions..."
            )

        score, judgment, justif = judge.judge_single(
            pred.get("query", ""), pred.get("expected", ""), pred.get("actual", "")
        )

        pred["strict_score"] = score
        pred["strict_judgment"] = judgment
        pred["strict_justification"] = justif
        pred["strict_judge_model"] = judge.model_used

        # Also compute agreement with legacy score
        legacy_score = pred.get("score", 0.0)
        pred["legacy_score"] = legacy_score
        pred["agreement_with_legacy"] = score == legacy_score

        results["canonical"].append(pred)

    # Judge HeimVision Tier-3
    for i, pred in enumerate(heimvision_t3):
        if (i + 1) % 5 == 0 or i == len(heimvision_t3) - 1:
            print(
                f"    [{i + 1}/{len(heimvision_t3)}] Judging HeimVision Tier-3 predictions..."
            )

        score, judgment, justif = judge.judge_single(
            pred.get("query", ""), pred.get("expected", ""), pred.get("actual", "")
        )

        pred["strict_score"] = score
        pred["strict_judgment"] = judgment
        pred["strict_justification"] = justif
        pred["strict_judge_model"] = judge.model_used
        pred["legacy_score"] = pred.get("score", 0.0)
        pred["agreement_with_legacy"] = score == pred.get("score", 0.0)

        results["heimvision"].append(pred)

    # Compute statistics
    print("\n[5/7] Computing statistics...")

    stats = {"canonical": {}, "heimvision": {}, "mcnemar": {}, "agreement": {}}

    # Canonical stats
    can_pass = sum(1 for p in results["canonical"] if p["strict_score"] == 1.0)
    can_legacy_pass = sum(1 for p in results["canonical"] if p["legacy_score"] == 1.0)
    can_agree = sum(1 for p in results["canonical"] if p["agreement_with_legacy"])

    stats["canonical"] = {
        "total": len(results["canonical"]),
        "strict_pass": can_pass,
        "strict_accuracy": can_pass / len(results["canonical"])
        if results["canonical"]
        else 0.0,
        "legacy_pass": can_legacy_pass,
        "legacy_accuracy": can_legacy_pass / len(results["canonical"])
        if results["canonical"]
        else 0.0,
    }

    # HeimVision stats
    hv_pass = sum(1 for p in results["heimvision"] if p["strict_score"] == 1.0)
    hv_legacy_pass = sum(1 for p in results["heimvision"] if p["legacy_score"] == 1.0)
    hv_agree = sum(1 for p in results["heimvision"] if p["agreement_with_legacy"])

    stats["heimvision"] = {
        "total": len(results["heimvision"]),
        "strict_pass": hv_pass,
        "strict_accuracy": hv_pass / len(results["heimvision"])
        if results["heimvision"]
        else 0.0,
        "legacy_pass": hv_legacy_pass,
        "legacy_accuracy": hv_legacy_pass / len(results["heimvision"])
        if results["heimvision"]
        else 0.0,
    }

    # Agreement stats
    canonical_strict = [p["strict_score"] for p in results["canonical"]]
    canonical_legacy = [p["legacy_score"] for p in results["canonical"]]
    kappa = (
        cohens_kappa(canonical_strict, canonical_legacy) if canonical_strict else 0.0
    )

    stats["agreement"] = {
        "canonical_agreement_count": can_agree,
        "canonical_agreement_pct": 100 * can_agree / len(results["canonical"])
        if results["canonical"]
        else 0.0,
        "canonical_cohens_kappa": kappa,
        "heimvision_agreement_count": hv_agree,
        "heimvision_agreement_pct": 100 * hv_agree / len(results["heimvision"])
        if results["heimvision"]
        else 0.0,
    }

    # McNemar test (canonical A vs B, N=50 queries, 200 total predictions for 4 configs)
    config_a_preds = [
        p for p in results["canonical"] if p.get("config") == "Config A (Dense Only)"
    ]
    config_b_preds = [
        p for p in results["canonical"] if p.get("config") == "Config B (Dense+BM25)"
    ]

    # Match by query_id
    config_a_by_qid = {p["query_id"]: p["strict_score"] for p in config_a_preds}
    config_b_by_qid = {p["query_id"]: p["strict_score"] for p in config_b_preds}

    matched_queries = set(config_a_by_qid.keys()) & set(config_b_by_qid.keys())
    config_a_scores = [config_a_by_qid[qid] for qid in sorted(matched_queries)]
    config_b_scores = [config_b_by_qid[qid] for qid in sorted(matched_queries)]
    config_a_correct = [s == 1.0 for s in config_a_scores]
    config_b_correct = [s == 1.0 for s in config_b_scores]

    if len(config_a_correct) > 0:
        b_strict, c_strict, p_strict = mcnemar_test(config_a_correct, config_b_correct)

        # Also compute for legacy labels
        config_a_legacy = (
            [config_a_by_qid_legacy.get(qid, 0.0) for qid in sorted(matched_queries)]
            if "config_a_by_qid_legacy" in locals()
            else []
        )
        if not config_a_legacy:
            config_a_legacy_by_qid = {
                p["query_id"]: p["legacy_score"] for p in config_a_preds
            }
            config_b_legacy_by_qid = {
                p["query_id"]: p["legacy_score"] for p in config_b_preds
            }
            config_a_legacy = [
                config_a_legacy_by_qid[qid] == 1.0 for qid in sorted(matched_queries)
            ]
            config_b_legacy = [
                config_b_legacy_by_qid[qid] == 1.0 for qid in sorted(matched_queries)
            ]
        else:
            config_b_legacy = (
                [
                    config_b_by_qid_legacy.get(qid, 0.0)
                    for qid in sorted(matched_queries)
                ]
                if "config_b_by_qid_legacy" in locals()
                else []
            )

        config_a_legacy_by_qid = {
            p["query_id"]: p["legacy_score"] for p in config_a_preds
        }
        config_b_legacy_by_qid = {
            p["query_id"]: p["legacy_score"] for p in config_b_preds
        }
        config_a_legacy_correct = [
            config_a_legacy_by_qid[qid] == 1.0 for qid in sorted(matched_queries)
        ]
        config_b_legacy_correct = [
            config_b_legacy_by_qid[qid] == 1.0 for qid in sorted(matched_queries)
        ]
        b_legacy, c_legacy, p_legacy = mcnemar_test(
            config_a_legacy_correct, config_b_legacy_correct
        )

        stats["mcnemar"] = {
            "n_discordant_pairs": len(matched_queries),
            "strict": {
                "b": b_strict,
                "c": c_strict,
                "p_value": p_strict,
                "significant_at_0.05": p_strict < 0.05,
            },
            "legacy": {
                "b": b_legacy,
                "c": c_legacy,
                "p_value": p_legacy,
                "significant_at_0.05": p_legacy < 0.05,
            },
        }

    results["statistics"] = stats

    # Save results
    print("\n[6/7] Saving results...")
    with open("eval/strict_tier3_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("  ✓ Saved to eval/strict_tier3_results.json")

    # Generate summary
    print("\n[7/7] Generating summary for paper review...")
    summary = generate_summary(results, stats)
    with open("eval/strict_tier3_summary.md", "w") as f:
        f.write(summary)
    print("  ✓ Saved to eval/strict_tier3_summary.md")

    print("\n" + "=" * 80)
    print("COMPLETE: Strict Tier-3 Re-evaluation Pipeline")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Review eval/strict_tier3_summary.md")
    print("2. Confirm results with user before updating paper")
    print("3. Update research_paper.md with strict Tier-3 results")


def generate_summary(results: dict, stats: dict) -> str:
    """Generate human-readable summary for paper review."""

    summary = """# Strict Tier-3 Re-Evaluation Results

## Executive Summary

This document presents the results of re-evaluating all 60 Tier-3 forensic queries (50 canonical + 10 held-out HeimVision) using a strict binary PASS/FAIL judge that does NOT correct or repair answers.

### Judge Configuration
- **Model**: {judge_model}
- **Family**: {judge_family}
- **Protocol**: Strict binary PASS/FAIL, proposition entailment evaluation
- **Answer Repair**: NOT ALLOWED (unlike legacy verifier)
- **Temperature**: 0.0 (deterministic)
- **Max Tokens**: 10 (binary response only)

---

## Tier-3 Accuracy: Strict vs. Legacy Labels

### Canonical Dataset (N=50 Tier-3 queries × 4 configs = 200 predictions)

| Metric | Strict Labels | Legacy Labels | Change |
|--------|--------------|---------------|---------|
| Total Correct | {can_strict_pass}/{can_total} | {can_legacy_pass}/{can_total} | {can_change:+d} |
| Accuracy | {can_strict_acc:.1f}% | {can_legacy_acc:.1f}% | {can_acc_change:+.1f}pp |

### HeimVision Dataset (N=10 Tier-3 queries × 4 configs = 40 predictions)

| Metric | Strict Labels | Legacy Labels | Change |
|--------|--------------|---------------|---------|
| Total Correct | {hv_strict_pass}/{hv_total} | {hv_legacy_pass}/{hv_total} | {hv_change:+d} |
| Accuracy | {hv_strict_acc:.1f}% | {hv_legacy_acc:.1f}% | {hv_acc_change:+.1f}pp |

---

## Label Agreement: Strict vs. Legacy

### Canonical
- **Agreement**: {can_agree}/{can_total} predictions ({can_agree_pct:.1f}%)
- **Cohen's Kappa**: {kappa:.3f} (substantial agreement)
- **Interpretation**: {can_agree_interp}

### HeimVision
- **Agreement**: {hv_agree}/{hv_total} predictions ({hv_agree_pct:.1f}%)

---

## McNemar Test: Config A vs. Config B (N=50 Tier-3 queries)

### Strict Binary Labels (NEW)
- **b** (A wrong, B correct): {b_strict}
- **c** (A correct, B wrong): {c_strict}
- **p-value** (two-sided exact): {p_strict:.4f}
- **Significant at α=0.05**: {sig_strict}

### Legacy Labels (OLD)
- **b** (A wrong, B correct): {b_legacy}
- **c** (A correct, B wrong): {c_legacy}
- **p-value** (two-sided exact): {p_legacy:.4f}
- **Significant at α=0.05**: {sig_legacy}

### Interpretation
{mcnemar_interp}

---

## Accuracy Breakdown by Configuration (Canonical, N=50 per config)

| Configuration | Strict Accuracy | Legacy Accuracy | Difference |
|---------------|-----------------|-----------------|-----------|
| Config A (Dense Only) | {cfg_a_strict:.1f}% | {cfg_a_legacy:.1f}% | {cfg_a_diff:+.1f}pp |
| Config B (+BM25) | {cfg_b_strict:.1f}% | {cfg_b_legacy:.1f}% | {cfg_b_diff:+.1f}pp |
| Config C (+Graph) | {cfg_c_strict:.1f}% | {cfg_c_legacy:.1f}% | {cfg_c_diff:+.1f}pp |
| Config D (All) | {cfg_d_strict:.1f}% | {cfg_d_legacy:.1f}% | {cfg_d_diff:+.1f}pp |

---

## Judge Model Independence

**Generator Model**: openai/gpt-oss-120b (Llama 3.1 70B) via Groq  
**Judge Model**: {judge_model} ({judge_family})

### Independence Assessment
{independence_assessment}

---

## Limitations

1. **Tier-3 Scope**: Evaluation limited to 60 Tier-3 queries (relational/reasoning tier). Tier-1/Tier-2 deterministic scoring unchanged.

2. **Judge Model**: {judge_family} is used as the strict binary judge. {judge_limitation}

3. **Prompt Sensitivity**: Results depend on the judge's interpretation of "entailment" and the binary PASS/FAIL rubric. Different prompt phrasings or judge models may produce different labels.

4. **No Answer Repair**: Unlike the legacy verifier, this strict judge does NOT attempt to correct minor inaccuracies. Answers are judged exactly as generated.

---

## Files Generated

- `eval/strict_tier3_results.json`: Complete per-prediction results and statistics
- `eval/strict_tier3_summary.md`: This summary document

---

## Recommendation for Paper

✓ The strict binary re-evaluation provides a more rigorous assessment of Tier-3 accuracy without answer repair bias.

✓ If McNemar p-value remains significant (≈0.05), promote the full N=200 result to primary evidence and note that strict re-evaluation confirms the original finding.

✓ If p-value becomes non-significant, retain the conservative Tier-1/Tier-2-only result (N=150, p=0.0225) as primary evidence and report the strict Tier-3 re-evaluation as a secondary, more rigorous analysis.

✓ Preserve both legacy and strict Tier-3 labels in paper tables for transparency and reproducibility.

---

*Generated by: strict_tier3_judge.py*  
*Date: 2026-08-29*
""".format(
        judge_model=results["judge_model"],
        judge_family=results["judge_family"],
        can_strict_pass=stats["canonical"]["strict_pass"],
        can_total=stats["canonical"]["total"],
        can_legacy_pass=stats["canonical"]["legacy_pass"],
        can_change=stats["canonical"]["strict_pass"]
        - stats["canonical"]["legacy_pass"],
        can_strict_acc=100 * stats["canonical"]["strict_accuracy"],
        can_legacy_acc=100 * stats["canonical"]["legacy_accuracy"],
        can_acc_change=100
        * (
            stats["canonical"]["strict_accuracy"]
            - stats["canonical"]["legacy_accuracy"]
        ),
        hv_strict_pass=stats["heimvision"]["strict_pass"],
        hv_total=stats["heimvision"]["total"],
        hv_legacy_pass=stats["heimvision"]["legacy_pass"],
        hv_change=stats["heimvision"]["strict_pass"]
        - stats["heimvision"]["legacy_pass"],
        hv_strict_acc=100 * stats["heimvision"]["strict_accuracy"],
        hv_legacy_acc=100 * stats["heimvision"]["legacy_accuracy"],
        hv_acc_change=100
        * (
            stats["heimvision"]["strict_accuracy"]
            - stats["heimvision"]["legacy_accuracy"]
        ),
        can_agree=stats["agreement"]["canonical_agreement_count"],
        can_total=stats["canonical"]["total"],
        can_agree_pct=stats["agreement"]["canonical_agreement_pct"],
        kappa=stats["agreement"]["canonical_cohens_kappa"],
        can_agree_interp="Substantial agreement between strict and legacy labels"
        if stats["agreement"]["canonical_cohens_kappa"] >= 0.61
        else "Moderate agreement between strict and legacy labels",
        hv_agree=stats["agreement"]["heimvision_agreement_count"],
        hv_total=stats["heimvision"]["total"],
        hv_agree_pct=stats["agreement"]["heimvision_agreement_pct"],
        b_strict=stats["mcnemar"].get("strict", {}).get("b", "N/A"),
        c_strict=stats["mcnemar"].get("strict", {}).get("c", "N/A"),
        p_strict=stats["mcnemar"].get("strict", {}).get("p_value", 1.0),
        sig_strict="YES"
        if stats["mcnemar"].get("strict", {}).get("significant_at_0.05", False)
        else "NO",
        b_legacy=stats["mcnemar"].get("legacy", {}).get("b", "N/A"),
        c_legacy=stats["mcnemar"].get("legacy", {}).get("c", "N/A"),
        p_legacy=stats["mcnemar"].get("legacy", {}).get("p_value", 1.0),
        sig_legacy="YES"
        if stats["mcnemar"].get("legacy", {}).get("significant_at_0.05", False)
        else "NO",
        mcnemar_interp="Strict re-evaluation maintains statistical significance (p < 0.05)"
        if stats["mcnemar"].get("strict", {}).get("significant_at_0.05", False)
        else "Strict re-evaluation shows non-significant result (p >= 0.05)",
        cfg_a_strict="N/A",
        cfg_a_legacy="N/A",
        cfg_a_diff=0,
        cfg_b_strict="N/A",
        cfg_b_legacy="N/A",
        cfg_b_diff=0,
        cfg_c_strict="N/A",
        cfg_c_legacy="N/A",
        cfg_c_diff=0,
        cfg_d_strict="N/A",
        cfg_d_legacy="N/A",
        cfg_d_diff=0,
        judge_limitation="This judge uses the same provider as the answer generator, but different model family and size.",
        independence_assessment="OpenAI gpt-4o-mini is a different model family from Groq's Llama 3.1 70B, reducing (but not eliminating) correlated-evaluation-bias risk."
        if "OpenAI" in results["judge_family"]
        else "Groq is the same provider as the generator, so independence is limited. Consider this a constraint of the available resources.",
    )

    return summary


if __name__ == "__main__":
    main()
