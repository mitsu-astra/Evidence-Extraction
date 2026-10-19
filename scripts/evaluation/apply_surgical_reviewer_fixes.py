#!/usr/bin/env python3
"""
apply_surgical_reviewer_fixes.py
--------------------------------
Applies the 5 essential reviewer fixes:
1. Delete post-hoc "power >99.9%" from Section IV-E.
2. Remove ungrounded chain-of-custody compliance claims from Section V-D,
   replacing with factual manual artifact traceability.
3. Replace evaluative "strongest / most favorable trade-off" claims with
   objective, descriptive comparisons.
4. Explicitly clarify that 374 errors are configuration-query evaluation outcomes
   across the 800 evaluations (4 configs x 200 queries), eliminating reader confusion.
5. Clarify oracle names ("Answer-Aware Oracle" and "Retrieval-Evidence Oracle")
   to prevent cognitive collision with Config A/B.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_FILE = ROOT / "paper.tex"
CLEAN_FILE = ROOT / "paper_clean.tex"

with open(TEX_FILE, "r", encoding="utf-8") as f:
    tex = f.read()

with open(CLEAN_FILE, "r", encoding="utf-8") as f:
    clean = f.read()

replacements = [
    # 1. Abstract: clarify 374 configuration-query errors
    (
        r"""Retrieval misses accounted for 237 of 374 total errors (63.4\%) and substantially outnumbered generation failures (54; 14.4\%).""",
        r"""Retrieval misses accounted for 237 of 374 total configuration-query errors (63.4\%) and substantially outnumbered generation failures (54; 14.4\%).""",
        r"""Retrieval misses accounted for 237 of 374 total errors (63.4\%) and substantially outnumbered generation failures (54; 14.4\%).""",
        r"""Retrieval misses accounted for 237 of 374 total configuration-query errors (63.4\%) and substantially outnumbered generation failures (54; 14.4\%)."""
    ),

    # 2. Introduction: Item (5) Oracle naming
    (
        r"""{\color{red}(5)~dual-oracle routing and candidate isolation analyses that assess routing ceilings and isolate dense vs.\ sparse candidate contributions; and (6)~accuracy--latency analysis showing the cost/benefit of graph augmentation.}""",
        r"""{\color{red}(5)~answer-aware and retrieval-evidence oracle routing analyses alongside candidate isolation that assess routing ceilings and isolate dense vs.\ sparse candidate contributions; and (6)~accuracy--latency analysis showing the cost/benefit of graph augmentation.}""",
        r"""(5)~dual-oracle routing and candidate isolation analyses that assess routing ceilings and isolate dense vs.\ sparse candidate contributions; and (6)~accuracy--latency analysis showing the cost/benefit of graph augmentation.""",
        r"""(5)~answer-aware and retrieval-evidence oracle routing analyses alongside candidate isolation that assess routing ceilings and isolate dense vs.\ sparse candidate contributions; and (6)~accuracy--latency analysis showing the cost/benefit of graph augmentation."""
    ),

    # 3. Section IV-E: Remove "power >99.9%"
    (
        r"""yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$, power $>99.9\%$, zero regressions).""",
        r"""yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$; zero discordant pairs favored Config~A).""",
        r"""yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$, power $>99.9\%$, zero regressions).""",
        r"""yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$; zero discordant pairs favored Config~A)."""
    ),

    # 4. Section IV-G: Clarify 374 errors across 800 evaluations
    (
        r"""To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes all 374 error instances across all four configurations ($N{=}200$ benchmark queries, 800 evaluations) into five mutually exclusive stages:""",
        r"""To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes the 374 incorrect outcomes observed across all 800 configuration-query evaluations on the canonical benchmark ($N{=}200$ queries $\times$ 4 configurations) into five mutually exclusive stages:""",
        r"""To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes all 374 error instances across all four configurations ($N{=}200$ benchmark queries, 800 evaluations) into five mutually exclusive stages:""",
        r"""To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes the 374 incorrect outcomes observed across all 800 configuration-query evaluations on the canonical benchmark ($N{=}200$ queries $\times$ 4 configurations) into five mutually exclusive stages:"""
    ),

    # 5. Section IV-H: Replace evaluative "strongest observed accuracy-latency trade-off"
    (
        r"""Config~B provides the strongest observed accuracy-latency trade-off: its median latency (0.92\,s) is a modest 16.5\% increase over Config~A (0.79\,s; +15.9\% on held-out), while achieving +6.5\,pp (canonical) to +30.0\,pp (held-out) accuracy gains.""",
        r"""Config~B achieved higher observed accuracy than Config~A (+6.5\,pp canonical, +30.0\,pp held-out) with a comparatively modest increase in median latency: 0.92\,s versus 0.79\,s (+16.5\% on canonical, +15.9\% on held-out).""",
        r"""Config~B provides the strongest observed accuracy-latency trade-off: its median latency (0.92\,s) is a modest 16.5\% increase over Config~A (0.79\,s; +15.9\% on held-out), while achieving +6.5\,pp (canonical) to +30.0\,pp (held-out) accuracy gains.""",
        r"""Config~B achieved higher observed accuracy than Config~A (+6.5\,pp canonical, +30.0\,pp held-out) with a comparatively modest increase in median latency: 0.92\,s versus 0.79\,s (+16.5\% on canonical, +15.9\% on held-out)."""
    ),

    # 6. Section IV-I: Clarify Oracle naming
    (
        r"""To address query router suboptimality and establish upper-bound ceilings, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields 59.0\% accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields 50.5\% (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields 59.0\% (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving 58.0\% accuracy (116/200, capturing 98.3\% of the answer-aware ceiling).""",
        r"""To address query router suboptimality and establish upper-bound ceilings, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Answer-Aware Oracle} dispatches each query to whichever backend answered correctly: combining Configs~A and B yields 59.0\% accuracy (118/200, +2.0\,pp over B); combining Configs~A and C yields 50.5\% (101/200, matching Config~A alone with 0 graph wins); selecting across all four backends yields 59.0\% (118/200). (2)~\emph{Retrieval-Evidence Oracle} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving 58.0\% accuracy (116/200, capturing 98.3\% of the answer-aware ceiling).""",
        r"""To address query router suboptimality and establish upper-bound ceilings, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields 59.0\% accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields 50.5\% (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields 59.0\% (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving 58.0\% accuracy (116/200, capturing 98.3\% of the answer-aware ceiling).""",
        r"""To address query router suboptimality and establish upper-bound ceilings, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Answer-Aware Oracle} dispatches each query to whichever backend answered correctly: combining Configs~A and B yields 59.0\% accuracy (118/200, +2.0\,pp over B); combining Configs~A and C yields 50.5\% (101/200, matching Config~A alone with 0 graph wins); selecting across all four backends yields 59.0\% (118/200). (2)~\emph{Retrieval-Evidence Oracle} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving 58.0\% accuracy (116/200, capturing 98.3\% of the answer-aware ceiling)."""
    ),

    # 7. Section V-D: Replace "most favorable trade-off"
    (
        r"""{\color{red}(4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.}""",
        r"""{\color{red}(4)~For sub-second operational deployments, Config~B achieved higher observed accuracy (+6.5--30\,pp) with a modest latency increase: median 0.92\,s (p95: 1.71\,s) versus 0.79\,s for Config~A. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.}""",
        r"""(4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.""",
        r"""(4)~For sub-second operational deployments, Config~B achieved higher observed accuracy (+6.5--30\,pp) with a modest latency increase: median 0.92\,s (p95: 1.71\,s) versus 0.79\,s for Config~A. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures."""
    ),

    # 8. Section V-D: Remove ungrounded chain-of-custody claims
    (
        r"""{\color{red}From an evidentiary perspective, hybrid dense-sparse retrieval uniquely reinforces chain-of-custody compliance. While pure dense embeddings project queries into opaque continuous representations, BM25 operates on deterministic lexical matches that link generated answers directly to verifiable byte offsets and cryptographic hashes in the original disk image. In forensic practice, this bi-directional traceability allows investigators to cryptographically validate model-generated assertions against source bitstreams, satisfying standard forensic repeatability criteria and reducing exposure to hallucinated investigative leads.}""",
        r"""{\color{red}From an investigative perspective, lexical retrieval facilitates direct traceability from retrieved textual identifiers to source file paths, byte offsets, and cryptographic hashes in the disk image. In forensic practice, this bidirectional traceability allows investigators to manually verify model-generated assertions against underlying bitstream artifacts, assisting investigative validation without relying exclusively on opaque embedding similarity.}""",
        r"""From an evidentiary perspective, hybrid dense-sparse retrieval uniquely reinforces chain-of-custody compliance. While pure dense embeddings project queries into opaque continuous representations, BM25 operates on deterministic lexical matches that link generated answers directly to verifiable byte offsets and cryptographic hashes in the original disk image. In forensic practice, this bi-directional traceability allows investigators to cryptographically validate model-generated assertions against source bitstreams, satisfying standard forensic repeatability criteria and reducing exposure to hallucinated investigative leads.""",
        r"""From an investigative perspective, lexical retrieval facilitates direct traceability from retrieved textual identifiers to source file paths, byte offsets, and cryptographic hashes in the disk image. In forensic practice, this bidirectional traceability allows investigators to manually verify model-generated assertions against underlying bitstream artifacts, assisting investigative validation without relying exclusively on opaque embedding similarity."""
    ),

    # 9. Section VII: Conclusion - Replace "most favorable trade-off" and clarify configuration-query errors
    (
        r"""Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent configuration-level accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).""",
        r"""Config~B (dense+BM25) achieved higher observed accuracy than Config~A with a comparatively modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s), offering consistent configuration-level gains across corpora.""",
        r"""Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent configuration-level accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).""",
        r"""Config~B (dense+BM25) achieved higher observed accuracy than Config~A with a comparatively modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s), offering consistent configuration-level gains across corpora."""
    ),
    (
        r"""Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%).""",
        r"""Retrieval misses dominated configuration-query errors (237/374, 63.4\%) over generation failures (54, 14.4\%).""",
        r"""Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%).""",
        r"""Retrieval misses dominated configuration-query errors (237/374, 63.4\%) over generation failures (54, 14.4\%)."""
    )
]

for idx, (t_tex, r_tex, t_clean, r_clean) in enumerate(replacements):
    if t_tex not in tex:
        print(f"FAILED replacement {idx+1} in paper.tex:\n{t_tex[:60]}...")
        assert False
    tex = tex.replace(t_tex, r_tex, 1)

    if t_clean not in clean:
        print(f"FAILED replacement {idx+1} in paper_clean.tex:\n{t_clean[:60]}...")
        assert False
    clean = clean.replace(t_clean, r_clean, 1)
    print(f"Applied replacement {idx+1}")

with open(TEX_FILE, "w", encoding="utf-8") as f:
    f.write(tex)

with open(CLEAN_FILE, "w", encoding="utf-8") as f:
    f.write(clean)

print("\nAll 5 surgical reviewer fixes successfully applied to paper.tex and paper_clean.tex!")
