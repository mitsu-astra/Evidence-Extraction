"""
Empirical Concurrency and Throughput Benchmark for Forensic Retrieval Pipeline.

Measures multi-worker throughput (Queries Per Second, QPS) and latency across
all 200 benchmark queries (Benchmark v3) for all 4 system configurations:
- Config A: Dense Only
- Config B: Dense + BM25 (RRF fusion)
- Config C: Dense + Graph
- Config D: Tri-Modal (Dense + BM25 + Graph)

Evaluates concurrent execution with 1, 2, and 4 worker threads.
Saves measured empirical metrics to results/concurrency_throughput_benchmark.json.
"""

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

# Ensure repository root and backend are on PYTHONPATH
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))
sys.path.insert(0, str(BASE_DIR / "backend"))

from backend.rag.rag_engine import (
    _get_chroma,
    _get_embed_model,
    retrieve_context,
    retrieve_graph_context,
    classify_query_intent,
)

DATASET_TO_COLLECTION = {
    "2020JimmyWilson.E01": "forensic_forensic_eval_jimmywilson",
    "nps-2008-jean.E01": "forensic_forensic_nps_2008_jean",
}

def execute_single_retrieval(item: dict, mode: str) -> float:
    """Executes retrieval for a single benchmark query and returns elapsed seconds."""
    qid = item["id"]
    query = item["query"]
    dataset_id = item["dataset_id"]
    collection_name = DATASET_TO_COLLECTION[dataset_id]

    t0 = time.perf_counter()
    if mode == "A":
        # Dense only
        _ = retrieve_context(collection_name, query, top_k=5, enable_bm25=False)
    elif mode == "B":
        # Dense + BM25
        _ = retrieve_context(collection_name, query, top_k=5, enable_bm25=True)
    elif mode == "C":
        # Dense + Graph
        intent = classify_query_intent(query)
        if intent == "GRAPH":
            g_hits = retrieve_graph_context(collection_name, query)
            v_hits = retrieve_context(collection_name, query, top_k=3, enable_bm25=False)
            _ = g_hits + v_hits
        else:
            _ = retrieve_context(collection_name, query, top_k=5, enable_bm25=False)
    elif mode == "D":
        # Tri-modal: Dense + BM25 + Graph
        intent = classify_query_intent(query)
        if intent == "GRAPH":
            g_hits = retrieve_graph_context(collection_name, query)
            v_hits = retrieve_context(collection_name, query, top_k=3, enable_bm25=True)
            _ = g_hits + v_hits
        else:
            _ = retrieve_context(collection_name, query, top_k=5, enable_bm25=True)
    else:
        raise ValueError(f"Unknown mode: {mode}")

    t1 = time.perf_counter()
    return t1 - t0

def benchmark_run(queries: list, mode: str, num_workers: int) -> dict:
    """Runs all benchmark queries under num_workers threads and records wall-clock time."""
    latencies = []
    wall_start = time.perf_counter()

    if num_workers == 1:
        for q in queries:
            lat = execute_single_retrieval(q, mode)
            latencies.append(lat)
    else:
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = [executor.submit(execute_single_retrieval, q, mode) for q in queries]
            for f in futures:
                latencies.append(f.result())

    wall_end = time.perf_counter()
    total_wall_time = wall_end - wall_start
    n_queries = len(queries)
    qps = n_queries / total_wall_time

    return {
        "num_queries": n_queries,
        "num_workers": num_workers,
        "wall_time_seconds": round(total_wall_time, 3),
        "qps": round(qps, 2),
        "mean_latency_ms": round(float(np.mean(latencies)) * 1000, 2),
        "median_latency_ms": round(float(np.median(latencies)) * 1000, 2),
        "p95_latency_ms": round(float(np.percentile(latencies, 95)) * 1000, 2),
        "std_latency_ms": round(float(np.std(latencies)) * 1000, 2),
    }

def main():
    print("=" * 80)
    print("EMPIRICAL CONCURRENCY & THROUGHPUT BENCHMARK (N=200 BENCHMARK QUERIES)")
    print("=" * 80)

    # 1. Warm-up models and connections
    print("Initializing embedding models, Chroma client, and query router...")
    _get_embed_model()
    _get_chroma()
    classify_query_intent("Test query initialization")

    # 2. Load benchmark dataset
    benchmark_file = BASE_DIR / "data" / "eval" / "benchmark_dataset.json"
    with open(benchmark_file, "r", encoding="utf-8") as f:
        queries = json.load(f)
    print(f"Loaded {len(queries)} queries from {benchmark_file}")

    configs = ["A", "B", "C", "D"]
    config_names = {
        "A": "Config A (Dense Only)",
        "B": "Config B (Dense+BM25)",
        "C": "Config C (Dense+Graph)",
        "D": "Config D (Tri-Modal)",
    }
    worker_levels = [1, 2, 4]

    results = {
        "metadata": {
            "num_queries": len(queries),
            "hardware": "macOS M-series / local CPU threads",
            "benchmark_dataset": str(benchmark_file),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        },
        "configurations": {},
    }

    print("\nRunning multi-worker retrieval throughput benchmarks:")
    print("-" * 80)
    print(f"{'Config':<26} {'Workers':<10} {'Wall Time (s)':<15} {'QPS':<10} {'Mean Lat (ms)':<15}")
    print("-" * 80)

    for cfg in configs:
        results["configurations"][cfg] = {
            "name": config_names[cfg],
            "runs": {},
        }
        for w in worker_levels:
            res = benchmark_run(queries, cfg, w)
            results["configurations"][cfg]["runs"][f"{w}_worker"] = res
            print(f"{config_names[cfg]:<26} {w:<10} {res['wall_time_seconds']:<15.3f} {res['qps']:<10.2f} {res['mean_latency_ms']:<15.2f}")

    # Compute scaling speedup
    for cfg in configs:
        qps_1 = results["configurations"][cfg]["runs"]["1_worker"]["qps"]
        for w in worker_levels:
            current_qps = results["configurations"][cfg]["runs"][f"{w}_worker"]["qps"]
            speedup = round(current_qps / qps_1, 2)
            results["configurations"][cfg]["runs"][f"{w}_worker"]["speedup_vs_1w"] = speedup

    out_path = BASE_DIR / "results" / "concurrency_throughput_benchmark.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print("-" * 80)
    print(f"\n[SUCCESS] Benchmark complete! Results saved to:\n  {out_path}\n")

if __name__ == "__main__":
    main()
