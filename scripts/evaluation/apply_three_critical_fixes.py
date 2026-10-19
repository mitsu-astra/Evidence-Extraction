#!/usr/bin/env python3
"""
apply_three_critical_fixes.py
-----------------------------
Applies the three critical scientific checks:
1. Ensure BM25 gains are strictly framed as non-causal ("associated with", "configuration-level").
2. Make the 24-query HYBRID experiment unmistakably exploratory and post-hoc.
3. Carefully scope graph negative findings to the evaluated unpruned two-hop NetworkX BFS
   + fixed top-5 integration under shared routing, explicitly disavowing any general claim
   that "graph RAG cannot work in forensics".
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
    # 1. Introduction item (3): Frame BM25 as configuration-level association
    (
        r"""(3)~evidence showing where BM25 provides practical benefit, including independent held-out validation;""",
        r"""(3)~evidence showing where the BM25-enabled configuration is associated with practical benefit, including independent held-out validation;""",
        r"""(3)~evidence showing where BM25 provides practical benefit, including independent held-out validation;""",
        r"""(3)~evidence showing where the BM25-enabled configuration is associated with practical benefit, including independent held-out validation;"""
    ),

    # 2. Section III-E: Make 24-query HYBRID experiment unmistakably exploratory & post-hoc
    (
        r"""To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved 62.5\% accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J).""",
        r"""To explore whether the HYBRID architecture could theoretically offer utility under queries designed specifically for cross-modal joins, we conducted an exploratory post-hoc investigation on 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved 62.5\% accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. This synthetic evaluation is strictly exploratory and hypothesis-generating; it was conducted post-hoc to probe architectural limits, is deliberately not part of the pre-specified confirmatory testing family (Section~III-J), and does not alter the primary benchmark conclusions.""",
        r"""To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved 62.5\% accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J).""",
        r"""To explore whether the HYBRID architecture could theoretically offer utility under queries designed specifically for cross-modal joins, we conducted an exploratory post-hoc investigation on 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved 62.5\% accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. This synthetic evaluation is strictly exploratory and hypothesis-generating; it was conducted post-hoc to probe architectural limits, is deliberately not part of the pre-specified confirmatory testing family (Section~III-J), and does not alter the primary benchmark conclusions."""
    ),

    # 3. Section IV-E: De-causalize "driven by" on held-out gain
    (
        r"""The +30\,pp held-out gain was driven primarily by Tier-1 queries (6.7\% vs.\ 66.7\%), with modest Tier-2/3 gains. On canonical data, BM25 improved Tier-1 numerically without reaching significance ($p{=}0.125$).""",
        r"""The +30\,pp held-out configuration gain was concentrated primarily in Tier-1 queries (6.7\% vs.\ 66.7\%), with modest Tier-2/3 gains. On canonical data, the BM25-enabled configuration improved Tier-1 numerically without reaching significance ($p{=}0.125$).""",
        r"""The +30\,pp held-out gain was driven primarily by Tier-1 queries (6.7\% vs.\ 66.7\%), with modest Tier-2/3 gains. On canonical data, BM25 improved Tier-1 numerically without reaching significance ($p{=}0.125$).""",
        r"""The +30\,pp held-out configuration gain was concentrated primarily in Tier-1 queries (6.7\% vs.\ 66.7\%), with modest Tier-2/3 gains. On canonical data, the BM25-enabled configuration improved Tier-1 numerically without reaching significance ($p{=}0.125$)."""
    ),

    # 4. Section IV-I: De-causalize "driving the retrieval gains"
    (
        r"""consistent with lexical complementarity driving the retrieval gains.""",
        r"""consistent with lexical complementarity contributing to the observed configuration-level retrieval gains.""",
        r"""consistent with lexical complementarity driving the retrieval gains.""",
        r"""consistent with lexical complementarity contributing to the observed configuration-level retrieval gains."""
    ),

    # 5. Section V-B: Carefully scope graph negative result to evaluated 2-hop BFS + top-5 integration
    (
        r"""\subsection{Graph Retrieval Negative Result}

Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). {\color{red}Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII).}""",
        r"""\subsection{Graph Retrieval Negative Result}

Under the evaluated unpruned two-hop BFS design and router dispatch policy, graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). {\color{red}Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. Crucially, this negative finding does not indicate that knowledge graphs cannot benefit digital forensics in general; rather, it is specific to \emph{unpruned two-hop NetworkX BFS traversal on structural filesystem multigraphs} within a fixed top-5 context budget, where context dilution and attribute redundancy suppress graph utility. Alternative graph paradigms---such as hierarchical community summarization~\cite{edge2024graphrag}, query-adaptive traversal depth, or semantic edge pruning---may yield different trade-offs and remain important future work (Section~VIII).}""",
        r"""\subsection{Graph Retrieval Negative Result}

Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII).""",
        r"""\subsection{Graph Retrieval Negative Result}

Under the evaluated unpruned two-hop BFS design and router dispatch policy, graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. Crucially, this negative finding does not indicate that knowledge graphs cannot benefit digital forensics in general; rather, it is specific to \emph{unpruned two-hop NetworkX BFS traversal on structural filesystem multigraphs} within a fixed top-5 context budget, where context dilution and attribute redundancy suppress graph utility. Alternative graph paradigms---such as hierarchical community summarization~\cite{edge2024graphrag}, query-adaptive traversal depth, or semantic edge pruning---may yield different trade-offs and remain important future work (Section~VIII)."""
    ),

    # 6. Section VI: Limitations - explicit disavowal of universal negative graph claim
    (
        r"""Third, our graph retrieval findings apply specifically to unpruned two-hop BFS expansion on structural filesystem multigraphs; alternative graph paradigms, such as hierarchical community summarization or semantic pruning, may yield different cost-benefit trade-offs.""",
        r"""Third, our graph retrieval findings are strictly scoped to unpruned two-hop BFS expansion on structural filesystem multigraphs with fixed top-5 context integration under shared routing; they should not be interpreted as an indictment of knowledge graphs in forensics broadly. Alternative graph architectures, such as hierarchical community summarization, relation-filtered subgraphs, or semantic pruning, may yield distinct cost-benefit trade-offs.""",
        r"""Third, our graph retrieval findings apply specifically to unpruned two-hop BFS expansion on structural filesystem multigraphs; alternative graph paradigms, such as hierarchical community summarization or semantic pruning, may yield different cost-benefit trade-offs.""",
        r"""Third, our graph retrieval findings are strictly scoped to unpruned two-hop BFS expansion on structural filesystem multigraphs with fixed top-5 context integration under shared routing; they should not be interpreted as an indictment of knowledge graphs in forensics broadly. Alternative graph architectures, such as hierarchical community summarization, relation-filtered subgraphs, or semantic pruning, may yield distinct cost-benefit trade-offs."""
    ),

    # 7. Section VII: Conclusion - explicit scoping of graph architecture
    (
        r"""{\color{red}Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).}""",
        r"""{\color{red}Conversely, the evaluated unpruned two-hop NetworkX BFS graph architecture with fixed top-5 integration provided no measurable accuracy benefit under observed benchmark routing, while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent configuration-level accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).}""",
        r"""Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s).""",
        r"""Conversely, the evaluated unpruned two-hop NetworkX BFS graph architecture with fixed top-5 integration provided no measurable accuracy benefit under observed benchmark routing, while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent configuration-level accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""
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
    clean = f.write(clean)

print("All 3 critical scientific checks successfully applied!")
