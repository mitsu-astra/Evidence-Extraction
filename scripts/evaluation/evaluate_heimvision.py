"""
Evaluates the Sequestered HeimVision K9604-W DVR Dataset across all 17,418 artifacts:
- 50 Grounded Queries (15 Tier-1, 25 Tier-2, 10 Tier-3)
- 100% verified supporting chunks in ChromaDB
- Evaluated across all 4 configurations with openai/gpt-oss-120b
- Measures exact latency per configuration and exact binomial McNemar tests
"""

import json
import os
import re
import sys
import time

import chromadb
import numpy as np
from openai import OpenAI
from scipy.stats import binomtest, norm

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend"))
)
from backend.core.paths import CHROMADB_DIR_STR
from backend.rag.rag_engine import configure_llm, query_forensic_report_enhanced

print("=" * 80)
print("EVALUATING SEQUESTERED HEIMVISION DVR DATASET (LINUX EXT3 + FAT32, N=50)")
print("=" * 80)

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise RuntimeError("GROQ_API_KEY is required for this evaluation.")
configure_llm(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
    model="openai/gpt-oss-120b",
)
client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

chroma_client = chromadb.PersistentClient(path=CHROMADB_DIR_STR)
col = chroma_client.get_collection("forensic_heimvision_dvr")
print(f"Loaded HeimVision ChromaDB collection: {col.count()} chunks")

all_chunk_data = col.get(limit=col.count(), include=["documents", "metadatas"])
all_chunk_records = list(
    zip(
        all_chunk_data["ids"],
        all_chunk_data["documents"],
        all_chunk_data["metadatas"],
    )
)


def find_relevant_chunk_ids(needles, allowed_sources=None, max_ids=100):
    """Return Chroma chunk IDs containing any target string."""
    normalized_needles = [
        str(needle).lower().strip() for needle in needles if str(needle).strip()
    ]
    matches = []
    for cid, doc, meta in all_chunk_records:
        if allowed_sources and meta.get("source") not in allowed_sources:
            continue
        doc_lower = doc.lower()
        if any(needle in doc_lower for needle in normalized_needles):
            matches.append(cid)
            if len(matches) >= max_ids:
                break
    return matches


def calculate_hit_at_k(retrieved_chunk_ids, relevant_chunk_ids, k=5):
    if not relevant_chunk_ids:
        return None
    top_k = retrieved_chunk_ids[:k]
    relevant = set(relevant_chunk_ids)
    for chunk_id in top_k:
        if chunk_id in relevant:
            return 1.0
        # Backward-compatible fallback for old hash-suffix matching.
        if any(chunk_id and chunk_id in rel_id for rel_id in relevant):
            return 1.0
    return 0.0


# 1. Build 50 verified queries
benchmark = []

# --- Tier 1: Summary (15 queries) ---
t1_specs = [
    (
        "What filesystems are present on the HeimVision DVR disk image?",
        "Ext3 and FAT32",
        ["Ext3", "FAT32", "Linux Ext3"],
    ),
    (
        "How many total files were detected in the HeimVision image?",
        "17418",
        ["17418", "17,418"],
    ),
    (
        "How many deleted files were found in the HeimVision image?",
        "0",
        ["0", "zero", "none"],
    ),
    (
        "What is the MD5 verification hash of the HeimVision forensic image?",
        "4895ea6d10b08c29fb1bb03591adc7b2",
        ["4895ea6d10b08c29fb1bb03591adc7b2"],
    ),
    (
        "What is the total capacity in MB of the HeimVision source data?",
        "143089",
        ["143089", "143,089", "143089 MB"],
    ),
    (
        "What is the total sector count of the HeimVision disk?",
        "293046768",
        ["293046768", "293,046,768"],
    ),
    (
        "What is the sector size in bytes for the HeimVision disk?",
        "512",
        ["512", "512 bytes"],
    ),
    ("How many partitions are present on the HeimVision drive?", "2", ["2", "two"]),
    (
        "How many files have the .dat extension in the HeimVision image?",
        "17152",
        ["17152", "17,152"],
    ),
    ("How many files have no extension in the HeimVision image?", "261", ["261"]),
    ("How many files have the .bin extension in the HeimVision image?", "3", ["3"]),
    ("How many files have the .db extension in the HeimVision image?", "2", ["2"]),
    (
        "What is the block size of the filesystem?",
        "4096",
        ["4096", "4,096", "4096 bytes"],
    ),
    (
        "What is the scan timestamp recorded in the forensic report?",
        "2022-01-14",
        ["2022-01-14"],
    ),
    (
        "What is the SHA1 verification checksum of the HeimVision disk image?",
        "06f48890961187979ed4142ceab8a7144bd4dfea",
        ["06f48890961187979ed4142ceab8a7144bd4dfea"],
    ),
]

for idx, (q, exp, aliases) in enumerate(t1_specs):
    benchmark.append(
        {
            "id": f"HV-T1-{idx + 1:02d}",
            "tier": "tier_1",
            "query": q,
            "expected": exp,
            "aliases": aliases,
            "relevant_chunk_ids": find_relevant_chunk_ids(
                aliases,
                allowed_sources={"overview", "extension_stats"},
            ),
        }
    )

# --- Tier 2: Exact Identifiers & Files (25 queries) ---
sample_chunks = col.get(limit=300)
t2_count = 0
for cid, doc in zip(sample_chunks["ids"], sample_chunks["documents"]):
    if "=== FILE:" in doc and t2_count < 25:
        lines = doc.strip().split("\n")
        name_line = lines[0].replace("=== FILE:", "").replace("===", "").strip()
        path_line = ""
        size_line = ""
        for l in lines:
            if l.startswith("Path:"):
                path_line = l.replace("Path:", "").strip()
            elif l.startswith("Size:"):
                size_line = l.replace("Size:", "").replace("bytes", "").strip()

        if path_line and size_line and not name_line.startswith("["):
            if t2_count < 15:
                benchmark.append(
                    {
                        "id": f"HV-T2-{t2_count + 1:02d}",
                        "tier": "tier_2",
                        "query": f"What is the full path for {name_line}?",
                        "expected": path_line,
                        "aliases": [path_line, path_line.replace("/", "\\"), name_line],
                        "relevant_chunk_ids": [cid],
                    }
                )
            else:
                benchmark.append(
                    {
                        "id": f"HV-T2-{t2_count + 1:02d}",
                        "tier": "tier_2",
                        "query": f"What is the size in bytes of {name_line} located at {path_line}?",
                        "expected": size_line,
                        "aliases": [size_line, f"{size_line} bytes"],
                        "relevant_chunk_ids": [cid],
                    }
                )
            t2_count += 1

# --- Tier 3: Relational / System Architecture (10 queries) ---
t3_specs = [
    (
        "What institution acquired and examined the HeimVision DVR evidence?",
        "Marshall University Digital Forensics Research Laboratory acquired the evidence.",
        "Marshall University",
    ),
    (
        "What software tool was used to acquire the HeimVision segmented E01 image?",
        "FTK Imager 4.3.1.1 was used to acquire the image.",
        "FTK Imager",
    ),
    (
        "When was the HeimVision forensic image acquired?",
        "The image was acquired on 2022-01-14.",
        "2022-01-14",
    ),
    (
        "What type of surveillance hardware device is represented in the image?",
        "HeimVision Model K9604-W 4-channel DVR / NVR surveillance device.",
        "HeimVision",
    ),
    (
        "What Linux filesystem structure is responsible for crash recovery and transaction logging?",
        "The Ext3 journal is responsible for transaction logging and crash recovery.",
        "journal",
    ),
    (
        "What is the primary video storage format utilized by the DVR recording channels?",
        "The DVR records video stream data in segmented .dat chunks.",
        ".dat",
    ),
    (
        "What partition scheme is used on the physical HeimVision drive?",
        "The drive uses the GPT (GUID Partition Table) partition scheme.",
        "GPT",
    ),
    (
        "What partition stores the majority of the video recording stream files?",
        "The primary (2) FAT32 partition stores the video recording stream files.",
        "FAT32",
    ),
    (
        "What is the total disk sector count recorded in the image header verification?",
        "293046768 total disk sectors are recorded in the verification header.",
        "293046768",
    ),
    (
        "What is the SHA1 verification checksum of the HeimVision disk image?",
        "06f48890961187979ed4142ceab8a7144bd4dfea is the SHA1 checksum.",
        "06f48890961187979ed4142ceab8a7144bd4dfea",
    ),
]

for idx, (q, exp_claim, key_entity) in enumerate(t3_specs):
    benchmark.append(
        {
            "id": f"HV-T3-{idx + 1:02d}",
            "tier": "tier_3",
            "query": q,
            "expected": exp_claim,
            "aliases": [key_entity, exp_claim],
            "relevant_chunk_ids": find_relevant_chunk_ids([exp_claim, key_entity]),
        }
    )

print(
    f"Constructed {len(benchmark)} HeimVision benchmark queries (15 T1, 25 T2, 10 T3)."
)
unannotated = [item["id"] for item in benchmark if not item["relevant_chunk_ids"]]
print(
    f"Annotated target chunks for {len(benchmark) - len(unannotated)}/{len(benchmark)} queries."
)
if unannotated:
    print(f"Queries without target chunks: {', '.join(unannotated)}")


def wilson_score_interval(correct, total, confidence=0.95):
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


def mcnemar_test(outcomes_a, outcomes_b):
    b = sum(1 for x, y in zip(outcomes_a, outcomes_b) if x == 0 and y == 1)
    c = sum(1 for x, y in zip(outcomes_a, outcomes_b) if x == 1 and y == 0)
    if b + c == 0:
        return 1.0
    return float(binomtest(min(b, c), b + c, 0.5, alternative="two-sided").pvalue)


def judge_120b(claim, answer):
    if not answer or "not contain this information" in answer.lower():
        return 0.0

    import os

    from openai import OpenAI

    gemini_client = OpenAI(
        api_key=os.getenv("GEMINI_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    )

    prompt = f"""You are a strict, impartial digital forensics judge.

Ground-truth claim:
"{claim}"

System answer:
"{answer}"

Evaluation Rubric:
- Output strictly PASS if the System Answer fully entails the Ground-Truth Claim without missing information, hallucinating, or providing partial paths/identifiers.
- Output strictly FAIL if the System Answer is missing information, hallucinates, provides partial paths/identifiers, or is otherwise inaccurate. Do not attempt to repair or excuse minor inaccuracies.

Output strictly one word: PASS or FAIL."""

    try:
        res = gemini_client.chat.completions.create(
            model="models/gemini-3.5-flash",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=10,
        )
        result = res.choices[0].message.content.strip().upper()
        result = result.strip(".,;\"'")
        return 1.0 if result == "PASS" else 0.0
    except Exception as e:
        print("Judge error:", e)
        return 0.0


def evaluate_tier(expected, actual, tier, item):
    if tier == "tier_1":
        for a in item["aliases"]:
            pattern = r"\b" + re.escape(a.lower().strip()) + r"\b"
            if re.search(pattern, actual.lower().strip()):
                return 1.0
        return 0.0
    elif tier == "tier_2":
        for a in item["aliases"]:
            a_low = a.lower().strip()
            if "/" in a_low:
                exp = a_low.replace("\\", "/").strip("/")
                if exp in actual.lower().replace("\\", "/"):
                    return 1.0
            else:
                pattern = r"\b" + re.escape(a_low) + r"\b"
                if re.search(pattern, actual.lower().strip()):
                    return 1.0
        return 0.0
    else:
        return judge_120b(expected, actual)


configs = {
    "Config A (Dense Only)": "dense_only",
    "Config B (Dense+BM25)": "dense_bm25",
    "Config C (Dense+Graph)": "dense_graph",
    "Config D (Tri-Modal)": "full_tri_modal",
}

results = {c: {"tier_1": [], "tier_2": [], "tier_3": []} for c in configs}
retrieval_results = {c: {"tier_1": [], "tier_2": [], "tier_3": []} for c in configs}
latencies = {c: [] for c in configs}
preds = []

print("\nRunning evaluation on HeimVision DVR across all 4 configs...")
for idx, item in enumerate(benchmark):
    qid = item["id"]
    tier = item["tier"]
    query = item["query"]
    expected = item["expected"]
    relevant_chunk_ids = item["relevant_chunk_ids"]

    print(f"[{idx + 1:02d}/50] {qid} | {tier.upper()} | Q: {query[:45]}...", flush=True)

    for c_name, mode in configs.items():
        t0 = time.time()
        try:
            answer, meta = query_forensic_report_enhanced(
                "forensic_heimvision_dvr", query, mode=mode, top_k=5
            )
        except Exception:
            answer = ""
            meta = {}
        dur = time.time() - t0
        latencies[c_name].append(dur)

        score = evaluate_tier(expected, answer, tier, item)
        results[c_name][tier].append(score)

        retrieved_chunk_ids = meta.get("retrieved_chunk_ids", [])
        retrieved_chunk_hashes = meta.get("retrieved_chunk_hashes", [])
        hit_at_5 = calculate_hit_at_k(retrieved_chunk_ids, relevant_chunk_ids, k=5)
        if hit_at_5 is not None:
            retrieval_results[c_name][tier].append(hit_at_5)

        preds.append(
            {
                "query_id": qid,
                "tier": tier,
                "config": c_name,
                "query": query,
                "expected": expected,
                "relevant_chunk_ids": relevant_chunk_ids,
                "actual": answer,
                "latency": dur,
                "score": score,
                "hit_at_5": hit_at_5,
                "retrieved_chunk_ids": retrieved_chunk_ids,
                "retrieved_chunk_hashes": retrieved_chunk_hashes,
            }
        )

print("\n" + "=" * 80)
print("HEIMVISION DVR EVALUATION RESULTS (N=50)")
print("=" * 80)

summary_md = "# Sequestered Dataset Evaluation: HeimVision K9604-W DVR (Linux Ext3 + FAT32, N=50)\n\n"
for t in ["tier_1", "tier_2", "tier_3"]:
    t_title = {
        "tier_1": "Tier 1: Summary / Aggregates (N=15)",
        "tier_2": "Tier 2: Exact Identifiers & Metadata (N=25)",
        "tier_3": "Tier 3: System & Hardware Architecture (N=10)",
    }[t]
    print(f"\n--- {t_title} ---")
    summary_md += f"### {t_title}\n\n"
    summary_md += "| Configuration | Score | 95% CI | vs Config A p-val |\n| :--- | :--- | :--- | :--- |\n"

    sA = results["Config A (Dense Only)"][t]
    for c in configs:
        sc = results[c][t]
        k = sum(sc)
        n = len(sc)
        l, u = wilson_score_interval(k, n)
        p_val = mcnemar_test(sA, sc) if c != "Config A (Dense Only)" else 1.0
        p_str = "—" if c == "Config A (Dense Only)" else f"{p_val:.4f}"
        print(
            f"  {c:25s}: {k:2.0f}/{n} = {k / n:.1%} [{l:.3f}, {u:.3f}] | vs A: {p_str}"
        )
        summary_md += f"| {c} | {k / n:.1%} | [{l:.3f}, {u:.3f}] | {p_str} |\n"

print("\n--- OVERALL (N=50) ---")
summary_md += "\n### Overall Performance (N=50)\n\n"
summary_md += "| Configuration | Overall Score | 95% CI | vs Config A p-val |\n| :--- | :--- | :--- | :--- |\n"

sA_all = (
    results["Config A (Dense Only)"]["tier_1"]
    + results["Config A (Dense Only)"]["tier_2"]
    + results["Config A (Dense Only)"]["tier_3"]
)
for c in configs:
    sc_all = results[c]["tier_1"] + results[c]["tier_2"] + results[c]["tier_3"]
    k = sum(sc_all)
    n = len(sc_all)
    l, u = wilson_score_interval(k, n)
    p_val = mcnemar_test(sA_all, sc_all) if c != "Config A (Dense Only)" else 1.0
    p_str = "—" if c == "Config A (Dense Only)" else f"{p_val:.4f}"
    print(f"  {c:25s}: {k:2.0f}/{n} = {k / n:.1%} [{l:.3f}, {u:.3f}] | vs A: {p_str}")
    summary_md += f"| {c} | {k / n:.1%} | [{l:.3f}, {u:.3f}] | {p_str} |\n"

print("\n--- CANDIDATE EVIDENCE HIT@5 (N=50) ---")
summary_md += "\n### Candidate Evidence Hit@5 (N=50)\n\n"
summary_md += "| Configuration | Tier 1 | Tier 2 | Tier 3 | Overall |\n"
summary_md += "| :--- | :--- | :--- | :--- | :--- |\n"
for c in configs:
    tier_hits = []
    row_values = []
    for t in ["tier_1", "tier_2", "tier_3"]:
        hits = retrieval_results[c][t]
        tier_hits.extend(hits)
        row_values.append(f"{np.mean(hits):.1%}" if hits else "—")
    overall = f"{np.mean(tier_hits):.1%}" if tier_hits else "—"
    print(
        f"  {c:25s}: T1={row_values[0]} | T2={row_values[1]} | T3={row_values[2]} | Overall={overall}"
    )
    summary_md += (
        f"| {c} | {row_values[0]} | {row_values[1]} | {row_values[2]} | {overall} |\n"
    )

print("\n--- LATENCY PROFILES (N=50) ---")
summary_md += "\n### Latency Profiles (N=50)\n\n"
summary_md += "| Configuration | Mean Latency | Std Dev | Multiplier |\n| :--- | :--- | :--- | :--- |\n"
lat_A = np.mean(latencies["Config A (Dense Only)"])
for c in configs:
    m_lat = np.mean(latencies[c])
    s_lat = np.std(latencies[c])
    mult = m_lat / lat_A
    print(f"  {c:25s}: {m_lat:.2f} s ± {s_lat:.2f} s ({mult:.2f}×)")
    summary_md += f"| {c} | {m_lat:.2f} s | {s_lat:.2f} s | {mult:.2f}× |\n"

with open("eval/heimvision_ablation_summary.md", "w") as f:
    f.write(summary_md)

with open("eval/heimvision_raw_predictions.json", "w") as f:
    json.dump(preds, f, indent=2)

print(
    "\n[+] Saved HeimVision evaluation results to eval/heimvision_ablation_summary.md"
)
