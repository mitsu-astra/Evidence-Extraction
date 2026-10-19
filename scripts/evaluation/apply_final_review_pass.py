#!/usr/bin/env python3
"""
apply_final_review_pass.py
Applies the final substantive review changes to paper.tex and paper_clean.tex.
"""

from pathlib import Path
import re

ROOT = Path("/Users/anuragkrishnavennela/Projects/Evidence-Extraction/Evidence-Extraction")

REPLACEMENTS = [
    # 1. Abstract oracle sentence
    (
        "and an oracle-routing experiment yields zero additional correct answers for graph traversal over dense retrieval under observed benchmark routing.",
        "and the oracle-routing analysis yielded zero additional correct answers from selecting the evaluated graph backend over dense retrieval alone under the observed benchmark execution paths."
    ),
    # 2. Section III-E: cross-corpus comparison & differing from NTFS corpora
    (
        "Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\\,pp and +11.0\\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\\ Windows), filesystems (Ext3/FAT32 vs.\\ NTFS), artifact topology (daemon logs vs.\\ desktop hives), and data-source provenance.",
        "Corpora~1 and 2 provide a cross-corpus comparison within Windows NTFS (+2.0\\,pp and +11.0\\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test differing from the NTFS corpora in operating system (embedded Linux vs.\\ Windows), filesystems (Ext3/FAT32 vs.\\ NTFS), artifact topology (daemon logs vs.\\ desktop hives), and data-source provenance."
    ),
    # 3. Section IV-G: bottleneck phrasing
    (
        "confirming context retrieval as the primary bottleneck in digital forensic QA.",
        "indicating that retrieval errors constituted the largest observed error category in this evaluation."
    ),
    # 4. Section IV-H: latency phrasing
    (
        "across p50--p95 percentiles, latency strictly tracks structural pipeline complexity.",
        "across the p50--p95 percentiles, latency generally increased with structural pipeline complexity."
    ),
    # 5. Section IV-I: numerical correction for tier distribution
    (
        "While numerically higher under identical routing, this subset difference is non-significant; canonical gains were distributed across tiers (Tier-1 +5, Tier-2 +4, Tier-3 +4), whereas held-out gains were concentrated in Tier-1.",
        "While numerically higher under identical routing, this subset difference is non-significant; the canonical improvement was observed across all three query tiers, whereas the held-out gain was concentrated in Tier-1."
    ),
    # 6. Section V-D: operational recommendation softening
    (
        "(5)~Prioritize retrieval quality over generator scale: 63\\% of errors stem from retrieval misses versus 14\\% from generation failures.",
        "(5)~The observed error distribution indicates that retrieval errors were substantially more frequent than generation failures in this evaluation."
    ),
    # 7. Section VII: Conclusion oracle sentence
    (
        "router-dispatched Tier-1 evaluation and the oracle-routing analysis yielded zero additional correct answers over dense retrieval alone under the evaluated setup.",
        "router-dispatched Tier-1 evaluation and the oracle-routing analysis yielded zero additional correct answers from selecting the evaluated graph backend over dense retrieval alone under the observed benchmark execution paths."
    ),
    # 8. Adaptive-RAG pages
    (
        "pp.~7043--7057.",
        "pp.~7036--7050."
    ),
    # 9. GraphRAG author list & preprint citation
    (
        "\\bibitem{edge2024graphrag}\nD.~Edge, H.~Trinh, N.~Cheng, J.~Bradley, A.~Chao, A.~Mody, S.~Truitt, and J.~Larson, ``From local to global: A graph RAG approach to query-focused summarization,'' Microsoft Research, Tech. Rep., 2024.",
        "\\bibitem{edge2024graphrag}\nD.~Edge, H.~Trinh, N.~Cheng, J.~Bradley, A.~Chao, A.~Mody, S.~Truitt, D.~Metropolitansky, R.~O.~Ness, and J.~Larson, ``From local to global: A graph RAG approach to query-focused summarization,'' arXiv:2404.16130, 2024."
    )
]

def apply_to_file(filepath: Path):
    content = filepath.read_text(encoding="utf-8")
    applied = 0
    for old, new in REPLACEMENTS:
        if old in content:
            content = content.replace(old, new)
            applied += 1
        else:
            print(f"WARNING: Target not found in {filepath.name}:\n  {repr(old[:60])}...")
    filepath.write_text(content, encoding="utf-8")
    print(f"Applied {applied}/{len(REPLACEMENTS)} replacements to {filepath.name}")

if __name__ == "__main__":
    apply_to_file(ROOT / "paper.tex")
    apply_to_file(ROOT / "paper_clean.tex")
