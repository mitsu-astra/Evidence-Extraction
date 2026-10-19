#!/usr/bin/env python3
"""
restore_exact_black_text.py
===========================
Ensures that all black (un-highlighted) text in paper.tex matches the original
submission from 1 chat ago word-for-word, while all new/revised text (including
flowing de-AI-ified text) is properly wrapped in red highlighting.
Also updates paper_clean.tex to maintain 100% semantic sync.
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent.parent
TEX_FILE = ROOT / "paper.tex"
CLEAN_FILE = ROOT / "paper_clean.tex"

with open(TEX_FILE, "r", encoding="utf-8") as f:
    tex = f.read()

with open(CLEAN_FILE, "r", encoding="utf-8") as f:
    clean = f.read()

replacements = [
    # 1. Section II: Restore original bold labels in black text
    (
        r"""\emph{Foundational RAG:} Lewis et al.~""",
        r"""\textbf{Foundational RAG.} Lewis et al.~""",
        r"""\emph{Foundational RAG:} Lewis et al.~""",
        r"""\textbf{Foundational RAG.} Lewis et al.~"""
    ),
    (
        r"""\emph{Dense-Sparse Hybrid Retrieval:} Dense models""",
        r"""\textbf{Dense-Sparse Hybrid Retrieval.} Dense models""",
        r"""\emph{Dense-Sparse Hybrid Retrieval:} Dense models""",
        r"""\textbf{Dense-Sparse Hybrid Retrieval.} Dense models"""
    ),
    (
        r"""\emph{Graph-Augmented RAG:} Graph-based architectures""",
        r"""\textbf{Graph-Augmented RAG.} Graph-based architectures""",
        r"""\emph{Graph-Augmented RAG:} Graph-based architectures""",
        r"""\textbf{Graph-Augmented RAG.} Graph-based architectures"""
    ),
    (
        r"""\emph{Adaptive Routing and Evaluation:} Adaptive query routing""",
        r"""\textbf{Adaptive Routing \& Evaluation.} Adaptive query routing""",
        r"""\emph{Adaptive Routing and Evaluation:} Adaptive query routing""",
        r"""\textbf{Adaptive Routing \& Evaluation.} Adaptive query routing"""
    ),
    (
        r"""\emph{Positioning Relative to ForensicLLM:} Recent work""",
        r"""\textbf{Positioning Relative to ForensicLLM.} Recent work""",
        r"""\emph{Positioning Relative to ForensicLLM:} Recent work""",
        r"""\textbf{Positioning Relative to ForensicLLM.} Recent work"""
    ),

    # 2. Section III-A: Restore original Config A/B/C/D black text
    (
        r"""Specifically, Config~A uses dense vector retrieval via Chroma~\cite{chroma2023}. Config~B adds BM25 with RRF fusion of top-20 dense and top-20 BM25 candidates. Config~C adds in-memory NetworkX~\cite{hagberg2008networkx} graph traversal, and Config~D enables all three backends simultaneously.""",
        r"""\noindent\textbf{Config~A} uses dense vector retrieval via Chroma~\cite{chroma2023}. \textbf{Config~B} adds BM25 with RRF fusion of top-20 dense and top-20 BM25 candidates. \textbf{Config~C} adds in-memory NetworkX~\cite{hagberg2008networkx} graph traversal. \textbf{Config~D} enables all three backends.""",
        r"""Specifically, Config~A uses dense vector retrieval via Chroma~\cite{chroma2023}. Config~B adds BM25 with RRF fusion of top-20 dense and top-20 BM25 candidates. Config~C adds in-memory NetworkX~\cite{hagberg2008networkx} graph traversal, and Config~D enables all three backends simultaneously.""",
        r"""\noindent\textbf{Config~A} uses dense vector retrieval via Chroma~\cite{chroma2023}. \textbf{Config~B} adds BM25 with RRF fusion of top-20 dense and top-20 BM25 candidates. \textbf{Config~C} adds in-memory NetworkX~\cite{hagberg2008networkx} graph traversal. \textbf{Config~D} enables all three backends."""
    ),

    # 3. Section III-C: Restore original black text headings and phrasing
    (
        r"""When graph traversal is invoked, the engine resolves entity anchors from the query, traverses adjacent edges up to a depth of 2 hops via breadth-first expansion, and extracts attributes from traversed neighbor nodes. {\color{red}Traversed graph nodes are serialized as structured metadata text blocks that are combined with vector-retrieved candidate chunks within the generator's fixed 5-slot context window. When high-degree nodes are traversed, multiple serialized graph blocks populate the top-5 candidate slots, displacing vector-retrieved chunks and creating context dilution.}
This two-hop BFS expansion reflects typical forensic artifact relationship structures, where most associations span 1--2 edges: file-to-user ownership, file-to-process execution, registry key-to-software installation, and browser history-to-URL. Longer traversals risk introducing noise into dense forensic graphs, where high-degree nodes (system directories, common user accounts, shared libraries) create spurious paths.""",
        r"""\textbf{Graph Retrieval Protocol.} When graph traversal is invoked, the engine resolves entity anchors from the query, traverses adjacent edges up to a depth of 2 hops via breadth-first expansion, and extracts attributes from traversed neighbor nodes. {\color{red}Traversed graph nodes are serialized as structured metadata text blocks that are combined with vector-retrieved candidate chunks within the generator's fixed 5-slot context window. When high-degree nodes are traversed, multiple serialized graph blocks populate the top-5 candidate slots, displacing vector-retrieved chunks and creating context dilution.}
\textbf{Traversal Depth Rationale.} The two-hop BFS reflects typical forensic artifact relationship structures. Most forensic associations span 1--2 edges: file-to-user ownership, file-to-process execution, registry key-to-software installation, and browser history-to-URL. Longer traversals risk introducing noise in dense forensic graphs, where high-degree nodes (system directories, common user accounts, shared libraries) create spurious paths.""",
        r"""When graph traversal is invoked, the engine resolves entity anchors from the query, traverses adjacent edges up to a depth of 2 hops via breadth-first expansion, and extracts attributes from traversed neighbor nodes. Traversed graph nodes are serialized as structured metadata text blocks that are combined with vector-retrieved candidate chunks within the generator's fixed 5-slot context window. When high-degree nodes are traversed, multiple serialized graph blocks populate the top-5 candidate slots, displacing vector-retrieved chunks and creating context dilution.
This two-hop BFS expansion reflects typical forensic artifact relationship structures, where most associations span 1--2 edges: file-to-user ownership, file-to-process execution, registry key-to-software installation, and browser history-to-URL. Longer traversals risk introducing noise into dense forensic graphs, where high-degree nodes (system directories, common user accounts, shared libraries) create spurious paths.""",
        r"""\textbf{Graph Retrieval Protocol.} When graph traversal is invoked, the engine resolves entity anchors from the query, traverses adjacent edges up to a depth of 2 hops via breadth-first expansion, and extracts attributes from traversed neighbor nodes. Traversed graph nodes are serialized as structured metadata text blocks that are combined with vector-retrieved candidate chunks within the generator's fixed 5-slot context window. When high-degree nodes are traversed, multiple serialized graph blocks populate the top-5 candidate slots, displacing vector-retrieved chunks and creating context dilution.
\textbf{Traversal Depth Rationale.} The two-hop BFS reflects typical forensic artifact relationship structures. Most forensic associations span 1--2 edges: file-to-user ownership, file-to-process execution, registry key-to-software installation, and browser history-to-URL. Longer traversals risk introducing noise in dense forensic graphs, where high-degree nodes (system directories, common user accounts, shared libraries) create spurious paths."""
    ),

    # 4. Section III-E: Restore original Fallback Mechanics and Observed Routing black text
    (
        r"""The architecture incorporates two deterministic fallback mechanisms: (1)~\emph{router fallback}, where network timeouts or malformed router outputs default deterministically to VECTOR intent; and (2)~\emph{backend fallback}, where queries requesting a disabled modality fall back to the active configuration's available vector backend (pure dense retrieval in Configs~A and C, and hybrid dense+BM25 retrieval with RRF in Configs~B and D).
Under benchmark execution on the canonical benchmark ($N{=}200$), the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%, including all 15 Tier-1 queries) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any benchmark run. {\color{red}When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B. Config~B's observed Tier-1 improvement (57.5\%$\to$70.0\%) thus operates entirely through this dense-sparse fallback path. Conversely, under Config~C (where graph is enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR executed the dense vector retrieval path without invoking graph traversal; the graph backend was evaluated exclusively on the 40 Tier-1 queries dispatched to GRAPH.}""",
        r"""\textbf{Fallback Mechanics:} (1)~\emph{Router fallback:} If router inference fails due to network timeout or malformed output, the system falls back deterministically to VECTOR intent. (2)~\emph{Backend fallback:} If the router requests a modality disabled in the active configuration, the request falls back to the configuration's available vector backend: pure dense retrieval in Configs~A and C, and hybrid dense+BM25 retrieval with RRF in Configs~B and D.
\textbf{Observed Routing Distribution:} On the canonical benchmark ($N{=}200$), the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%, including all 15 Tier-1 queries) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any benchmark run. {\color{red}When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B. Config~B's observed Tier-1 improvement (57.5\%$\to$70.0\%) thus operates entirely through this dense-sparse fallback path. Conversely, under Config~C (where graph is enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR executed the dense vector retrieval path without invoking graph traversal; the graph backend was evaluated exclusively on the 40 Tier-1 queries dispatched to GRAPH.}""",
        r"""The architecture incorporates two deterministic fallback mechanisms: (1)~\emph{router fallback}, where network timeouts or malformed router outputs default deterministically to VECTOR intent; and (2)~\emph{backend fallback}, where queries requesting a disabled modality fall back to the active configuration's available vector backend (pure dense retrieval in Configs~A and C, and hybrid dense+BM25 retrieval with RRF in Configs~B and D).
Under benchmark execution on the canonical benchmark ($N{=}200$), the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%, including all 15 Tier-1 queries) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any benchmark run. When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B. Config~B's observed Tier-1 improvement (57.5\%$\to$70.0\%) thus operates entirely through this dense-sparse fallback path. Conversely, under Config~C (where graph is enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR executed the dense vector retrieval path without invoking graph traversal; the graph backend was evaluated exclusively on the 40 Tier-1 queries dispatched to GRAPH.""",
        r"""\textbf{Fallback Mechanics:} (1)~\emph{Router fallback:} If router inference fails due to network timeout or malformed output, the system falls back deterministically to VECTOR intent. (2)~\emph{Backend fallback:} If the router requests a modality disabled in the active configuration, the request falls back to the configuration's available vector backend: pure dense retrieval in Configs~A and C, and hybrid dense+BM25 retrieval with RRF in Configs~B and D.
\textbf{Observed Routing Distribution:} On the canonical benchmark ($N{=}200$), the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%, including all 15 Tier-1 queries) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any benchmark run. When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B. Config~B's observed Tier-1 improvement (57.5\%$\to$70.0\%) thus operates entirely through this dense-sparse fallback path. Conversely, under Config~C (where graph is enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR executed the dense vector retrieval path without invoking graph traversal; the graph backend was evaluated exclusively on the 40 Tier-1 queries dispatched to GRAPH."""
    ),

    # 5. Section IV-A: Restore exact original black text, mark revised strict scoring in red
    (
        r"""Table~\ref{tab:canonical} reports accuracy by tier under both the independent strict judge (gpt-4o-mini, zero answer repair) and the legacy verifier. {\color{red}Under strict scoring, Config~B achieved 58.0\% overall versus 51.0\% for Config~A (+7.0\,pp, $p{=}0.0043$), confirming and strengthening the legacy baseline (57.0\% vs.\ 50.5\%, +6.5\,pp, $p{=}0.0072$).}""",
        r"""Table~\ref{tab:canonical} reports accuracy by tier. Config~B achieved 57.0\% overall versus 50.5\% for Config~A. {\color{red}Under strict scoring (gpt-4o-mini, zero answer repair), Config~B achieved 58.0\% overall versus 51.0\% for Config~A (+7.0\,pp, $p{=}0.0043$), confirming and strengthening the legacy baseline (57.0\% vs.\ 50.5\%, +6.5\,pp, $p{=}0.0072$).}""",
        r"""Table~\ref{tab:canonical} reports accuracy by tier under both the independent strict judge (gpt-4o-mini, zero answer repair) and the legacy verifier. Under strict scoring, Config~B achieved 58.0\% overall versus 51.0\% for Config~A (+7.0\,pp, $p{=}0.0043$), confirming and strengthening the legacy baseline (57.0\% vs.\ 50.5\%, +6.5\,pp, $p{=}0.0072$).""",
        r"""Table~\ref{tab:canonical} reports accuracy by tier. Config~B achieved 57.0\% overall versus 50.5\% for Config~A. Under strict scoring (gpt-4o-mini, zero answer repair), Config~B achieved 58.0\% overall versus 51.0\% for Config~A (+7.0\,pp, $p{=}0.0043$), confirming and strengthening the legacy baseline (57.0\% vs.\ 50.5\%, +6.5\,pp, $p{=}0.0072$)."""
    ),

    # 6. Section V-D: Restore exact black text for operational recommendations (1)-(3)
    (
        r"""(1)~Use dense-sparse RRF as a strong, validated baseline. (2)~Do not assume graph retrieval improves forensic QA without targeted empirical validation. (3)~Preserve relational metadata via structural chunking. {\color{red}(4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.}""",
        r"""(1)~Use BM25-enabled dense-sparse retrieval with RRF as a strong baseline, validating on the target corpus. (2)~Do not assume graph augmentation improves forensic QA without empirical validation. (3)~Preserve locally relevant relational metadata through structural chunking where possible. {\color{red}(4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.}""",
        r"""(1)~Use dense-sparse RRF as a strong, validated baseline. (2)~Do not assume graph retrieval improves forensic QA without targeted empirical validation. (3)~Preserve relational metadata via structural chunking. (4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.""",
        r"""(1)~Use BM25-enabled dense-sparse retrieval with RRF as a strong baseline, validating on the target corpus. (2)~Do not assume graph augmentation improves forensic QA without empirical validation. (3)~Preserve locally relevant relational metadata through structural chunking where possible. (4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures."""
    ),

    # 7. Section VII: In Conclusion, wrap the updated latency paragraph in RED so black text is 100% original
    (
        r"""Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; {\color{red}router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone.} Config~B (dense+BM25) delivered the most favorable trade-off, offering {\color{red}consistent} accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).""",
        r"""{\color{red}Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).\}""",
        r"""Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).""",
        r"""Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""
    )
]

for idx, (t_tex, r_tex, t_clean, r_clean) in enumerate(replacements):
    if t_tex not in tex:
        print(f"FAILED replacement {idx+1} in paper.tex: {t_tex[:50]}...")
        assert False
    tex = tex.replace(t_tex, r_tex, 1)

    if t_clean not in clean:
        print(f"FAILED replacement {idx+1} in paper_clean.tex: {t_clean[:50]}...")
        assert False
    clean = clean.replace(t_clean, r_clean, 1)
    print(f"Applied replacement {idx+1}")

with open(TEX_FILE, "w", encoding="utf-8") as f:
    f.write(tex)

with open(CLEAN_FILE, "w", encoding="utf-8") as f:
    f.write(clean)

print("Exact black text matching restored successfully!")
