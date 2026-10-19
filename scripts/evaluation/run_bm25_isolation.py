#!/usr/bin/env python3
"""
run_bm25_isolation.py — Causal Isolation of Lexical Complementarity vs. Candidate Expansion
Paper ID: 2202 (ICICSCS 2026)

Evaluates 4 retrieval conditions across all 200 benchmark queries:
1. Dense-20: Top-20 dense semantic candidates -> top-5 context
2. BM25-20: Top-20 BM25 lexical candidates -> top-5 context
3. Dense-40: Top-40 dense semantic candidates -> top-5 context (tests candidate volume)
4. Dense+BM25 RRF: Top-20 dense + top-20 BM25 fused via RRF (k=60) -> top-5 context

Computes Hit@1, Hit@5, Recall@5, and MRR overall and per tier to isolate whether
performance gains are driven by candidate volume or lexical-semantic complementarity.
"""

import csv
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
RESULTS_DIR = ROOT / "results"

sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "backend" / "core"))

from paths import CHROMADB_DIR_STR
from rag.rag_engine import (
    _detect_query_artifact,
    _get_chroma,
    _get_embed_model,
    _perform_raw_chroma_query,
)

def rrf_merge(dense_hits, bm25_hits, top_k=5, rrf_k=60):
    rrf_scores = {}
    hit_map = {}
    
    import hashlib
    def _hit_id(hit):
        return hashlib.sha256(hit["text"].encode("utf-8")).hexdigest()[:16]

    for rank, hit in enumerate(dense_hits):
        hid = _hit_id(hit)
        rrf_scores[hid] = rrf_scores.get(hid, 0.0) + 1.0 / (rrf_k + rank + 1)
        hit_map[hid] = hit

    for rank, hit in enumerate(bm25_hits):
        hid = _hit_id(hit)
        rrf_scores[hid] = rrf_scores.get(hid, 0.0) + 1.0 / (rrf_k + rank + 1)
        hit_map[hid] = hit

    sorted_hids = sorted(rrf_scores.keys(), key=lambda h: rrf_scores[h], reverse=True)
    return [hit_map[hid] for hid in sorted_hids[:top_k]]

def evaluate_retrieval_condition(ret_chunks, targets):
    ret_hashes = [c.get("hash") for c in ret_chunks[:5]]
    h1 = 1.0 if (ret_hashes and any(th in ret_hashes[0] or ret_hashes[0] in th for th in targets)) else 0.0
    h5 = 1.0 if any(any(th in rh or rh in th for th in targets) for rh in ret_hashes) else 0.0
    rr = 0.0
    for rank, rh in enumerate(ret_hashes):
        if any(th in rh or rh in th for th in targets):
            rr = 1.0 / (rank + 1)
            break
    hits = sum(1 for th in targets if any(th in rh or rh in th for rh in ret_hashes))
    rec = (hits / len(targets)) if targets else 0.0
    return h1, h5, rr, rec

def main():
    print("=" * 75)
    print("  RUNNING BM25 ISOLATION EXPERIMENT (N=200)")
    print("=" * 75)

    with open(DATA_EVAL / "benchmark_dataset.json") as f:
        benchmark = json.load(f)

    dataset_to_collection = {
        "2020JimmyWilson.E01": "forensic_forensic_eval_jimmywilson",
        "nps-2008-jean.E01": "forensic_forensic_nps_2008_jean",
    }

    chroma = _get_chroma()
    model = _get_embed_model()

    # Load BM25 indices
    bm25_indices = {}
    for ds, cname in dataset_to_collection.items():
        pkl_path = os.path.join(CHROMADB_DIR_STR, f"{cname}_bm25.pkl")
        if os.path.exists(pkl_path):
            with open(pkl_path, "rb") as f:
                bm25_indices[cname] = pickle.load(f)

    # Collections
    collections = {
        cname: chroma.get_collection(cname)
        for cname in dataset_to_collection.values()
    }

    conditions = ["Dense-20", "BM25-20", "Dense-40", "Dense+BM25 RRF"]
    results = {c: {"h1": [], "h5": [], "mrr": [], "rec": []} for c in conditions}
    tier_results = {c: {"tier_1": {"h5": []}, "tier_2": {"h5": []}, "tier_3": {"h5": []}} for c in conditions}

    import hashlib

    for idx, item in enumerate(benchmark):
        qid = item["id"]
        q = item["query"]
        ds = item["dataset_id"]
        tier = item["tier"]
        targets = [rid.split("_")[-1] for rid in item.get("relevant_chunk_ids", [])]

        cname = dataset_to_collection[ds]
        coll = collections[cname]
        bm_data = bm25_indices[cname]

        # 1. Embed query
        q_vec = model.encode([q], show_progress_bar=False).tolist()
        cat = _detect_query_artifact(q)
        where = {"artifact_type": cat} if cat else None

        # 2. Dense top-40
        dense_hits_40 = _perform_raw_chroma_query(coll, q_vec, n=40, where=where)
        for h in dense_hits_40:
            h["hash"] = hashlib.sha256(h["text"].encode("utf-8")).hexdigest()[:16]

        dense_hits_20 = dense_hits_40[:20]

        # 3. BM25 top-20
        bm25 = bm_data["bm25"]
        texts = bm_data["texts"]
        metas = bm_data["metadatas"]
        ids = bm_data.get("ids", [])
        q_toks = q.lower().split()
        bm_scores = bm25.get_scores(q_toks)
        top_idx = np.argsort(bm_scores)[::-1][:20]
        max_s = max(bm_scores) if max(bm_scores) > 0 else 1.0

        bm25_hits_20 = []
        for i in top_idx:
            if bm_scores[i] <= 0:
                continue
            meta = metas[i]
            if cat and meta.get("artifact_type") != cat:
                continue
            text = texts[i]
            bm25_hits_20.append({
                "chunk_id": ids[i] if i < len(ids) else "",
                "text": text,
                "hash": hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
                "source": meta.get("source", "unknown"),
                "distance": 1.0 - (bm_scores[i] / max_s),
                "artifact_type": meta.get("artifact_type", "general"),
            })

        # 4. Dense + BM25 RRF
        rrf_hits_5 = rrf_merge(dense_hits_20, bm25_hits_20, top_k=5, rrf_k=60)

        # Evaluate all 4 conditions (taking top-5 context)
        chunks_map = {
            "Dense-20": dense_hits_20[:5],
            "BM25-20": bm25_hits_20[:5],
            "Dense-40": dense_hits_40[:5],
            "Dense+BM25 RRF": rrf_hits_5,
        }

        for cond, chunks in chunks_map.items():
            h1, h5, rr, rec = evaluate_retrieval_condition(chunks, targets)
            results[cond]["h1"].append(h1)
            results[cond]["h5"].append(h5)
            results[cond]["mrr"].append(rr)
            results[cond]["rec"].append(rec)
            tier_results[cond][tier]["h5"].append(h5)

    print(f"\n{'Condition':<20} {'Hit@1':>8} {'Hit@5':>8} {'Recall@5':>10} {'MRR':>8} {'T2 Hit@5':>10}")
    print("-" * 68)

    summary_out = {}
    for cond in conditions:
        h1_m = float(np.mean(results[cond]["h1"]))
        h5_m = float(np.mean(results[cond]["h5"]))
        rec_m = float(np.mean(results[cond]["rec"]))
        mrr_m = float(np.mean(results[cond]["mrr"]))
        t2_h5 = float(np.mean(tier_results[cond]["tier_2"]["h5"]))
        print(f"{cond:<20} {h1_m:>7.1%} {h5_m:>7.1%} {rec_m:>9.1%} {mrr_m:>8.3f} {t2_h5:>9.1%}")
        summary_out[cond] = {
            "hit_at_1": round(h1_m, 4),
            "hit_at_5": round(h5_m, 4),
            "recall_at_5": round(rec_m, 4),
            "mrr": round(mrr_m, 4),
            "tier_2_hit_at_5": round(t2_h5, 4),
        }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_DIR / "bm25_isolation_results.json", "w", encoding="utf-8") as f:
        json.dump(summary_out, f, indent=2)

    with open(RESULTS_DIR / "bm25_isolation_table.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Condition", "Hit@1", "Hit@5", "Recall@5", "MRR", "Tier-2 Hit@5"])
        for cond in conditions:
            writer.writerow([
                cond,
                f"{summary_out[cond]['hit_at_1']:.1%}",
                f"{summary_out[cond]['hit_at_5']:.1%}",
                f"{summary_out[cond]['recall_at_5']:.1%}",
                f"{summary_out[cond]['mrr']:.3f}",
                f"{summary_out[cond]['tier_2_hit_at_5']:.1%}",
            ])

    print("=" * 75)
    print("  BM25 ISOLATION EXPERIMENT COMPLETE!")
    print("=" * 75)

if __name__ == "__main__":
    main()
