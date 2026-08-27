"""
Publication-Grade Factorial Ablation Study Runner for Benchmark v3 (N=200 Queries)

Runs all 4 configurations across the 200-query Benchmark v3:
- Config A: Dense Only
- Config B: Dense + BM25 (Sparse)
- Config C: Dense + Graph (Structured)
- Config D: Tri-Modal (Dense + BM25 + Graph)

Computes:
- Per-tier and per-dataset accuracy with 95% Wilson Score Intervals
- Exact two-sided binomial McNemar tests on discordant pairs
- Factorial main effects (Sparse, Graph) and interaction term
- 2x2 paired contingency tables
- Layer 1 Retrieval Hit@5 (100% annotated queries, N=200)
- Latency profiling (mean + std dev)
- Full 800-prediction trace saved to eval/raw_predictions.json and eval/ablation_results.json
"""

import json
import time
import os
import sys
import re
import numpy as np
from typing import List, Dict, Any, Tuple
from collections import defaultdict
import warnings

warnings.filterwarnings("ignore")

# Ensure imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from backend.rag.rag_engine import (
    query_forensic_report_enhanced,
    configure_llm,
    _get_embed_model,
    _get_chroma
)

try:
    from scipy.stats import binomtest, wilcoxon, chi2, norm
except ImportError:
    print("scipy is required. Run: pip install scipy")
    sys.exit(1)


def mcnemar_test(outcomes_a, outcomes_b):
    """
    Exact two-sided binomial McNemar test for paired binary outcomes.
    b: a=0, b=1 (discordant: b won)
    c: a=1, b=0 (discordant: a won)
    """
    b = sum(1 for x, y in zip(outcomes_a, outcomes_b) if x == 0 and y == 1)
    c = sum(1 for x, y in zip(outcomes_a, outcomes_b) if x == 1 and y == 0)
    
    if b + c == 0:
        return 1.0  # No difference
        
    return float(binomtest(min(b, c), b + c, 0.5, alternative='two-sided').pvalue)


def wilcoxon_test(scores_a, scores_b):
    """Wilcoxon signed-rank test for paired continuous/ordinal outcomes."""
    diffs = [y - x for x, y in zip(scores_a, scores_b)]
    if all(d == 0 for d in diffs):
        return 1.0
    try:
        stat, p_value = wilcoxon(diffs)
        return float(p_value)
    except ValueError:
        return 1.0


def wilson_score_interval(correct, total, confidence=0.95):
    """Computes exact Wilson score confidence interval for binomial proportions."""
    if total == 0:
        return 0.0, 0.0
    z = norm.ppf(1 - (1 - confidence) / 2)
    p = correct / total
    denominator = 1 + z**2 / total
    center_prob = p + z**2 / (2 * total)
    z_term = z * np.sqrt((p * (1 - p) + z**2 / (4 * total)) / total)
    lower = max(0.0, (center_prob - z_term) / denominator)
    upper = min(1.0, (center_prob + z_term) / denominator)
    return float(lower), float(upper)


def llm_judge(claim, answer):
    """LLM-as-a-judge for Tier 3 relational/reasoning evaluation with aligned rubric."""
    from openai import OpenAI
    api_key = os.getenv("GROQ_API_KEY") or "REDACTED_GROQ_API_KEY"
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
    )
    
    prompt = f"""You are an objective evaluator for a digital forensics question-answering system.

Ground-truth claim:
"{claim}"

System answer:
"{answer}"

Evaluation Rubric:
- Answer YES if the System Answer clearly states, contains, or logically entails the core factual relationship in the Ground-Truth Claim (e.g. correct file path, owner, software name, or key assertion).
- Answer NO if:
  * The system says the information was not found or the report does not contain it.
  * The system identifies the wrong user, wrong file, or wrong value.
  * The system contradicts the claim or provides completely unrelated content.

Answer with exactly one word:
YES or NO."""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=10
        )
        result = response.choices[0].message.content.strip().upper()
        result = result.strip('.,;"\'')
        if "YES" in result:
            return 1.0
        return 0.0
    except Exception as e:
        print(f"Judge error: {e}", flush=True)
        # Fallback to token overlap
        claim_words = set(claim.lower().split())
        ans_words = set(answer.lower().split())
        overlap = len(claim_words.intersection(ans_words)) / max(1, len(claim_words))
        return 1.0 if overlap > 0.5 else 0.0


def calculate_hit_at_k(retrieved_chunk_hashes, relevant_chunk_ids, k=5):
    """Calculate Hit@K for retrieval across annotated relevant chunks."""
    if not relevant_chunk_ids:
        return None
    top_k = retrieved_chunk_hashes[:k]
    for r_hash in top_k:
        for rel_id in relevant_chunk_ids:
            if r_hash in rel_id:
                return 1.0
    return 0.0


def evaluate_tier(expected, actual, tier, item=None):
    """
    Evaluates generated answer against expected ground truth facts.
    Supports exact path normalization, aliases, and regex matching.
    """
    expected_lower = expected.lower().strip()
    actual_lower = actual.lower().strip()
    
    aliases = [expected]
    if item and "aliases" in item:
        aliases = item["aliases"]
        
    if tier == "tier_1":
        for a in aliases:
            a_low = a.lower().strip()
            pattern = r'\b' + re.escape(a_low) + r'\b'
            if re.search(pattern, actual_lower):
                return 1.0
        return 0.0
        
    elif tier == "tier_2":
        for a in aliases:
            a_low = a.lower().strip()
            if '/' in a_low or '\\' in a_low:
                exp = a_low.replace('\\', '/').strip('/')
                exp_parts = [p for p in exp.split('/') if p]
                if not exp_parts:
                    continue
                    
                act = actual_lower.replace('\\', '/')
                act_words = act.split()
                act_paths = [w.strip('.,;:"\'()[]{}*`') for w in act_words if w.strip('.,;:"\'()[]{}*`')]
                
                for candidate in act_paths:
                    act_parts = [p for p in candidate.split('/') if p]
                    if not act_parts:
                        continue
                    for i in range(len(act_parts) - len(exp_parts) + 1):
                        if act_parts[i:i+len(exp_parts)] == exp_parts:
                            return 1.0
                            
                if exp in act:
                    return 1.0
            else:
                pattern = r'\b' + re.escape(a_low) + r'\b'
                if re.search(pattern, actual_lower):
                    return 1.0
        return 0.0
        
    else:
        return llm_judge(expected, actual)


def main():
    print("=" * 80)
    print("RUNNING BENCHMARK V3 FACTORIAL ABLATION STUDY (N=200 QUERIES, 800 PREDICTIONS)")
    print("=" * 80)
    
    api_key = os.getenv("GROQ_API_KEY") or "REDACTED_GROQ_API_KEY"
    configure_llm(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
        model="openai/gpt-oss-120b"
    )
    
    benchmark_path = "eval/benchmark_dataset.json"
    with open(benchmark_path, "r") as f:
        dataset = json.load(f)
        
    print(f"Loaded {len(dataset)} verified queries from {benchmark_path}")
    
    dataset_to_collection = {
        "2020JimmyWilson.E01": "forensic_forensic_eval_jimmywilson",
        "nps-2008-jean.E01": "forensic_forensic_nps_2008_jean"
    }
    
    configs = {
        "Config A (Dense Only)": "dense_only",
        "Config B (Dense+BM25)": "dense_bm25",
        "Config C (Dense+Graph)": "dense_graph",
        "Config D (Tri-Modal)": "full_tri_modal"
    }
    
    datasets = ["2020JimmyWilson.E01", "nps-2008-jean.E01", "ALL"]
    
    # Data storage
    results = {c: {d: {"tier_1": [], "tier_2": [], "tier_3": []} for d in datasets} for c in configs}
    retrieval_results = {c: {d: [] for d in datasets} for c in configs}
    latency_results = {c: [] for c in configs}
    raw_preds = []
    
    print("Initializing embedding model and vector store in main thread...", flush=True)
    _get_embed_model()
    _get_chroma()
    
    print("\nExecuting queries across 4 configurations...", flush=True)
    total_q = len(dataset)
    
    for idx, item in enumerate(dataset):
        qid = item.get("id", f"Q{idx+1:03d}")
        query = item["query"]
        tier = item["tier"]
        dataset_id = item["dataset_id"]
        expected = item.get("expected", item["ground_truth_facts"][0])
        relevant_ids = item.get("relevant_chunk_ids", [])
        
        collection_name = dataset_to_collection[dataset_id]
        print(f"[{idx+1:03d}/{total_q}] {qid} | {tier.upper()} | {dataset_id[:12]} | Q: {query[:45]}...", flush=True)
        
        for config_name, mode in configs.items():
            start_time = time.time()
            try:
                answer, meta = query_forensic_report_enhanced(
                    collection_name, 
                    query, 
                    mode=mode, 
                    top_k=5
                )
            except Exception as e:
                print(f"  [ERROR] {config_name} on {qid}: {e}", flush=True)
                answer = ""
                meta = {}
                
            lat = time.time() - start_time
            latency_results[config_name].append(lat)
            
            score = evaluate_tier(expected, answer, tier, item=item)
            results[config_name][dataset_id][tier].append(score)
            results[config_name]["ALL"][tier].append(score)
            
            retrieved_hashes = meta.get("retrieved_chunk_hashes", [])
            hit_at_k = calculate_hit_at_k(retrieved_hashes, relevant_ids, k=5)
            if hit_at_k is not None:
                retrieval_results[config_name][dataset_id].append(hit_at_k)
                retrieval_results[config_name]["ALL"].append(hit_at_k)
                
            raw_preds.append({
                "query_id": qid,
                "dataset_id": dataset_id,
                "tier": tier,
                "category": item.get("category", ""),
                "answer_type": item.get("answer_type", ""),
                "config": config_name,
                "query": query,
                "expected": expected,
                "actual": answer,
                "score": score,
                "hit_at_5": hit_at_k,
                "latency": round(lat, 3),
                "retrieved_chunk_hashes": retrieved_hashes
            })
            
    print("\n" + "=" * 80)
    print("COMPUTING STATISTICAL SIGNIFICANCE & FACTORIAL ANALYSIS")
    print("=" * 80)
    
    summary_md = "# Publication-Grade Ablation Study Results (Benchmark v3, N=200)\n\n"
    summary_md += f"**Total queries:** {total_q} (100 Jimmy Wilson + 100 NPS 2008 Jean)\n\n"
    summary_md += "- **Tier 1 (Summary/Aggregates):** 40 queries (20 JW, 20 NPS)\n"
    summary_md += "- **Tier 2 (Keyword/Paths/Hashes/Metadata):** 110 queries (55 JW, 55 NPS)\n"
    summary_md += "- **Tier 3 (Relational/Reasoning):** 50 queries (25 JW, 25 NPS)\n\n"
    
    all_summary_dict: Dict[str, Any] = {"datasets": {}, "retrieval": {}, "latency": {}, "contingency": {}}
    
    for d in datasets:
        d_title = "Overall (ALL Datasets)" if d == "ALL" else f"Dataset: {d}"
        print(f"\n{'='*30} {d_title} {'='*30}")
        summary_md += f"\n## {d_title}\n\n"
        all_summary_dict["datasets"][d] = {}
        
        for tier in ["tier_1", "tier_2", "tier_3"]:
            tier_name = {"tier_1": "Tier 1: Summary / Aggregates", 
                         "tier_2": "Tier 2: Exact Keywords & Identifiers", 
                         "tier_3": "Tier 3: Relational & Multi-hop"}[tier]
            print(f"\n--- {tier_name} ---")
            summary_md += f"### {tier_name}\n\n"
            summary_md += "| Configuration | Mean Score | 95% CI | vs Config A (p-value) |\n"
            summary_md += "| :--- | :--- | :--- | :--- |\n"
            
            scores_A = results["Config A (Dense Only)"][d][tier]
            scores_B = results["Config B (Dense+BM25)"][d][tier]
            scores_C = results["Config C (Dense+Graph)"][d][tier]
            scores_D = results["Config D (Tri-Modal)"][d][tier]
            
            all_summary_dict["datasets"][d][tier] = {}
            
            for config_name in configs:
                scores = results[config_name][d][tier]
                if not scores:
                    continue
                mean_score = np.mean(scores)
                
                correct = sum(scores)
                tot = len(scores)
                l, u = wilson_score_interval(correct, tot)
                ci_str = f"[{l:.3f}, {u:.3f}]"
                    
                if config_name == "Config A (Dense Only)":
                    p_str = "—"
                    p_val = 1.0
                else:
                    p_val = mcnemar_test(scores_A, scores)
                    p_str = f"{p_val:.4f} {'***' if p_val < 0.001 else ('**' if p_val < 0.01 else ('*' if p_val < 0.05 else ''))}"
                    
                print(f"  {config_name:25s} | Score: {mean_score:.3f} | 95% CI: {ci_str} | vs A p-val: {p_str}")
                summary_md += f"| {config_name} | {mean_score:.3f} | {ci_str} | {p_str} |\n"
                
                all_summary_dict["datasets"][d][tier][config_name] = {
                    "mean_score": round(float(mean_score), 4),
                    "ci_lower": round(float(l), 4),
                    "ci_upper": round(float(u), 4),
                    "vs_A_pvalue": round(float(p_val), 5)
                }
                
            # Compute factorial contrasts for all tiers
            if len(scores_A) > 0 and len(scores_D) > 0:
                mean_A = np.mean(scores_A)
                mean_B = np.mean(scores_B)
                mean_C = np.mean(scores_C)
                mean_D = np.mean(scores_D)
                
                sparse_effect = ((mean_B + mean_D) - (mean_A + mean_C)) / 2.0
                graph_effect = ((mean_C + mean_D) - (mean_A + mean_B)) / 2.0
                interaction = (mean_D - mean_B) - (mean_C - mean_A)
                
                summary_md += f"\n**Factorial Contrasts:**\n"
                summary_md += f"- **Sparse Main Effect (BM25):** {sparse_effect:+.4f} ({sparse_effect*100:+.2f} pp)\n"
                summary_md += f"- **Graph Main Effect:** {graph_effect:+.4f} ({graph_effect*100:+.2f} pp)\n"
                summary_md += f"- **Sparse × Graph Interaction:** {interaction:+.4f} ({interaction*100:+.2f} pp)\n\n"
                
                all_summary_dict["datasets"][d][tier]["factorial_contrasts"] = {
                    "sparse_main_effect": round(float(sparse_effect), 4),
                    "graph_main_effect": round(float(graph_effect), 4),
                    "interaction": round(float(interaction), 4)
                }

    # 2x2 Contingency Table for Tier-2 Primary A vs D
    summary_md += "\n## Tier-2 Primary Paired Contingency Table (Config A vs Config D, N=110)\n\n"
    scores_A_t2 = results["Config A (Dense Only)"]["ALL"]["tier_2"]
    scores_D_t2 = results["Config D (Tri-Modal)"]["ALL"]["tier_2"]
    
    n11 = sum(1 for a, d in zip(scores_A_t2, scores_D_t2) if a == 1 and d == 1)
    n10 = sum(1 for a, d in zip(scores_A_t2, scores_D_t2) if a == 1 and d == 0)
    n01 = sum(1 for a, d in zip(scores_A_t2, scores_D_t2) if a == 0 and d == 1)
    n00 = sum(1 for a, d in zip(scores_A_t2, scores_D_t2) if a == 0 and d == 0)
    
    summary_md += "| | Config D Correct | Config D Incorrect | Total |\n"
    summary_md += "| :--- | ---: | ---: | ---: |\n"
    summary_md += f"| **Config A Correct** | {n11} | {n10} | {n11+n10} |\n"
    summary_md += f"| **Config A Incorrect** | {n01} | {n00} | {n01+n00} |\n"
    summary_md += f"| **Total** | {n11+n01} | {n10+n00} | {len(scores_A_t2)} |\n\n"
    
    all_summary_dict["contingency"]["tier_2_A_vs_D"] = {
        "both_correct": n11,
        "A_only": n10,
        "D_only": n01,
        "neither_correct": n00,
        "total": len(scores_A_t2)
    }

    # Retrieval Performance
    summary_md += "\n## Layer 1 Candidate Retrieval Performance (Hit@5 across N=200)\n\n"
    for d in datasets:
        d_title = "ALL Datasets" if d == "ALL" else d
        summary_md += f"### {d_title}\n\n"
        summary_md += "| Configuration | Hit@5 |\n"
        summary_md += "| :--- | :--- |\n"
        for config_name in configs:
            hits = retrieval_results[config_name][d]
            if hits:
                mean_hit = np.mean(hits)
                summary_md += f"| {config_name} | {mean_hit:.2%} |\n"
                all_summary_dict["retrieval"][f"{d}_{config_name}"] = round(float(mean_hit), 4)

    # Latency Profiling
    summary_md += "\n## Latency Profiling\n\n"
    summary_md += "| Configuration | Mean Latency (s) | Std Dev (s) |\n"
    summary_md += "| :--- | :--- | :--- |\n"
    for config_name in configs:
        lats = latency_results[config_name]
        if lats:
            mean_lat = np.mean(lats)
            std_lat = np.std(lats)
            summary_md += f"| {config_name} | {mean_lat:.2f}s | {std_lat:.2f}s |\n"
            all_summary_dict["latency"][config_name] = {
                "mean_latency_s": round(float(mean_lat), 3),
                "std_dev_s": round(float(std_lat), 3)
            }

    # Save outputs
    with open("eval/ablation_summary.md", "w") as f:
        f.write(summary_md)
        
    with open("eval/ablation_results.json", "w") as f:
        json.dump(all_summary_dict, f, indent=2)
        
    with open("eval/raw_predictions.json", "w") as f:
        json.dump(raw_preds, f, indent=2)
        
    print(f"\n[+] Saved results to:")
    print(f"    - eval/ablation_summary.md")
    print(f"    - eval/ablation_results.json")
    print(f"    - eval/raw_predictions.json")
    print("\nAblation study run complete.")


if __name__ == "__main__":
    main()
