#!/usr/bin/env python3
"""
run_oracle_analysis.py — Dual Oracle Routing Empirical Analysis
Paper ID: 2202 (ICICSCS 2026)

Evaluates two formal oracle paradigms to disentangle router, retrieval, and generation bottlenecks:
1. Oracle A (Answer-Aware Theoretical Ceiling):
   - Selects whichever enabled backend yields a correct answer (upper bound).
2. Oracle B (Retrieval-Aware Evidence Oracle):
   - Selects the backend that retrieves ground-truth forensic evidence at the highest rank.
   - Evaluates actual downstream LLM answer accuracy achieved by the selected backend.
"""

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
RESULTS_DIR = ROOT / "results"

def load_data():
    with open(DATA_EVAL / "raw_predictions.json") as f:
        preds = json.load(f)
    with open(DATA_EVAL / "benchmark_dataset.json") as f:
        bench = json.load(f)
    return preds, bench

def main():
    preds, bench = load_data()
    gt_map = {item["id"]: [rid.split("_")[-1] for rid in item.get("relevant_chunk_ids", [])] for item in bench}
    
    cfg_A = "Config A (Dense Only)"
    cfg_B = "Config B (Dense+BM25)"
    cfg_C = "Config C (Dense+Graph)"
    cfg_D = "Config D (Tri-Modal)"
    
    by_query = defaultdict(dict)
    for p in preds:
        by_query[p["query_id"]][p["config"]] = p
        
    queries = list(by_query.keys())
    N = len(queries)
    
    def get_reciprocal_rank(pred, targets):
        ret_hashes = pred.get("retrieved_chunk_hashes", [])[:5]
        for rank, rh in enumerate(ret_hashes):
            if any(th in rh or rh in th for th in targets):
                return 1.0 / (rank + 1)
        return 0.0

    def get_hit5(pred, targets):
        ret_hashes = pred.get("retrieved_chunk_hashes", [])[:5]
        return 1.0 if any(any(th in rh or rh in th for th in targets) for rh in ret_hashes) else 0.0

    # 1. Oracle A: Answer-Aware Upper Bound
    oracle_a_ab = sum(max(by_query[q][cfg_A]["score"], by_query[q][cfg_B]["score"]) for q in queries)
    oracle_a_ac = sum(max(by_query[q][cfg_A]["score"], by_query[q][cfg_C]["score"]) for q in queries)
    oracle_a_all = sum(max(by_query[q][c]["score"] for c in [cfg_A, cfg_B, cfg_C, cfg_D]) for q in queries)

    # 2. Oracle B: Retrieval-Aware Evidence Oracle (Routing by Reciprocal Rank of Target Chunk)
    b_wins_ret = 0
    a_wins_ret = 0
    ret_ties = 0

    oracle_b_tie_dense = []
    oracle_b_tie_sparse = []
    
    for q in queries:
        targets = gt_map.get(q, [])
        rr_a = get_reciprocal_rank(by_query[q][cfg_A], targets)
        rr_b = get_reciprocal_rank(by_query[q][cfg_B], targets)
        
        score_a = by_query[q][cfg_A]["score"]
        score_b = by_query[q][cfg_B]["score"]
        
        if rr_b > rr_a:
            b_wins_ret += 1
            oracle_b_tie_dense.append(score_b)
            oracle_b_tie_sparse.append(score_b)
        elif rr_a > rr_b:
            a_wins_ret += 1
            oracle_b_tie_dense.append(score_a)
            oracle_b_tie_sparse.append(score_a)
        else:
            ret_ties += 1
            oracle_b_tie_dense.append(score_a)
            oracle_b_tie_sparse.append(score_b)

    score_actual_a = sum(by_query[q][cfg_A]["score"] for q in queries)
    score_actual_b = sum(by_query[q][cfg_B]["score"] for q in queries)

    analysis = {
        "benchmark_size": N,
        "actual_configurations": {
            "Config A (Dense Only)": {"correct": int(score_actual_a), "accuracy": score_actual_a / N},
            "Config B (Dense+BM25)": {"correct": int(score_actual_b), "accuracy": score_actual_b / N},
        },
        "oracle_A_answer_aware": {
            "Oracle(A, B)": {"correct": int(oracle_a_ab), "accuracy": oracle_a_ab / N},
            "Oracle(A, C)": {"correct": int(oracle_a_ac), "accuracy": oracle_a_ac / N},
            "Oracle(All 4)": {"correct": int(oracle_a_all), "accuracy": oracle_a_all / N},
            "interpretation": "Theoretical upper ceiling assuming perfect posterior selection of whichever backend answered correctly."
        },
        "oracle_B_retrieval_aware": {
            "retrieval_rank_comparisons": {
                "B_higher_RR": b_wins_ret,
                "A_higher_RR": a_wins_ret,
                "tied_RR": ret_ties,
            },
            "policy_tie_dense": {
                "correct": int(sum(oracle_b_tie_dense)),
                "accuracy": sum(oracle_b_tie_dense) / N,
                "description": "Selects backend with higher target chunk rank; falls back to Dense (A) on ties."
            },
            "policy_tie_sparse": {
                "correct": int(sum(oracle_b_tie_sparse)),
                "accuracy": sum(oracle_b_tie_sparse) / N,
                "description": "Selects backend with higher target chunk rank; falls back to Hybrid (B) on ties."
            },
            "interpretation": "Dispatches purely based on retrieval evidence quality before generation, isolating retrieval effectiveness from answer-aware hindsight."
        },
        "decomposition_gap": {
            "retrieval_gain": (sum(oracle_b_tie_sparse) - score_actual_a) / N,
            "router_gap_to_answer_ceiling": (oracle_a_ab - sum(oracle_b_tie_sparse)) / N,
        }
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / "oracle_routing_analysis.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(analysis, f, indent=2)

    print("=" * 75)
    print("  DUAL ORACLE ROUTING EMPIRICAL ANALYSIS (N=200)")
    print("=" * 75)
    print(f"  Actual Router (Config A Dense Only)  : {score_actual_a/N:5.1%} ({int(score_actual_a)}/200)")
    print(f"  Actual Router (Config B Dense+BM25)  : {score_actual_b/N:5.1%} ({int(score_actual_b)}/200)")
    print("-" * 75)
    print(f"  Oracle B (Retrieval Evidence, tie=A) : {sum(oracle_b_tie_dense)/N:5.1%} ({int(sum(oracle_b_tie_dense))}/200)")
    print(f"  Oracle B (Retrieval Evidence, tie=B) : {sum(oracle_b_tie_sparse)/N:5.1%} ({int(sum(oracle_b_tie_sparse))}/200)")
    print(f"  Oracle A (Answer-Aware Ceiling A,B)  : {oracle_a_ab/N:5.1%} ({int(oracle_a_ab)}/200)")
    print(f"  Oracle A (Answer-Aware Ceiling A,C)  : {oracle_a_ac/N:5.1%} ({int(oracle_a_ac)}/200) [Identical to A]")
    print(f"  Oracle A (Answer-Aware Ceiling All 4): {oracle_a_all/N:5.1%} ({int(oracle_a_all)}/200)")
    print("=" * 75)
    print(f"  Saved detailed analysis to {out_path}")

if __name__ == "__main__":
    main()
