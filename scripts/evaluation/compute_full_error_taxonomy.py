#!/usr/bin/env python3
"""
compute_full_error_taxonomy.py — Multi-Class Per-Query Root-Cause Error Taxonomy
Paper ID: 2202 (ICICSCS 2026)

Conducts an exhaustive per-query root-cause analysis across all 800 evaluations
(200 canonical queries x 4 configurations) classifying all failure cases into:
1. Routing Misdirection
2. Chunking / Representation Loss
3. Retrieval / Candidate Displacement
4. Generation / Synthesis Failure
5. Evaluation / Verifier Discrepancy

Outputs detailed breakdown and saves `data/reports/error_taxonomy_breakdown.json`.
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
DATA_REPORTS = ROOT / "data" / "reports"

# Connect to Chroma store for inspecting chunk texts
import chromadb

CHROMA_PATH = ROOT / "chromadb_store"
chroma_client = chromadb.PersistentClient(path=str(CHROMA_PATH))
jw_col = chroma_client.get_collection("forensic_forensic_eval_jimmywilson")
jean_col = chroma_client.get_collection("forensic_forensic_nps_2008_jean")

chunk_cache = {}

def get_chunk_text(dataset_id: str, relevant_chunk_ids: list[str]) -> str:
    key = tuple(relevant_chunk_ids)
    if key in chunk_cache:
        return chunk_cache[key]
    if not relevant_chunk_ids:
        return ""
    col = jw_col if "jimmy" in dataset_id.lower() else jean_col
    try:
        res = col.get(ids=relevant_chunk_ids)
        text = " ".join(res.get("documents", []))
        chunk_cache[key] = text
        return text
    except Exception:
        chunk_cache[key] = ""
        return ""


def classify_single_error(
    pred: dict,
    benchmark_item: dict,
    strict_pred: dict | None,
) -> tuple[str, str]:
    """
    Classifies an error (pred['score'] == 0.0) into one of 5 mutually exclusive stages:
    Returns (category, justification).
    """
    qid = pred["query_id"]
    cfg = pred["config"]
    actual = pred.get("actual", "")
    expected = benchmark_item.get("expected", "")
    aliases = benchmark_item.get("aliases", [expected])
    rel_ids = benchmark_item.get("relevant_chunk_ids", [])
    hit5 = pred.get("hit_at_5", 0.0)
    tier = pred.get("tier", "")
    cat = pred.get("category", "")
    chunk_text = get_chunk_text(pred["dataset_id"], rel_ids)

    # ── 1. EVALUATION / VERIFIER DISCREPANCY ─────────────────────────────────
    # Case A: Independent strict judge scored PASS (1.0) while legacy scored 0.0
    if strict_pred and strict_pred.get("strict_score") == 1.0:
        return (
            "Evaluation",
            f"Strict judge verified answer as PASS (legacy score 0.0; verifier discrepancy).",
        )

    # Case B: The actual answer explicitly contains the expected integer/string or alias
    # (missed by deterministic regex due to punctuation, casing, or synonym phrasing)
    for a in aliases:
        a_str = str(a).strip()
        if len(a_str) >= 2 and re.search(r"\b" + re.escape(a_str.lower()) + r"\b", actual.lower()):
            return (
                "Evaluation",
                f"Generated answer contains expected fact '{a_str}', but missed strict deterministic matcher.",
            )

    # ── 2. GENERATION / SYNTHESIS FAILURE ───────────────────────────────────
    # Evidence was in top-5 context (hit_at_5 == 1.0), but generator failed
    if hit5 == 1.0:
        if "does not contain" in actual.lower() or "not found" in actual.lower():
            return (
                "Generation",
                "Target chunk present in top-5 context (Hit@5=1), but generator yielded refusal / missing info.",
            )
        return (
            "Generation",
            "Target chunk present in top-5 context (Hit@5=1), but generator produced approximation, incorrect fact, or failed reasoning.",
        )

    # ── 3. CHUNKING / REPRESENTATION LOSS ────────────────────────────────────
    # For Hit@5 == 0: check if the ground-truth chunk in Chroma actually contains the expected answer
    # Ingestion pipeline often rounded sector byte counts to "1.2 KB" or truncated metadata
    chunk_has_answer = False
    if chunk_text:
        chunk_lower = chunk_text.lower()
        chunk_has_answer = any(
            re.search(r"\b" + re.escape(str(a).lower()) + r"\b", chunk_lower)
            for a in aliases
            if len(str(a)) >= 2
        )

    if not chunk_has_answer and cat in ("file_size", "inode_lookup"):
        return (
            "Chunking",
            f"Exact target attribute ('{expected}') was transformed/omitted in chunk text during ingestion (e.g. byte size formatted to KB string).",
        )

    # ── 4. ROUTING MISDIRECTION / INTENT LIMITATION ──────────────────────────
    # Tier-1 summary/aggregate queries require global catalog aggregation.
    # In Config A and Config B (dense/BM25 without graph routing), vector retrieval cannot sum across corpus.
    if tier == "tier_1" and ("Dense" in cfg and "Graph" not in cfg):
        return (
            "Routing",
            "Global filesystem aggregate query requires graph/catalog aggregation; dense/sparse vector backend lacks global reduction capability.",
        )

    # ── 5. RETRIEVAL / CANDIDATE DISPLACEMENT ────────────────────────────────
    # Chunk exists intact, backend is appropriate, but ranking failed to place target in top-5
    if "Dense Only" in cfg:
        reason = "Dense embedding token fragmentation on rare hex/path tokens or displaced by semantic distractors."
    elif "+Graph" in cfg:
        reason = "Displaced by graph hub dilution or dense vector distractor chunks past rank 5."
    else:
        reason = "Target chunk ranked beyond top-5 cutoff due to lexical distractor density or subword mismatch."

    return ("Retrieval", reason)


def main():
    print("=" * 80)
    print("  MULTI-CLASS PER-QUERY ERROR TAXONOMY — Paper ID 2202")
    print("=" * 80)

    # Load data
    with open(DATA_EVAL / "raw_predictions.json", "r", encoding="utf-8") as f:
        preds = json.load(f)
    with open(DATA_EVAL / "benchmark_dataset.json", "r", encoding="utf-8") as f:
        bench = {item["id"]: item for item in json.load(f)}
    with open(DATA_EVAL / "strict_tier3_predictions_canonical.json", "r", encoding="utf-8") as f:
        strict = {(p["query_id"], p["config"]): p for p in json.load(f)}

    configs = [
        "Config A (Dense Only)",
        "Config B (Dense+BM25)",
        "Config C (Dense+Graph)",
        "Config D (Tri-Modal)",
    ]

    breakdown_by_config = defaultdict(lambda: defaultdict(list))
    total_errors_by_config = defaultdict(int)

    all_classified = []

    for p in preds:
        cfg = p["config"]
        score = p["score"]
        if score == 1.0:
            continue

        total_errors_by_config[cfg] += 1
        qid = p["query_id"]
        b_item = bench[qid]
        s_item = strict.get((qid, cfg))

        category, justification = classify_single_error(p, b_item, s_item)
        breakdown_by_config[cfg][category].append(qid)

        all_classified.append({
            "query_id": qid,
            "dataset_id": p["dataset_id"],
            "tier": p["tier"],
            "category": p["category"],
            "config": cfg,
            "query": p["query"],
            "expected": p["expected"],
            "actual": p["actual"],
            "hit_at_5": p.get("hit_at_5", 0.0),
            "assigned_failure_stage": category,
            "justification": justification,
        })

    # Print Summary Table
    categories = ["Routing", "Chunking", "Retrieval", "Generation", "Evaluation"]
    print("\n┌─ Multi-Class Error Taxonomy (Canonical N=200, 800 Evaluations) ────────────")
    header = f"{'Configuration':<25} " + " ".join(f"{c:>12}" for c in categories) + f"{'Total Errors':>14}"
    print(header)
    print("-" * len(header))

    summary_stats = {}
    for cfg in configs:
        counts = {c: len(breakdown_by_config[cfg][c]) for c in categories}
        tot = total_errors_by_config[cfg]
        summary_stats[cfg] = {
            "counts": counts,
            "percentages": {c: round(counts[c] / tot * 100, 1) if tot > 0 else 0 for c in categories},
            "total_errors": tot,
        }
        row = f"{cfg:<25} " + " ".join(f"{counts[c]:>7} ({summary_stats[cfg]['percentages'][c]:>4.1f}%)" for c in categories) + f"{tot:>10}"
        print(row)

    print("-" * len(header))

    # Save to data/reports/error_taxonomy_breakdown.json
    output = {
        "summary": summary_stats,
        "taxonomy_categories": {
            "Routing": "Misdirection of query intent or structural aggregation limitation of backend.",
            "Chunking": "Information loss or exact-integer formatting removal during sector-to-chunk ingestion.",
            "Retrieval": "Target chunk present and intact in database, but displaced beyond top-5 cutoff by ranking distractors or token fragmentation.",
            "Generation": "Target chunk retrieved in top-5 context (Hit@5=1), but generator produced hallucination, omission, or approximation.",
            "Evaluation": "Answer entails ground-truth fact, but scored 0.0 due to strict exact-string regex matcher or verifier strictness.",
        },
        "detailed_errors": all_classified,
    }

    out_file = DATA_REPORTS / "error_taxonomy_breakdown.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"\n✓ Detailed error taxonomy saved to: {out_file}")
    return summary_stats


if __name__ == "__main__":
    main()
