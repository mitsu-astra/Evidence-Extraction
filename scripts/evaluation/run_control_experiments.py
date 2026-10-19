#!/usr/bin/env python3
"""
run_control_experiments.py — Parametric Knowledge Sanity Check & Oracle-Context Ceiling
Paper ID: 2202 (ICICSCS 2026)

Executes two foundational control experiments on Benchmark v3 (N=200):
1. No-Context Generation Control (Parametric Knowledge Sanity Check):
   - Feeds LLM queries with NO retrieved context (empty context).
   - Tests whether the model answers from pre-trained parametric memory/corpus leakage.
2. Oracle-Context Generation Control (Generator Ceiling):
   - Feeds LLM the annotated ground-truth target chunk(s) directly.
   - Isolates the generator reasoning ceiling from retrieval failure.

Saves predictions and metrics to:
- data/eval/control_predictions.json
- results/control_experiments_summary.json
"""

import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
import numpy as np
from openai import OpenAI
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent.parent.parent
DATA_EVAL = ROOT / "data" / "eval"
RESULTS_DIR = ROOT / "results"

load_dotenv(ROOT / ".env")

sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "backend" / "core"))

from rag.rag_engine import _get_chroma

# LLM setup for generation
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

gen_client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)
GEN_MODEL = "openai/gpt-oss-120b"

# LLM setup for strict Tier 3 judge
judge_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

def wilson_score_interval(correct: int, total: int, confidence: float = 0.95):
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

def llm_judge_tier3(claim: str, answer: str) -> float:
    """Strict binary LLM judge for Tier 3 relational/reasoning claims."""
    if not judge_client:
        return 0.0
    prompt = f"""You are a strict, impartial digital forensics judge.

Ground-truth claim:
"{claim}"

System answer:
"{answer}"

Evaluation Rubric:
- Output strictly PASS if the System Answer fully entails the Ground-Truth Claim without missing information, hallucinating, or providing partial paths/identifiers.
- Output strictly FAIL if the System Answer is missing information, hallucinates, provides partial paths/identifiers, or is otherwise inaccurate. Do not attempt to repair or excuse minor inaccuracies.

Output strictly one word: PASS or FAIL."""
    for attempt in range(3):
        try:
            resp = judge_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0,
                max_tokens=10
            )
            text = (resp.choices[0].message.content or "").strip().upper().strip(".,;\"'")
            return 1.0 if text == "PASS" else 0.0
        except Exception as e:
            time.sleep(1.0 + attempt)
    return 0.0

def evaluate_tier(expected: str, actual: str, tier: str, item: dict) -> float:
    actual_lower = actual.lower().strip()
    aliases = item.get("aliases", [expected])

    if tier == "tier_1":
        for a in aliases:
            pattern = r"\b" + re.escape(a.lower().strip()) + r"\b"
            if re.search(pattern, actual_lower):
                return 1.0
        return 0.0

    elif tier == "tier_2":
        for a in aliases:
            a_low = a.lower().strip()
            if "/" in a_low or "\\" in a_low:
                exp = a_low.replace("\\", "/").strip("/")
                exp_parts = [p for p in exp.split("/") if p]
                if not exp_parts:
                    continue
                act = actual_lower.replace("\\", "/")
                act_words = act.split()
                act_paths = [w.strip(".,;:\"'()[]{}*`") for w in act_words if w.strip(".,;:\"'()[]{}*`")]
                for candidate in act_paths:
                    act_parts = [p for p in candidate.split("/") if p]
                    if not act_parts:
                        continue
                    for i in range(len(act_parts) - len(exp_parts) + 1):
                        if act_parts[i : i + len(exp_parts)] == exp_parts:
                            return 1.0
                if exp in act:
                    return 1.0
            else:
                pattern = r"\b" + re.escape(a_low) + r"\b"
                if re.search(pattern, actual_lower):
                    return 1.0
        return 0.0

    else:
        return llm_judge_tier3(expected, actual)

def call_generator(query: str, context_chunks: list[dict]) -> str:
    context_text = "\n\n---\n\n".join(
        f"[Source: {c.get('source', 'evidence')}]\n{c['text']}" for c in context_chunks
    ) if context_chunks else "No evidence documents provided."

    system_msg = """You are a digital forensics assistant analyzing a disk image report.

CRITICAL RULES:
1. ONLY use the context provided below. Never use external knowledge or pre-trained assumptions.
2. If the query is not about forensics/evidence, respond: "[REJECTED] I can only answer questions about the forensic report."
3. CRITICAL: If the answer is not in the context, you MUST output exactly: "The report does not contain this information." Do not include any other words or apologies.
4. Cite specific file names, paths, timestamps, and hashes when answering.
5. Be precise and concise."""

    user_msg = f"""Context from Forensic Report:
{context_text}

Question: {query}

Answer:"""

    for attempt in range(3):
        try:
            resp = gen_client.chat.completions.create(
                model=GEN_MODEL,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_msg}
                ],
                temperature=0.0,
                max_tokens=500
            )
            ans = (resp.choices[0].message.content or "").strip()
            # Remove any think tags
            ans = re.sub(r"<think>.*?</think>", "", ans, flags=re.DOTALL).strip()
            return ans
        except Exception as e:
            time.sleep(1.0 + attempt * 2)
    return "Error calling generation model."

def main():
    print("=" * 75)
    print("  RUNNING CONTROL EXPERIMENTS (N=200)")
    print("  1. No-Context Generation Control (Parametric-Knowledge Sanity Check)")
    print("  2. Oracle-Context Generation (Generator Ceiling)")
    print("=" * 75)

    with open(DATA_EVAL / "benchmark_dataset.json") as f:
        benchmark = json.load(f)

    dataset_to_collection = {
        "2020JimmyWilson.E01": "forensic_forensic_eval_jimmywilson",
        "nps-2008-jean.E01": "forensic_forensic_nps_2008_jean",
    }

    chroma = _get_chroma()
    collections = {
        cname: chroma.get_collection(cname)
        for cname in dataset_to_collection.values()
    }

    checkpoint_file = DATA_EVAL / "control_predictions.json"
    predictions = {"no_context": {}, "oracle_context": {}}
    if checkpoint_file.exists():
        try:
            with open(checkpoint_file) as f:
                predictions = json.load(f)
            print(f"  Loaded checkpoint with {len(predictions.get('no_context', {}))} no-context and {len(predictions.get('oracle_context', {}))} oracle-context records.")
        except Exception:
            pass

    # 1. Run No-Context Control
    print("\n[Phase 1] Running No-Context Generation Control (Empty Context)...")
    for idx, item in enumerate(benchmark):
        qid = item["id"]
        if qid in predictions["no_context"]:
            continue
        
        q = item["query"]
        expected = item["expected"]
        tier = item["tier"]

        actual = call_generator(q, context_chunks=[])
        score = evaluate_tier(expected, actual, tier, item)
        predictions["no_context"][qid] = {
            "query_id": qid,
            "tier": tier,
            "expected": expected,
            "actual": actual,
            "score": score
        }
        if (idx + 1) % 25 == 0 or idx == len(benchmark) - 1:
            print(f"   Processed {idx + 1}/{len(benchmark)} no-context queries...")
            with open(checkpoint_file, "w") as f:
                json.dump(predictions, f, indent=2)

    # 2. Run Oracle-Context Control
    print("\n[Phase 2] Running Oracle-Context Generation (Ground-Truth Evidence)...")
    for idx, item in enumerate(benchmark):
        qid = item["id"]
        if qid in predictions["oracle_context"]:
            continue

        q = item["query"]
        expected = item["expected"]
        tier = item["tier"]
        ds = item["dataset_id"]
        cname = dataset_to_collection[ds]
        coll = collections[cname]

        rel_ids = item.get("relevant_chunk_ids", [])
        chunks = []
        if rel_ids:
            res = coll.get(ids=rel_ids)
            docs = res.get("documents", [])
            metas = res.get("metadatas", [])
            for doc, meta in zip(docs, metas):
                chunks.append({
                    "text": doc,
                    "source": meta.get("source", ds) if meta else ds
                })

        actual = call_generator(q, context_chunks=chunks)
        score = evaluate_tier(expected, actual, tier, item)
        predictions["oracle_context"][qid] = {
            "query_id": qid,
            "tier": tier,
            "expected": expected,
            "actual": actual,
            "score": score,
            "num_oracle_chunks": len(chunks)
        }
        if (idx + 1) % 25 == 0 or idx == len(benchmark) - 1:
            print(f"   Processed {idx + 1}/{len(benchmark)} oracle-context queries...")
            with open(checkpoint_file, "w") as f:
                json.dump(predictions, f, indent=2)

    # Compute summaries
    def summarize(preds_dict):
        scores = [p["score"] for p in preds_dict.values()]
        n = len(scores)
        corr = sum(scores)
        acc = corr / n if n > 0 else 0.0
        ci_low, ci_high = wilson_score_interval(corr, n)
        
        tier_breakdown = {}
        for t in ["tier_1", "tier_2", "tier_3"]:
            t_scores = [p["score"] for p in preds_dict.values() if p["tier"] == t]
            tn = len(t_scores)
            tc = sum(t_scores)
            t_acc = tc / tn if tn > 0 else 0.0
            t_low, t_high = wilson_score_interval(tc, tn)
            tier_breakdown[t] = {
                "correct": tc,
                "total": tn,
                "accuracy": round(t_acc, 4),
                "ci_95": [round(t_low, 4), round(t_high, 4)]
            }
        return {
            "correct": corr,
            "total": n,
            "accuracy": round(acc, 4),
            "ci_95": [round(ci_low, 4), round(ci_high, 4)],
            "tiers": tier_breakdown
        }

    sum_no_ctx = summarize(predictions["no_context"])
    sum_oracle = summarize(predictions["oracle_context"])

    summary_final = {
        "metadata": {
            "benchmark_n": len(benchmark),
            "generator_model": GEN_MODEL,
            "judge_model": "gpt-4o-mini"
        },
        "no_context_control": sum_no_ctx,
        "oracle_context_control": sum_oracle,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_file = RESULTS_DIR / "control_experiments_summary.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(summary_final, f, indent=2)

    print("\n" + "=" * 75)
    print("  CONTROL EXPERIMENTS RESULTS SUMMARY (N=200)")
    print("=" * 75)
    print(f"  No-Context Control (Parametric Memory) : {sum_no_ctx['accuracy']:.1%} [{sum_no_ctx['ci_95'][0]:.1%}, {sum_no_ctx['ci_95'][1]:.1%}] ({sum_no_ctx['correct']}/{sum_no_ctx['total']})")
    print(f"    - Tier 1: {sum_no_ctx['tiers']['tier_1']['accuracy']:.1%}")
    print(f"    - Tier 2: {sum_no_ctx['tiers']['tier_2']['accuracy']:.1%}")
    print(f"    - Tier 3: {sum_no_ctx['tiers']['tier_3']['accuracy']:.1%}")
    print("-" * 75)
    print(f"  Oracle-Context Control (Evidence Ceiling): {sum_oracle['accuracy']:.1%} [{sum_oracle['ci_95'][0]:.1%}, {sum_oracle['ci_95'][1]:.1%}] ({sum_oracle['correct']}/{sum_oracle['total']})")
    print(f"    - Tier 1: {sum_oracle['tiers']['tier_1']['accuracy']:.1%}")
    print(f"    - Tier 2: {sum_oracle['tiers']['tier_2']['accuracy']:.1%}")
    print(f"    - Tier 3: {sum_oracle['tiers']['tier_3']['accuracy']:.1%}")
    print("=" * 75)
    print(f"  Saved summary to {out_file}")

if __name__ == "__main__":
    main()
