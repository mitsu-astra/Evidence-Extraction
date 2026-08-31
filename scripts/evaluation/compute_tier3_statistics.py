#!/usr/bin/env python3
"""
Compute detailed Tier-3 statistics from strict re-evaluation results.

This script:
1. Loads strict_tier3_results.json
2. Computes per-config/corpus accuracy
3. Calculates N=200 McNemar test (A vs B strict)
4. Computes agreement metrics (% agreement, Cohen's kappa)
5. Generates tables for paper (old vs new accuracy side-by-side)
6. Produces CSV with per-query labels for transparency
"""

import json
from collections import defaultdict

# Import statistics functions
from scipy.stats import binom


def mcnemar_test_exact(
    config_a_correct: list[bool], config_b_correct: list[bool]
) -> tuple[int, int, float]:
    """
    Exact two-sided McNemar test using binomial distribution.

    Returns: (b, c, p_value)
    """
    assert len(config_a_correct) == len(config_b_correct)

    # Count discordant pairs
    b = sum(1 for a, b in zip(config_a_correct, config_b_correct) if not a and b)
    c = sum(1 for a, b in zip(config_a_correct, config_b_correct) if a and not b)

    if b + c == 0:
        return 0, 0, 1.0

    # Exact two-sided p-value: 2 * P(X <= min(b,c)) where X ~ Binomial(b+c, 0.5)
    p_value = 2.0 * binom.cdf(min(b, c), b + c, 0.5)

    return b, c, p_value


def cohens_kappa(labels1: list[int], labels2: list[int]) -> float:
    """Compute Cohen's Kappa."""
    assert len(labels1) == len(labels2)

    po = sum(1 for a, b in zip(labels1, labels2) if a == b) / len(labels1)

    pe_pos = (sum(labels1) / len(labels1)) * (sum(labels2) / len(labels2))
    pe_neg = ((len(labels1) - sum(labels1)) / len(labels1)) * (
        (len(labels2) - sum(labels2)) / len(labels2)
    )
    pe = pe_pos + pe_neg

    if pe >= 1.0:
        return 1.0 if po == 1.0 else 0.0

    return (po - pe) / (1.0 - pe)


def main():
    print("=" * 80)
    print("COMPUTING TIER-3 STATISTICS FROM STRICT RE-EVALUATION")
    print("=" * 80)

    # Load results
    print("\n[1/5] Loading strict Tier-3 results...")
    try:
        with open("eval/strict_tier3_results.json", "r") as f:
            results = json.load(f)
        print(
            f"✓ Loaded results for {len(results['canonical'])} canonical + {len(results['heimvision'])} HeimVision predictions"
        )
    except FileNotFoundError:
        print(
            "✗ strict_tier3_results.json not found. Run evaluate_tier3_reevaluation.py first."
        )
        return

    canonical = results["canonical"]
    heimvision = results["heimvision"]

    # Organize by config and query
    print("\n[2/5] Organizing predictions by configuration and dataset...")

    canonical_by_config = defaultdict(list)
    for pred in canonical:
        config = pred.get("config", "Unknown")
        canonical_by_config[config].append(pred)

    heimvision_by_config = defaultdict(list)
    for pred in heimvision:
        config = pred.get("config", "Unknown")
        heimvision_by_config[config].append(pred)

    # Compute per-config accuracy
    print("\n[3/5] Computing per-configuration accuracy...")

    stats = {
        "canonical_by_config": {},
        "heimvision_by_config": {},
        "mcnemar_strict_vs_legacy": {},
        "agreement": {},
    }

    configs = [
        "Config A (Dense Only)",
        "Config B (Dense+BM25)",
        "Config C (Dense+Graph)",
        "Config D (Tri-Modal)",
    ]
    config_short = ["Config A", "Config B", "Config C", "Config D"]

    # Canonical by config
    for cfg, cfg_short in zip(configs, config_short):
        preds = canonical_by_config.get(cfg, [])
        if preds:
            strict_pass = sum(1 for p in preds if p.get("strict_score") == 1.0)
            legacy_pass = sum(1 for p in preds if p.get("legacy_score") == 1.0)

            stats["canonical_by_config"][cfg_short] = {
                "n": len(preds),
                "strict_accuracy": strict_pass / len(preds),
                "legacy_accuracy": legacy_pass / len(preds),
                "strict_pass": strict_pass,
                "legacy_pass": legacy_pass,
            }

            print(
                f"  {cfg_short}: {strict_pass}/{len(preds)} strict ({100 * strict_pass / len(preds):.1f}%) vs {legacy_pass}/{len(preds)} legacy ({100 * legacy_pass / len(preds):.1f}%)"
            )

    # HeimVision by config
    for cfg, cfg_short in zip(configs, config_short):
        preds = heimvision_by_config.get(cfg, [])
        if preds:
            strict_pass = sum(1 for p in preds if p.get("strict_score") == 1.0)
            legacy_pass = sum(1 for p in preds if p.get("legacy_score") == 1.0)

            stats["heimvision_by_config"][cfg_short] = {
                "n": len(preds),
                "strict_accuracy": strict_pass / len(preds),
                "legacy_accuracy": legacy_pass / len(preds),
                "strict_pass": strict_pass,
                "legacy_pass": legacy_pass,
            }

            print(
                f"  HV-{cfg_short}: {strict_pass}/{len(preds)} strict ({100 * strict_pass / len(preds):.1f}%) vs {legacy_pass}/{len(preds)} legacy ({100 * legacy_pass / len(preds):.1f}%)"
            )

    # McNemar test: A vs B (canonical only, N=50 queries)
    print("\n[4/5] Computing McNemar test (Config A vs B)...")

    cfg_a = canonical_by_config.get("Config A (Dense Only)", [])
    cfg_b = canonical_by_config.get("Config B (Dense+BM25)", [])

    if cfg_a and cfg_b:
        # Match by query_id
        a_by_qid = {p["query_id"]: p for p in cfg_a}
        b_by_qid = {p["query_id"]: p for p in cfg_b}

        matched_qids = sorted(set(a_by_qid.keys()) & set(b_by_qid.keys()))

        # Strict labels
        a_strict = [a_by_qid[qid]["strict_score"] == 1.0 for qid in matched_qids]
        b_strict = [b_by_qid[qid]["strict_score"] == 1.0 for qid in matched_qids]

        # Legacy labels
        a_legacy = [a_by_qid[qid]["legacy_score"] == 1.0 for qid in matched_qids]
        b_legacy = [b_by_qid[qid]["legacy_score"] == 1.0 for qid in matched_qids]

        b_strict, c_strict, p_strict = mcnemar_test_exact(a_strict, b_strict)
        b_legacy, c_legacy, p_legacy = mcnemar_test_exact(a_legacy, b_legacy)

        stats["mcnemar_strict_vs_legacy"] = {
            "n_queries": len(matched_qids),
            "strict": {
                "b": b_strict,
                "c": c_strict,
                "b_plus_c": b_strict + c_strict,
                "p_value": p_strict,
                "significant_005": p_strict < 0.05,
                "config_a_accuracy": sum(a_strict) / len(a_strict),
                "config_b_accuracy": sum(b_strict) / len(b_strict),
            },
            "legacy": {
                "b": b_legacy,
                "c": c_legacy,
                "b_plus_c": b_legacy + c_legacy,
                "p_value": p_legacy,
                "significant_005": p_legacy < 0.05,
                "config_a_accuracy": sum(a_legacy) / len(a_legacy),
                "config_b_accuracy": sum(b_legacy) / len(b_legacy),
            },
        }

        print(
            f"  Strict: b={b_strict}, c={c_strict}, p={p_strict:.4f} {'***' if p_strict < 0.05 else 'ns'}"
        )
        print(
            f"  Legacy: b={b_legacy}, c={c_legacy}, p={p_legacy:.4f} {'***' if p_legacy < 0.05 else 'ns'}"
        )

    # Agreement stats
    print("\n[5/5] Computing agreement between strict and legacy labels...")

    canonical_strict = [p.get("strict_score", 0.0) for p in canonical]
    canonical_legacy = [p.get("legacy_score", 0.0) for p in canonical]

    canonical_agree = sum(
        1 for s, l in zip(canonical_strict, canonical_legacy) if s == l
    )
    canonical_kappa = cohens_kappa(canonical_strict, canonical_legacy)

    stats["agreement"]["canonical"] = {
        "total": len(canonical),
        "agree": canonical_agree,
        "pct_agree": 100 * canonical_agree / len(canonical),
        "cohens_kappa": canonical_kappa,
    }

    heimvision_strict = [p.get("strict_score", 0.0) for p in heimvision]
    heimvision_legacy = [p.get("legacy_score", 0.0) for p in heimvision]

    heimvision_agree = sum(
        1 for s, l in zip(heimvision_strict, heimvision_legacy) if s == l
    )
    heimvision_kappa = cohens_kappa(heimvision_strict, heimvision_legacy)

    stats["agreement"]["heimvision"] = {
        "total": len(heimvision),
        "agree": heimvision_agree,
        "pct_agree": 100 * heimvision_agree / len(heimvision),
        "cohens_kappa": heimvision_kappa,
    }

    print(
        f"  Canonical: {canonical_agree}/{len(canonical)} agree ({100 * canonical_agree / len(canonical):.1f}%), κ={canonical_kappa:.3f}"
    )
    print(
        f"  HeimVision: {heimvision_agree}/{len(heimvision)} agree ({100 * heimvision_agree / len(heimvision):.1f}%), κ={heimvision_kappa:.3f}"
    )

    # Save comprehensive statistics
    print("\n[6/5] Saving comprehensive statistics...")

    with open("eval/tier3_statistics.json", "w") as f:
        json.dump(stats, f, indent=2)
    print("✓ Saved to eval/tier3_statistics.json")

    # Generate results table for paper
    print("\n" + "=" * 80)
    print("RESULTS SUMMARY FOR PAPER UPDATE")
    print("=" * 80)

    print("\n### Tier-3 Accuracy: Strict vs. Legacy (Canonical N=50)")
    print("\n| Configuration | Strict | Legacy | Change |")
    print("|---|---|---|---|")
    for cfg_short in config_short:
        stat = stats["canonical_by_config"].get(cfg_short, {})
        if stat:
            strict_acc = stat["strict_accuracy"] * 100
            legacy_acc = stat["legacy_accuracy"] * 100
            change = strict_acc - legacy_acc
            print(
                f"| {cfg_short} | {strict_acc:.1f}% | {legacy_acc:.1f}% | {change:+.1f}pp |"
            )

    print("\n### McNemar Test: Config A vs B (Canonical, N=50 Tier-3 queries)")
    print("\n**Strict Binary Labels (NEW):**")
    print(f"- b = {stats['mcnemar_strict_vs_legacy']['strict']['b']}")
    print(f"- c = {stats['mcnemar_strict_vs_legacy']['strict']['c']}")
    print(f"- p = {stats['mcnemar_strict_vs_legacy']['strict']['p_value']:.4f}")
    print(
        f"- Significant: {'YES ***' if stats['mcnemar_strict_vs_legacy']['strict']['significant_005'] else 'NO (ns)'}"
    )

    print("\n**Legacy Labels (OLD):**")
    print(f"- b = {stats['mcnemar_strict_vs_legacy']['legacy']['b']}")
    print(f"- c = {stats['mcnemar_strict_vs_legacy']['legacy']['c']}")
    print(f"- p = {stats['mcnemar_strict_vs_legacy']['legacy']['p_value']:.4f}")
    print(
        f"- Significant: {'YES ***' if stats['mcnemar_strict_vs_legacy']['legacy']['significant_005'] else 'NO (ns)'}"
    )

    print("\n### Label Agreement")
    print(
        f"- Canonical: {stats['agreement']['canonical']['agree']}/{stats['agreement']['canonical']['total']} ({stats['agreement']['canonical']['pct_agree']:.1f}%), κ={stats['agreement']['canonical']['cohens_kappa']:.3f}"
    )
    print(
        f"- HeimVision: {stats['agreement']['heimvision']['agree']}/{stats['agreement']['heimvision']['total']} ({stats['agreement']['heimvision']['pct_agree']:.1f}%), κ={stats['agreement']['heimvision']['cohens_kappa']:.3f}"
    )

    # Generate CSV for transparency
    print("\n[7/5] Generating per-query label CSV...")

    csv_rows = ["query_id,dataset,config,expected,legacy_score,strict_score,agreement"]
    for pred in canonical + heimvision:
        dataset = pred.get("dataset_id", "unknown")
        qid = pred.get("query_id", "unknown")
        config = pred.get("config", "unknown")
        expected = pred.get("expected", "")[:50]  # Truncate for CSV
        legacy = pred.get("legacy_score", 0)
        strict = pred.get("strict_score", 0)
        agree = "yes" if legacy == strict else "no"

        csv_rows.append(
            f"{qid},{dataset},{config},{expected},{legacy},{strict},{agree}"
        )

    with open("eval/tier3_per_query_labels.csv", "w") as f:
        f.write("\n".join(csv_rows))
    print("✓ Saved to eval/tier3_per_query_labels.csv")

    print("\n" + "=" * 80)
    print("STATISTICS COMPUTATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
