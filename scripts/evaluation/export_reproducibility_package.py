#!/usr/bin/env python3
"""
export_reproducibility_package.py — Complete Reproducibility & Metric Export Pipeline
Paper ID: 2202 (ICICSCS 2026)

Re-computes and exports all underlying predictions, retrieval logs, latency logs,
and consolidated metrics from raw data to guarantee 100% mechanical consistency.

Outputs to results/:
├── predictions_A.csv
├── predictions_B.csv
├── predictions_C.csv
├── predictions_D.csv
├── retrieval_A.csv
├── retrieval_B.csv
├── retrieval_C.csv
├── retrieval_D.csv
├── latency_A.csv
├── latency_B.csv
├── latency_C.csv
├── latency_D.csv
├── summary.json
└── reproducibility_summary.json
"""

import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, norm

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
DATA_REPORTS = ROOT / "data" / "reports"
RESULTS_DIR = ROOT / "results"

CFG_KEYS = {
    "A": "Config A (Dense Only)",
    "B": "Config B (Dense+BM25)",
    "C": "Config C (Dense+Graph)",
    "D": "Config D (Tri-Modal)",
}

def wilson_score_interval(correct: int, total: int, confidence: float = 0.95):
    """Computes exact Wilson score confidence interval for binomial proportions."""
    if total == 0:
        return 0.0, 0.0
    z = norm.ppf(1 - (1 - confidence) / 2)
    p = correct / total
    denominator = 1 + z**2 / total
    center = p + z**2 / (2 * total)
    spread = z * np.sqrt((p * (1 - p) + z**2 / (4 * total)) / total)
    lower = max(0.0, (center - spread) / denominator)
    upper = min(1.0, (center + spread) / denominator)
    return float(lower), float(upper)

def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 70)
    print("  EXPORTING COMPLETE REPRODUCIBILITY PACKAGE (Paper ID 2202)")
    print("=" * 70)

    # 1. Load data
    with open(DATA_EVAL / "raw_predictions.json") as f:
        canonical_preds = json.load(f)
    with open(DATA_EVAL / "heimvision_raw_predictions.json") as f:
        heldout_preds = json.load(f)
    with open(DATA_EVAL / "benchmark_dataset.json") as f:
        benchmark = json.load(f)

    gt_map = {}
    for item in benchmark:
        qid = item["id"]
        rel_ids = item.get("relevant_chunk_ids", [])
        gt_map[qid] = [rid.split("_")[-1] for rid in rel_ids]

    # 2. Export per-configuration CSVs
    for label, cfg_name in CFG_KEYS.items():
        preds = [p for p in canonical_preds if p["config"] == cfg_name]
        
        # Predictions CSV
        pred_csv = RESULTS_DIR / f"predictions_{label}.csv"
        with open(pred_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["query_id", "dataset_id", "tier", "category", "query", "expected", "actual", "score"])
            for p in preds:
                writer.writerow([
                    p["query_id"], p["dataset_id"], p["tier"], p["category"],
                    p["query"], p["expected"], p["actual"], p["score"]
                ])
        print(f"  ✓ Exported {pred_csv.name} ({len(preds)} rows)")

        # Retrieval CSV
        ret_csv = RESULTS_DIR / f"retrieval_{label}.csv"
        with open(ret_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["query_id", "dataset_id", "tier", "hit_at_1", "hit_at_5", "reciprocal_rank", "recall_at_5", "retrieved_hashes"])
            for p in preds:
                qid = p["query_id"]
                targets = gt_map.get(qid, [])
                ret_hashes = p.get("retrieved_chunk_hashes", [])[:5]
                
                h1 = 1.0 if (ret_hashes and any(th in ret_hashes[0] or ret_hashes[0] in th for th in targets)) else 0.0
                h5 = 1.0 if any(any(th in rh or rh in th for th in targets) for rh in ret_hashes) else 0.0
                rr = 0.0
                for rank, rh in enumerate(ret_hashes):
                    if any(th in rh or rh in th for th in targets):
                        rr = 1.0 / (rank + 1)
                        break
                hits = sum(1 for th in targets if any(th in rh or rh in th for rh in ret_hashes))
                rec = (hits / len(targets)) if targets else 0.0
                
                writer.writerow([
                    qid, p["dataset_id"], p["tier"], h1, h5, round(rr, 4), round(rec, 4),
                    ";".join(ret_hashes)
                ])
        print(f"  ✓ Exported {ret_csv.name} ({len(preds)} rows)")

        # Latency CSV
        lat_csv = RESULTS_DIR / f"latency_{label}.csv"
        with open(lat_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["query_id", "dataset_id", "tier", "latency_seconds"])
            for p in preds:
                writer.writerow([p["query_id"], p["dataset_id"], p["tier"], p["latency"]])
        print(f"  ✓ Exported {lat_csv.name} ({len(preds)} rows)")

    # 3. Compute Consolidated Summary Metrics
    summary = {
        "metadata": {
            "paper_id": "2202",
            "venue": "ICICSCS 2026",
            "canonical_n": 200,
            "heldout_n": 50,
            "total_evaluations": 1000
        },
        "canonical_accuracy": {},
        "canonical_per_tier": {},
        "canonical_per_corpus": {},
        "retrieval_metrics": {},
        "statistical_tests": {},
        "latency_canonical": {},
        "latency_heldout": {},
        "error_taxonomy_5stage": {},
        "oracle_routing": {}
    }

    # Accuracy, CIs, per-tier, per-corpus
    for label, cfg_name in CFG_KEYS.items():
        preds = [p for p in canonical_preds if p["config"] == cfg_name]
        correct = int(sum(p["score"] for p in preds))
        total = len(preds)
        acc = correct / total
        ci_low, ci_high = wilson_score_interval(correct, total)
        summary["canonical_accuracy"][label] = {
            "config_name": cfg_name,
            "correct": correct,
            "total": total,
            "accuracy": round(acc, 4),
            "ci_95": [round(ci_low, 4), round(ci_high, 4)]
        }

        # Per tier
        summary["canonical_per_tier"][label] = {}
        for tier in ["tier_1", "tier_2", "tier_3"]:
            t_preds = [p for p in preds if p["tier"] == tier]
            t_corr = int(sum(p["score"] for p in t_preds))
            t_tot = len(t_preds)
            t_low, t_high = wilson_score_interval(t_corr, t_tot)
            summary["canonical_per_tier"][label][tier] = {
                "correct": t_corr,
                "total": t_tot,
                "accuracy": round(t_corr / t_tot, 4),
                "ci_95": [round(t_low, 4), round(t_high, 4)]
            }

        # Per corpus
        summary["canonical_per_corpus"][label] = {}
        for ds in sorted(set(p["dataset_id"] for p in preds)):
            ds_preds = [p for p in preds if p["dataset_id"] == ds]
            d_corr = int(sum(p["score"] for p in ds_preds))
            d_tot = len(ds_preds)
            d_low, d_high = wilson_score_interval(d_corr, d_tot)
            summary["canonical_per_corpus"][label][ds] = {
                "correct": d_corr,
                "total": d_tot,
                "accuracy": round(d_corr / d_tot, 4),
                "ci_95": [round(d_low, 4), round(d_high, 4)]
            }

    # Held-out accuracy
    summary["heldout_accuracy"] = {}
    for label, cfg_name in CFG_KEYS.items():
        h_preds = [p for p in heldout_preds if p["config"] == cfg_name]
        h_corr = int(sum(p["score"] for p in h_preds))
        h_tot = len(h_preds)
        h_low, h_high = wilson_score_interval(h_corr, h_tot)
        summary["heldout_accuracy"][label] = {
            "config_name": cfg_name,
            "correct": h_corr,
            "total": h_tot,
            "accuracy": round(h_corr / h_tot, 4),
            "ci_95": [round(h_low, 4), round(h_high, 4)]
        }

    # Retrieval Metrics
    for label, cfg_name in CFG_KEYS.items():
        preds = [p for p in canonical_preds if p["config"] == cfg_name]
        h1_list, h5_list, rr_list, rec_list = [], [], [], []
        for p in preds:
            qid = p["query_id"]
            targets = gt_map.get(qid, [])
            ret_hashes = p.get("retrieved_chunk_hashes", [])[:5]
            h1 = 1.0 if (ret_hashes and any(th in ret_hashes[0] or ret_hashes[0] in th for th in targets)) else 0.0
            h5 = 1.0 if any(any(th in rh or rh in th for th in targets) for rh in ret_hashes) else 0.0
            rr = 0.0
            for rank, rh in enumerate(ret_hashes):
                if any(th in rh or rh in th for th in targets):
                    rr = 1.0 / (rank + 1)
                    break
            hits = sum(1 for th in targets if any(th in rh or rh in th for rh in ret_hashes))
            rec = (hits / len(targets)) if targets else 0.0
            h1_list.append(h1)
            h5_list.append(h5)
            rr_list.append(rr)
            rec_list.append(rec)
        summary["retrieval_metrics"][label] = {
            "hit_at_1": round(float(np.mean(h1_list)), 4),
            "hit_at_5": round(float(np.mean(h5_list)), 4),
            "mrr": round(float(np.mean(rr_list)), 4),
            "recall_at_5": round(float(np.mean(rec_list)), 4)
        }

    # Statistical Contrasts (McNemar discordant pairs)
    canonical_by_q = defaultdict(dict)
    for p in canonical_preds:
        canonical_by_q[p["query_id"]][p["config"]] = p["score"]

    def calc_mcnemar(q_dict, cfg1, cfg2):
        b, c = 0, 0
        for qid, scores in q_dict.items():
            s1 = scores.get(cfg1, 0)
            s2 = scores.get(cfg2, 0)
            if s1 == 0 and s2 == 1:
                b += 1  # cfg2 won
            elif s1 == 1 and s2 == 0:
                c += 1  # cfg1 won
        p_val = float(binomtest(min(b, c), b + c, 0.5, alternative="two-sided").pvalue) if (b + c) > 0 else 1.0
        return b, c, round(p_val, 6)

    # Primary contrasts
    b_ab, c_ab, p_ab = calc_mcnemar(canonical_by_q, CFG_KEYS["A"], CFG_KEYS["B"])
    b_ac, c_ac, p_ac = calc_mcnemar(canonical_by_q, CFG_KEYS["A"], CFG_KEYS["C"])
    b_ad, c_ad, p_ad = calc_mcnemar(canonical_by_q, CFG_KEYS["A"], CFG_KEYS["D"])
    
    # Holm-Bonferroni correction across the 3 family contrasts against baseline A
    raw_ps = [("A_vs_B", p_ab), ("A_vs_C", p_ac), ("A_vs_D", p_ad)]
    sorted_ps = sorted(raw_ps, key=lambda x: x[1])
    holm_adjusted = {}
    m = len(sorted_ps)
    for rank, (name, p_val) in enumerate(sorted_ps):
        adj_p = min(1.0, p_val * (m - rank))
        holm_adjusted[name] = round(adj_p, 6)

    summary["statistical_tests"]["canonical_contrasts"] = {
        "A_vs_B": {"discordant_b": b_ab, "discordant_c": c_ab, "raw_p": p_ab, "holm_p": holm_adjusted["A_vs_B"]},
        "A_vs_C": {"discordant_b": b_ac, "discordant_c": c_ac, "raw_p": p_ac, "holm_p": holm_adjusted["A_vs_C"]},
        "A_vs_D": {"discordant_b": b_ad, "discordant_c": c_ad, "raw_p": p_ad, "holm_p": holm_adjusted["A_vs_D"]},
    }

    # Held-out contrasts
    heldout_by_q = defaultdict(dict)
    for p in heldout_preds:
        heldout_by_q[p["query_id"]][p["config"]] = p["score"]
    b_hab, c_hab, p_hab = calc_mcnemar(heldout_by_q, CFG_KEYS["A"], CFG_KEYS["B"])
    b_had, c_had, p_had = calc_mcnemar(heldout_by_q, CFG_KEYS["A"], CFG_KEYS["D"])
    summary["statistical_tests"]["heldout_contrasts"] = {
        "A_vs_B": {"discordant_b": b_hab, "discordant_c": c_hab, "raw_p": p_hab},
        "A_vs_D": {"discordant_b": b_had, "discordant_c": c_had, "raw_p": p_had},
    }

    # Latency percentiles
    for label, cfg_name in CFG_KEYS.items():
        lats = [p["latency"] for p in canonical_preds if p["config"] == cfg_name]
        summary["latency_canonical"][label] = {
            "mean": round(float(np.mean(lats)), 3),
            "std": round(float(np.std(lats)), 3),
            "p50": round(float(np.percentile(lats, 50)), 3),
            "p90": round(float(np.percentile(lats, 90)), 3),
            "p95": round(float(np.percentile(lats, 95)), 3),
            "p99": round(float(np.percentile(lats, 99)), 3),
        }
        h_lats = [p["latency"] for p in heldout_preds if p["config"] == cfg_name]
        summary["latency_heldout"][label] = {
            "mean": round(float(np.mean(h_lats)), 3),
            "std": round(float(np.std(h_lats)), 3),
            "p50": round(float(np.percentile(h_lats, 50)), 3),
            "p90": round(float(np.percentile(h_lats, 90)), 3),
            "p95": round(float(np.percentile(h_lats, 95)), 3),
            "p99": round(float(np.percentile(h_lats, 99)), 3),
        }

    # 5-Stage Root-Cause Error Taxonomy
    tax_path = DATA_REPORTS / "error_taxonomy_breakdown.json"
    if tax_path.exists():
        with open(tax_path) as f:
            tax_raw = json.load(f)["summary"]
        summary["error_taxonomy_5stage"] = tax_raw

    # Dual Oracle Routing Analysis
    queries = list(canonical_by_q.keys())
    # Oracle A (Answer-aware ceiling)
    oracle_a_ab = sum(max(canonical_by_q[q][CFG_KEYS["A"]], canonical_by_q[q][CFG_KEYS["B"]]) == 1.0 for q in queries)
    oracle_a_ac = sum(max(canonical_by_q[q][CFG_KEYS["A"]], canonical_by_q[q][CFG_KEYS["C"]]) == 1.0 for q in queries)
    oracle_a_all = sum(max(canonical_by_q[q].values()) == 1.0 for q in queries)

    # Oracle B (Retrieval-evidence aware oracle)
    def get_query_rr(qid, cfg_name):
        p = next(p for p in canonical_preds if p["query_id"] == qid and p["config"] == cfg_name)
        targets = gt_map.get(qid, [])
        ret_hashes = p.get("retrieved_chunk_hashes", [])[:5]
        for rank, rh in enumerate(ret_hashes):
            if any(th in rh or rh in th for th in targets):
                return 1.0 / (rank + 1)
        return 0.0

    ret_oracle_ab_tieA = 0
    ret_oracle_ab_tieB = 0
    for q in queries:
        rr_a = get_query_rr(q, CFG_KEYS["A"])
        rr_b = get_query_rr(q, CFG_KEYS["B"])
        if rr_b > rr_a:
            chosen_a = CFG_KEYS["B"]
            chosen_b = CFG_KEYS["B"]
        elif rr_a > rr_b:
            chosen_a = CFG_KEYS["A"]
            chosen_b = CFG_KEYS["A"]
        else:
            chosen_a = CFG_KEYS["A"]
            chosen_b = CFG_KEYS["B"]
        ret_oracle_ab_tieA += canonical_by_q[q][chosen_a]
        ret_oracle_ab_tieB += canonical_by_q[q][chosen_b]

    summary["oracle_routing"] = {
        "oracle_A_answer_aware": {
            "A_or_B": {"correct": int(oracle_a_ab), "total": len(queries), "accuracy": round(oracle_a_ab / len(queries), 4)},
            "A_or_C": {"correct": int(oracle_a_ac), "total": len(queries), "accuracy": round(oracle_a_ac / len(queries), 4)},
            "all_4_backends": {"correct": int(oracle_a_all), "total": len(queries), "accuracy": round(oracle_a_all / len(queries), 4)}
        },
        "oracle_B_retrieval_aware": {
            "tie_break_dense": {"correct": int(ret_oracle_ab_tieA), "total": len(queries), "accuracy": round(ret_oracle_ab_tieA / len(queries), 4)},
            "tie_break_sparse": {"correct": int(ret_oracle_ab_tieB), "total": len(queries), "accuracy": round(ret_oracle_ab_tieB / len(queries), 4)}
        }
    }
    # Load BM25 Isolation results if present
    bm25_iso_path = RESULTS_DIR / "bm25_isolation_results.json"
    if bm25_iso_path.exists():
        with open(bm25_iso_path) as f:
            summary["bm25_isolation"] = json.load(f)

    # Load Control experiments results if present
    ctrl_path = RESULTS_DIR / "control_experiments_summary.json"
    if ctrl_path.exists():
        with open(ctrl_path) as f:
            summary["control_experiments"] = json.load(f)

    # Save to results/summary.json and results/reproducibility_summary.json
    for out_name in ["summary.json", "reproducibility_summary.json"]:
        out_file = RESULTS_DIR / out_name
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        print(f"  ✓ Saved {out_file.name}")

    print("=" * 70)
    print("  REPRODUCIBILITY PACKAGE EXPORT COMPLETE!")
    print("=" * 70)

if __name__ == "__main__":
    main()
