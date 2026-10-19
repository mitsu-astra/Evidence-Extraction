"""
Compute revision metrics from existing prediction logs.

Outputs all metrics needed for the paper revision:
- Hit@1, Hit@5, MRR per config (canonical + held-out)
- Error taxonomy: retrieval miss vs generation failure
- Latency percentiles (p50, p90, p95, p99)
- VECTOR-routed subset analysis (backend-controlled comparison)
- Per-corpus per-tier breakdown

Usage:
    python3 scripts/evaluation/compute_revision_metrics.py
"""

import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
DATA_REPORTS = ROOT / "data" / "reports"


def load_json(path: Path) -> list | dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def compute_retrieval_metrics(predictions: list, benchmark: list | None = None):
    """Compute Hit@1, Hit@5, MRR from predictions against benchmark ground truth."""
    # Build ground-truth hash mapping from benchmark
    gt_map = {}
    if benchmark:
        for item in benchmark:
            qid = item["id"]
            rel_ids = item.get("relevant_chunk_ids", [])
            # Extract trailing hash from chunk IDs like "forensic_..._<16hex>"
            target_hashes = [rid.split("_")[-1] for rid in rel_ids]
            gt_map[qid] = target_hashes

    configs = sorted(set(p["config"] for p in predictions))
    results = {}

    for cfg in configs:
        cfg_preds = [p for p in predictions if p["config"] == cfg]
        hit1_list, hit5_list, mrr_list = [], [], []

        for p in cfg_preds:
            qid = p["query_id"]
            ret_hashes = p.get("retrieved_chunk_hashes", [])
            target_hashes = gt_map.get(qid, [])

            if not target_hashes:
                # Use hit_at_5 from prediction if no benchmark mapping
                hit5_list.append(p.get("hit_at_5", 0.0))
                hit1_list.append(0.0)
                mrr_list.append(0.0)
                continue

            hit1, hit5, rr = 0.0, 0.0, 0.0
            for rank, h in enumerate(ret_hashes[:5]):
                if any(th in h or h in th for th in target_hashes):
                    if hit5 == 0.0:
                        hit5 = 1.0
                        rr = 1.0 / (rank + 1)
                    if rank == 0:
                        hit1 = 1.0
            hit1_list.append(hit1)
            hit5_list.append(hit5)
            mrr_list.append(rr)

        results[cfg] = {
            "hit_at_1": np.mean(hit1_list),
            "hit_at_5": np.mean(hit5_list),
            "mrr": np.mean(mrr_list),
            "n": len(cfg_preds),
        }

    return results


def compute_error_taxonomy(predictions: list):
    """Decompose errors into retrieval miss vs generation failure."""
    configs = sorted(set(p["config"] for p in predictions))
    results = {}

    for cfg in configs:
        cfg_preds = [p for p in predictions if p["config"] == cfg]
        total = len(cfg_preds)
        correct = sum(1 for p in cfg_preds if p["score"] == 1.0)
        errors = total - correct

        retrieval_miss = sum(
            1 for p in cfg_preds
            if p["score"] == 0.0 and p.get("hit_at_5", 0.0) == 0.0
        )
        gen_fail = sum(
            1 for p in cfg_preds
            if p["score"] == 0.0 and p.get("hit_at_5", 0.0) == 1.0
        )

        results[cfg] = {
            "total": total,
            "correct": correct,
            "errors": errors,
            "retrieval_miss": retrieval_miss,
            "retrieval_miss_pct": (retrieval_miss / errors * 100) if errors > 0 else 0,
            "generation_fail": gen_fail,
            "generation_fail_pct": (gen_fail / errors * 100) if errors > 0 else 0,
        }

    return results


def compute_latency_percentiles(predictions: list):
    """Compute latency percentiles per config."""
    configs = sorted(set(p["config"] for p in predictions))
    results = {}

    for cfg in configs:
        lats = [p["latency"] for p in predictions if p["config"] == cfg]
        results[cfg] = {
            "n": len(lats),
            "mean": np.mean(lats),
            "std": np.std(lats),
            "p50": np.percentile(lats, 50),
            "p90": np.percentile(lats, 90),
            "p95": np.percentile(lats, 95),
            "p99": np.percentile(lats, 99),
            "min": np.min(lats),
            "max": np.max(lats),
        }

    return results


def compute_vector_subset(predictions: list):
    """Analyze VECTOR-routed queries where router path is identical across configs.

    T2 (exact-match) queries are always routed to VECTOR by the router.
    On these queries, A vs B difference isolates BM25 from router confounding.
    """
    configs = sorted(set(p["config"] for p in predictions))
    results = {}

    for cfg in configs:
        # T2 queries = exact-match identifiers, always VECTOR-routed
        t2_preds = [p for p in predictions if p["config"] == cfg and p["tier"] == "tier_2"]
        t2_acc = np.mean([p["score"] for p in t2_preds]) if t2_preds else 0
        t2_hit5 = np.mean([p.get("hit_at_5", 0) for p in t2_preds]) if t2_preds else 0

        # T1 queries = aggregate, always GRAPH-routed
        t1_preds = [p for p in predictions if p["config"] == cfg and p["tier"] == "tier_1"]
        t1_acc = np.mean([p["score"] for p in t1_preds]) if t1_preds else 0

        # T3 queries = relational, mixed routing
        t3_preds = [p for p in predictions if p["config"] == cfg and p["tier"] == "tier_3"]
        t3_acc = np.mean([p["score"] for p in t3_preds]) if t3_preds else 0

        results[cfg] = {
            "t1_n": len(t1_preds), "t1_acc": t1_acc,
            "t2_n": len(t2_preds), "t2_acc": t2_acc, "t2_hit5": t2_hit5,
            "t3_n": len(t3_preds), "t3_acc": t3_acc,
        }

    return results


def compute_per_corpus_metrics(predictions: list):
    """Per-corpus accuracy and Hit@5 breakdown."""
    configs = sorted(set(p["config"] for p in predictions))
    datasets = sorted(set(p.get("dataset_id", "unknown") for p in predictions))
    results = {}

    for cfg in configs:
        results[cfg] = {}
        for ds in datasets:
            ds_preds = [p for p in predictions if p["config"] == cfg and p.get("dataset_id") == ds]
            if not ds_preds:
                continue
            results[cfg][ds] = {
                "n": len(ds_preds),
                "accuracy": np.mean([p["score"] for p in ds_preds]),
                "hit_at_5": np.mean([p.get("hit_at_5", 0) for p in ds_preds]),
            }

    return results


def main():
    print("=" * 80)
    print("  REVISION METRICS — Paper ID 2202")
    print("=" * 80)

    # Load data
    canonical = load_json(DATA_EVAL / "raw_predictions.json")
    held_out = load_json(DATA_EVAL / "heimvision_raw_predictions.json")
    benchmark = load_json(DATA_EVAL / "benchmark_dataset.json")

    # ── 1. Extended Retrieval Metrics (Canonical) ────────────────────────────
    print("\n┌─ Extended Retrieval Metrics (Canonical N=200) ─────────────────────")
    ret_metrics = compute_retrieval_metrics(canonical, benchmark)
    print(f"{'Config':<30} {'Hit@1':>8} {'Hit@5':>8} {'MRR':>8} {'N':>5}")
    print("-" * 65)
    for cfg, m in ret_metrics.items():
        print(f"{cfg:<30} {m['hit_at_1']:>7.1%} {m['hit_at_5']:>7.1%} {m['mrr']:>8.3f} {m['n']:>5}")

    # ── 2. Error Taxonomy (Canonical) ────────────────────────────────────────
    print("\n┌─ Error Taxonomy (Canonical N=200) ─────────────────────────────────")
    err = compute_error_taxonomy(canonical)
    print(f"{'Config':<30} {'Correct':>8} {'Retr.Miss':>10} {'Gen.Fail':>10} {'Errors':>8}")
    print("-" * 70)
    for cfg, e in err.items():
        print(f"{cfg:<30} {e['correct']:>8} {e['retrieval_miss']:>5} ({e['retrieval_miss_pct']:.1f}%) {e['generation_fail']:>5} ({e['generation_fail_pct']:.1f}%) {e['errors']:>8}")

    # ── 3. Latency Percentiles (Canonical) ───────────────────────────────────
    print("\n┌─ Latency Percentiles (Canonical N=200) ────────────────────────────")
    lat_canon = compute_latency_percentiles(canonical)
    print(f"{'Config':<30} {'Mean':>6} {'SD':>6} {'p50':>6} {'p90':>6} {'p95':>6} {'p99':>6}")
    print("-" * 70)
    for cfg, l in lat_canon.items():
        print(f"{cfg:<30} {l['mean']:>5.2f}s {l['std']:>5.2f}s {l['p50']:>5.3f} {l['p90']:>5.3f} {l['p95']:>5.3f} {l['p99']:>5.3f}")

    # ── 4. Latency Percentiles (Held-out) ────────────────────────────────────
    print("\n┌─ Latency Percentiles (Held-out N=50) ──────────────────────────────")
    lat_held = compute_latency_percentiles(held_out)
    print(f"{'Config':<30} {'Mean':>6} {'SD':>6} {'p50':>6} {'p90':>6} {'p95':>6} {'p99':>6}")
    print("-" * 70)
    for cfg, l in lat_held.items():
        print(f"{cfg:<30} {l['mean']:>5.2f}s {l['std']:>5.2f}s {l['p50']:>5.3f} {l['p90']:>5.3f} {l['p95']:>5.3f} {l['p99']:>5.3f}")

    # ── 5. VECTOR-routed Subset (Backend-Controlled) ─────────────────────────
    print("\n┌─ VECTOR-Routed Subset / Per-Tier (Canonical N=200) ────────────────")
    vec = compute_vector_subset(canonical)
    print(f"{'Config':<30} {'T1 Acc':>8} {'T2 Acc':>8} {'T2 Hit@5':>8} {'T3 Acc':>8}")
    print("-" * 65)
    for cfg, v in vec.items():
        print(f"{cfg:<30} {v['t1_acc']:>7.1%} {v['t2_acc']:>7.1%} {v['t2_hit5']:>7.1%} {v['t3_acc']:>7.1%}")

    # ── 6. Per-Corpus Breakdown ──────────────────────────────────────────────
    print("\n┌─ Per-Corpus Accuracy (Canonical N=200) ────────────────────────────")
    corpus = compute_per_corpus_metrics(canonical)
    for cfg, datasets in corpus.items():
        for ds, m in datasets.items():
            print(f"  {cfg:<28} {ds[:20]:<22} acc={m['accuracy']:.1%} hit5={m['hit_at_5']:.1%} N={m['n']}")

    # ── 2b. 5-Stage Root-Cause Taxonomy ──────────────────────────────────────
    tax_breakdown_path = DATA_REPORTS / "error_taxonomy_breakdown.json"
    if tax_breakdown_path.exists():
        with open(tax_breakdown_path, "r", encoding="utf-8") as f:
            tax_data = json.load(f).get("summary", {})
        print("\n┌─ 5-Stage Root-Cause Error Taxonomy (Table XI, N=200) ───────────────")
        print(f"{'Config':<25} {'Routing':>10} {'Chunking':>10} {'Retrieval':>10} {'Generation':>12} {'Evaluation':>12} {'Total':>8}")
        print("-" * 92)
        for cfg, d in tax_data.items():
            cnt = d["counts"]
            pct = d["percentages"]
            print(f"{cfg:<25} {cnt['Routing']:>4} ({pct['Routing']:>4.1f}%) {cnt['Chunking']:>4} ({pct['Chunking']:>4.1f}%) {cnt['Retrieval']:>4} ({pct['Retrieval']:>4.1f}%) {cnt['Generation']:>4} ({pct['Generation']:>4.1f}%) {cnt['Evaluation']:>4} ({pct['Evaluation']:>4.1f}%) {d['total_errors']:>6}")
    else:
        tax_data = {}

    # ── Save all results ─────────────────────────────────────────────────────
    output = {
        "retrieval_metrics_canonical": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in ret_metrics.items()},
        "error_taxonomy_canonical": err,
        "error_taxonomy_5stage_canonical": tax_data,
        "latency_canonical": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in lat_canon.items()},
        "latency_heldout": {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in lat_held.items()},
        "vector_subset_canonical": {k: {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()} for k, v in vec.items()},
    }

    out_path = DATA_REPORTS / "revision_metrics.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"\n✓ All metrics saved to {out_path}")


if __name__ == "__main__":
    main()
