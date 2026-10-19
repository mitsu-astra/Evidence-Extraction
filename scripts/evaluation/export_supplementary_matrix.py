#!/usr/bin/env python3
"""
export_supplementary_matrix.py — Full Query-Level Outcome and Failure Matrix
Paper ID: 2202 (ICICSCS 2026)

Generates results/supplementary_per_query_matrix.csv containing all 200 canonical queries
plus 50 held-out queries across all configurations (A, B, C, D) with:
- Query ID, Corpus, Tier, Category, Query Text, Expected Ground Truth
- Binary Accuracy (A, B, C, D)
- Retrieval Metrics (Hit@1, Hit@5 for A, B, C, D)
- Router Intent
- 5-Stage Root-Cause Failure Attribution (Routing, Chunking, Retrieval, Generation, Evaluation, or Correct)
"""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
DATA_REPORTS = ROOT / "data" / "reports"
RESULTS_DIR = ROOT / "results"

sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "backend" / "core"))

from rag.rag_engine import _heuristic_classify

def main():
    print("=" * 75)
    print("  EXPORTING SUPPLEMENTARY PER-QUERY FAILURE MATRIX")
    print("=" * 75)

    with open(DATA_EVAL / "raw_predictions.json") as f:
        canonical_preds = json.load(f)
    with open(DATA_EVAL / "heimvision_raw_predictions.json") as f:
        heldout_preds = json.load(f)
    with open(DATA_EVAL / "benchmark_dataset.json") as f:
        benchmark = json.load(f)

    # Ground-truth hash map
    gt_map = {item["id"]: [rid.split("_")[-1] for rid in item.get("relevant_chunk_ids", [])] for item in benchmark}

    # Taxonomy map: (query_id, config) -> failure stage
    tax_path = DATA_REPORTS / "error_taxonomy_breakdown.json"
    tax_map = {}
    if tax_path.exists():
        with open(tax_path) as f:
            tax_data = json.load(f)
        for err in tax_data.get("detailed_errors", []):
            tax_map[(err["query_id"], err["config"])] = err.get("assigned_failure_stage", "Unknown")

    cfg_names = {
        "A": "Config A (Dense Only)",
        "B": "Config B (Dense+BM25)",
        "C": "Config C (Dense+Graph)",
        "D": "Config D (Tri-Modal)",
    }

    # Organize canonical predictions by query_id
    canonical_by_q = defaultdict(dict)
    for p in canonical_preds:
        canonical_by_q[p["query_id"]][p["config"]] = p

    # Organize held-out predictions by query_id
    heldout_by_q = defaultdict(dict)
    for p in heldout_preds:
        heldout_by_q[p["query_id"]][p["config"]] = p

    def get_hits(p, targets):
        ret_hashes = p.get("retrieved_chunk_hashes", [])[:5]
        h1 = 1.0 if (ret_hashes and any(th in ret_hashes[0] or ret_hashes[0] in th for th in targets)) else 0.0
        h5 = 1.0 if any(any(th in rh or rh in th for th in targets) for rh in ret_hashes) else 0.0
        return h1, h5

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_file = RESULTS_DIR / "supplementary_per_query_matrix.csv"

    headers = [
        "query_id", "corpus", "corpus_type", "tier", "category", "query", "expected",
        "router_intent",
        "score_A", "score_B", "score_C", "score_D",
        "hit1_A", "hit5_A", "hit1_B", "hit5_B", "hit5_C", "hit5_D",
        "failure_stage_A", "failure_stage_B", "failure_stage_C", "failure_stage_D"
    ]

    rows = []

    # 1. Process 200 Canonical Queries
    for item in benchmark:
        qid = item["id"]
        q_preds = canonical_by_q.get(qid, {})
        targets = gt_map.get(qid, [])
        query_text = item["query"]
        router_intent = _heuristic_classify(query_text)

        pA = q_preds.get(cfg_names["A"], {})
        pB = q_preds.get(cfg_names["B"], {})
        pC = q_preds.get(cfg_names["C"], {})
        pD = q_preds.get(cfg_names["D"], {})

        scoreA = pA.get("score", 0.0)
        scoreB = pB.get("score", 0.0)
        scoreC = pC.get("score", 0.0)
        scoreD = pD.get("score", 0.0)

        h1_A, h5_A = get_hits(pA, targets)
        h1_B, h5_B = get_hits(pB, targets)
        _, h5_C = get_hits(pC, targets)
        _, h5_D = get_hits(pD, targets)

        failA = "Correct" if scoreA == 1.0 else tax_map.get((qid, cfg_names["A"]), "Unclassified")
        failB = "Correct" if scoreB == 1.0 else tax_map.get((qid, cfg_names["B"]), "Unclassified")
        failC = "Correct" if scoreC == 1.0 else tax_map.get((qid, cfg_names["C"]), "Unclassified")
        failD = "Correct" if scoreD == 1.0 else tax_map.get((qid, cfg_names["D"]), "Unclassified")

        rows.append([
            qid, item["dataset_id"], "Canonical", item["tier"], item["category"],
            query_text, item["expected"], router_intent,
            scoreA, scoreB, scoreC, scoreD,
            h1_A, h5_A, h1_B, h5_B, h5_C, h5_D,
            failA, failB, failC, failD
        ])

    # 2. Process 50 Held-Out Queries
    heldout_qids = sorted(heldout_by_q.keys())
    for qid in heldout_qids:
        q_preds = heldout_by_q[qid]
        pA = q_preds.get(cfg_names["A"], {})
        pB = q_preds.get(cfg_names["B"], {})
        pC = q_preds.get(cfg_names["C"], {})
        pD = q_preds.get(cfg_names["D"], {})

        query_text = pA.get("query", "")
        expected = pA.get("expected", "")
        tier = pA.get("tier", "unknown")
        router_intent = _heuristic_classify(query_text)

        scoreA = pA.get("score", 0.0)
        scoreB = pB.get("score", 0.0)
        scoreC = pC.get("score", 0.0)
        scoreD = pD.get("score", 0.0)

        failA = "Correct" if scoreA == 1.0 else "Held-Out Miss"
        failB = "Correct" if scoreB == 1.0 else "Held-Out Miss"
        failC = "Correct" if scoreC == 1.0 else "Held-Out Miss"
        failD = "Correct" if scoreD == 1.0 else "Held-Out Miss"

        rows.append([
            qid, "HeimVision K9604-W.E01", "Held-Out", tier, "forensic_heldout",
            query_text, expected, router_intent,
            scoreA, scoreB, scoreC, scoreD,
            "N/A", "N/A", "N/A", "N/A", "N/A", "N/A",
            failA, failB, failC, failD
        ])

    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    print(f"  ✓ Successfully exported {len(rows)} query evaluation rows to {out_file.name}")
    print("=" * 75)

if __name__ == "__main__":
    main()
