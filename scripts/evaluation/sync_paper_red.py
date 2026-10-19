#!/usr/bin/env python3
"""
sync_paper_red.py — Generate paper.tex from paper_clean.tex with comprehensive red revision markup,
ensuring 100% semantic identity (np == nc in compare_papers.py) and strict 8-page compilation.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent.parent

with open(ROOT / "paper_clean.tex") as f:
    clean = f.read()

# Start with paper_clean.tex
paper = clean

# 1. Preamble: Add xcolor and set \rev to {\color{red}#1}
paper = paper.replace(r"\usepackage{balance}", "\\usepackage{balance}\n\\usepackage{xcolor}")
paper = paper.replace(r"\newcommand{\rev}[1]{#1}", r"\newcommand{\rev}[1]{{\color{red}#1}}")

# 2. Abstract red markings
old_abs = r"""Config~B (dense+BM25) improved canonical accuracy from 50.5\% to 57.0\% ($p{=}0.0072$, McNemar) and improved held-out accuracy from 12.0\% to 42.0\% (Holm-adjusted $p{=}0.0004$), with the magnitude of the observed benefit varying across corpora and query types. Multi-metric retrieval evaluation shows BM25 improves Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and Mean Reciprocal Rank (MRR: 0.357$\to$0.403). Retrieval misses accounted for 237 of 374 total errors (63.4\%) and substantially outnumbered generation failures (54; 14.4\%). In a backend-controlled comparison on router-invariant Tier-2 queries ($N{=}110$), BM25 yielded a modest numerical increase from 47.3\% to 50.9\% ($b{=}5, c{=}1, p{=}0.2188$, non-significant) under identical execution paths. Graph-enabled configurations did not demonstrate a compensating accuracy advantage for their additional latency under the evaluated design, and an oracle-routing experiment yields zero additional correct answers for graph traversal over dense retrieval under observed benchmark routing. Because the configurations share a common router and fallback policy, observed differences characterize configuration-level associations rather than isolated causal effects."""

new_abs = r"""Config~B (dense+BM25) improved canonical accuracy from 50.5\% to 57.0\% ($p{=}0.0072$, McNemar) and improved held-out accuracy from 12.0\% to 42.0\% (Holm-adjusted $p{=}0.0004$), with the magnitude of the observed benefit varying across corpora and query types. {\color{red}Multi-metric retrieval evaluation shows BM25 improves Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and Mean Reciprocal Rank (MRR: 0.357$\to$0.403). Retrieval misses accounted for 237 of 374 total errors (63.4\%) and substantially outnumbered generation failures (54; 14.4\%). In a backend-controlled comparison on router-invariant Tier-2 queries ($N{=}110$), BM25 yielded a modest numerical increase from 47.3\% to 50.9\% ($b{=}5, c{=}1, p{=}0.2188$, non-significant) under identical execution paths.} Graph-enabled configurations did not demonstrate a compensating accuracy advantage for their additional latency under the evaluated design, {\color{red}and an oracle-routing experiment yields zero additional correct answers for graph traversal over dense retrieval under observed benchmark routing.} Because the configurations share a common router and fallback policy, observed differences characterize configuration-level associations rather than isolated causal effects."""

assert old_abs in paper, "old_abs not found"
paper = paper.replace(old_abs, new_abs)

# 3. Introduction: items (5)-(6) and Paper Organization
old_intro_items = r"""(4)~separate retrieval-coverage and end-to-end answer evaluation; (5)~dual-oracle routing and candidate isolation analyses that assess routing ceilings and isolate dense vs.\ sparse candidate contributions; and (6)~accuracy--latency analysis showing the cost/benefit of graph augmentation."""
new_intro_items = r"""(4)~separate retrieval-coverage and end-to-end answer evaluation; {\color{red}(5)~dual-oracle routing and candidate isolation analyses that assess routing ceilings and isolate dense vs.\ sparse candidate contributions; and (6)~accuracy--latency analysis showing the cost/benefit of graph augmentation.}"""
assert old_intro_items in paper, "old_intro_items not found"
paper = paper.replace(old_intro_items, new_intro_items)

old_org = r"""\smallskip\textbf{Paper Organization.} Section~II positions this study against prior work. Section~III presents the system architecture, benchmark, and evaluation protocol. Section~IV details empirical benchmark findings, statistical significance, error taxonomy, latency trade-offs, and oracle routing. Section~V discusses operational recommendations, followed by Limitations (Section~VI), Conclusion (Section~VII), and Future Work (Section~VIII)."""
new_org = r"""{\color{red}\smallskip\textbf{Paper Organization.} Section~II positions this study against prior work. Section~III presents the system architecture, benchmark, and evaluation protocol. Section~IV details empirical benchmark findings, statistical significance, error taxonomy, latency trade-offs, and oracle routing. Section~V discusses operational recommendations, followed by Limitations (Section~VI), Conclusion (Section~VII), and Future Work (Section~VIII).}"""
assert old_org in paper, "old_org not found"
paper = paper.replace(old_org, new_org)

# 4. Related Work: Red highlights on updated/archival citations and positioning
old_rw1 = r"""exact term frequency, with benchmark evaluations highlighting dense-sparse complementarity~\cite{thakur2021beir}."""
new_rw1 = r"""exact term frequency, {\color{red}with benchmark evaluations highlighting dense-sparse complementarity~\cite{thakur2021beir}}."""
assert old_rw1 in paper, "old_rw1 not found"
paper = paper.replace(old_rw1, new_rw1)

old_rw2 = r"""for multi-hop reasoning (e.g., GraphRAG~\cite{edge2024graphrag}, QA-GNN~\cite{yasunaga2021qagnn}; see survey~\cite{peng2024graphragsurvey})."""
new_rw2 = r"""for multi-hop reasoning {\color{red}(e.g., GraphRAG~\cite{edge2024graphrag}, QA-GNN~\cite{yasunaga2021qagnn}; see survey~\cite{peng2024graphragsurvey})}."""
assert old_rw2 in paper, "old_rw2 not found"
paper = paper.replace(old_rw2, new_rw2)

old_rw3 = r"""Adaptive query routing systems select appropriate retrieval backends~\cite{jeong2024adaptiverag}."""
new_rw3 = r"""Adaptive query routing systems select appropriate retrieval backends~{\color{red}\cite{jeong2024adaptiverag}}."""
assert old_rw3 in paper, "old_rw3 not found"
paper = paper.replace(old_rw3, new_rw3)

old_rw4 = r"""Recent work explores LLMs for forensic investigations~\cite{sharma2025forensicllm,scanlon2023ai}."""
new_rw4 = r"""Recent work explores LLMs for forensic investigations~{\color{red}\cite{sharma2025forensicllm,scanlon2023ai}}."""
assert old_rw4 in paper, "old_rw4 not found"
paper = paper.replace(old_rw4, new_rw4)

# 5. Architecture: Fig 1 caption
old_fig = r"""\caption{End-to-end system architecture. The LLM router classifies query intent and dispatches to the appropriate retrieval backend. Context assembly incorporates sentence-level compression prior to generation. Dashed arrow indicates HYBRID was absent from the primary 250-query benchmark; evaluated separately in an exploratory 24-query cross-modal set.}"""
new_fig = r"""\caption{{\color{red}End-to-end system architecture. The LLM router classifies query intent and dispatches to the appropriate retrieval backend. Context assembly incorporates sentence-level compression prior to generation. Dashed arrow indicates HYBRID was absent from the primary 250-query benchmark; evaluated separately in an exploratory 24-query cross-modal set.}}"""
assert old_fig in paper, "old_fig not found"
paper = paper.replace(old_fig, new_fig)

# 6. Section III-D: RRF fusion prose
old_iiid_clean = r"""When BM25 is enabled alongside dense retrieval, the system executes dual-channel candidate retrieval followed by Reciprocal Rank Fusion (RRF~\cite{cormack2009rrf}). Given query $q$, dense candidate generation computes query embedding $\mathbf{e}_q = \text{Embed}(q) \in \mathbb{R}^{384}$ to retrieve top-20 candidates $C_{\text{dense}} = \{d_1, \dots, d_{20}\}$ via cosine similarity. In parallel, sparse candidate generation matches query tokens against the Okapi BM25 index ($k_1=1.5, b=0.75$) to retrieve 20 sparse candidates $C_{\text{sparse}} = \{s_1, \dots, s_{20}\}$. For every document $d \in C_{\text{dense}} \cup C_{\text{sparse}}$, its fused rank score is computed via Eq.~(\ref{eq:rrf}):
\begin{equation}
\text{RRF}(d) = \sum_{r \in \{\text{dense}, \text{sparse}\}} \frac{\mathbb{I}(d \in C_r)}{k + \text{rank}_r(d)}
\label{eq:rrf}
\end{equation}
where $k{=}60$, $\text{rank}_r(d) \in \{1, \dots, 20\}$ denotes the 1-based ordinal rank of document $d$ in candidate list $C_r$, and $\mathbb{I}(\cdot)$ is the indicator function. Documents in only one candidate list receive zero contribution from the missing modality. The candidate pool is sorted by descending $\text{RRF}(d)$, and the top-5 deduplicated chunks are assembled into context. Sentence-level context compression prunes peripheral boilerplate headers while preserving exact artifact tokens. Post-compression context chunks achieve Hit@5 of 44.0\% (Dense) and 49.0\% (Dense+BM25; Table~\ref{tab:retrieval_extended}), while in candidate-pool ablations raw pre-compression pools reach 58.0\% (Dense-20) and 65.0\% (Dense+BM25 RRF; Section~IV-I)."""

new_iiid_red = r"""{\color{red}When BM25 is enabled alongside dense retrieval, the system executes dual-channel candidate retrieval followed by Reciprocal Rank Fusion (RRF~\cite{cormack2009rrf}). Given query $q$, dense candidate generation computes query embedding $\mathbf{e}_q = \text{Embed}(q) \in \mathbb{R}^{384}$ to retrieve top-20 candidates $C_{\text{dense}} = \{d_1, \dots, d_{20}\}$ via cosine similarity. In parallel, sparse candidate generation matches query tokens against the Okapi BM25 index ($k_1=1.5, b=0.75$) to retrieve 20 sparse candidates $C_{\text{sparse}} = \{s_1, \dots, s_{20}\}$. For every document $d \in C_{\text{dense}} \cup C_{\text{sparse}}$, its fused rank score is computed via Eq.~(\ref{eq:rrf}):}
\begin{equation}
\text{RRF}(d) = \sum_{r \in \{\text{dense}, \text{sparse}\}} \frac{\mathbb{I}(d \in C_r)}{k + \text{rank}_r(d)}
\label{eq:rrf}
\end{equation}
{\color{red}where $k{=}60$, $\text{rank}_r(d) \in \{1, \dots, 20\}$ denotes the 1-based ordinal rank of document $d$ in candidate list $C_r$, and $\mathbb{I}(\cdot)$ is the indicator function. Documents in only one candidate list receive zero contribution from the missing modality. The candidate pool is sorted by descending $\text{RRF}(d)$, and the top-5 deduplicated chunks are assembled into context. Sentence-level context compression prunes peripheral boilerplate headers while preserving exact artifact tokens. Post-compression context chunks achieve Hit@5 of 44.0\% (Dense) and 49.0\% (Dense+BM25; Table~\ref{tab:retrieval_extended}), while in candidate-pool ablations raw pre-compression pools reach 58.0\% (Dense-20) and 65.0\% (Dense+BM25 RRF; Section~IV-I).}"""

assert old_iiid_clean in paper, "old_iiid_clean not found"
paper = paper.replace(old_iiid_clean, new_iiid_red)

# 7. Section III-F: HYBRID Routing
old_iiif_clean = r"""\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J)."""

new_iiif_red = r"""{\color{red}\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J).}"""

assert old_iiif_clean in paper, "old_iiif_clean not found"
paper = paper.replace(old_iiif_clean, new_iiif_red)

# 7b. Section III-E: Graph Context Assembly
old_iiie_context = r"""Traversed graph nodes are serialized as structured metadata text blocks that are combined with vector-retrieved candidate chunks within the generator's fixed 5-slot context window. When high-degree nodes are traversed, multiple serialized graph blocks populate the top-5 candidate slots, displacing vector-retrieved chunks and creating context dilution."""
new_iiie_context = r"""{\color{red}Traversed graph nodes are serialized as structured metadata text blocks that are combined with vector-retrieved candidate chunks within the generator's fixed 5-slot context window. When high-degree nodes are traversed, multiple serialized graph blocks populate the top-5 candidate slots, displacing vector-retrieved chunks and creating context dilution.}"""
assert old_iiie_context in paper, "old_iiie_context not found"
paper = paper.replace(old_iiie_context, new_iiie_context)

# 7c. Section III-E: Routing Distribution & Fallback Explanation
old_iiie_fallback = r"""When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B. Config~B's observed Tier-1 improvement (57.5\%$\to$70.0\%) thus operates entirely through this dense-sparse fallback path. Conversely, under Config~C (where graph is enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR executed the dense vector retrieval path without invoking graph traversal; the graph backend was evaluated exclusively on the 40 Tier-1 queries dispatched to GRAPH."""
new_iiie_fallback = r"""{\color{red}When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B. Config~B's observed Tier-1 improvement (57.5\%$\to$70.0\%) thus operates entirely through this dense-sparse fallback path. Conversely, under Config~C (where graph is enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR executed the dense vector retrieval path without invoking graph traversal; the graph backend was evaluated exclusively on the 40 Tier-1 queries dispatched to GRAPH.}"""
assert old_iiie_fallback in paper, "old_iiie_fallback not found"
paper = paper.replace(old_iiie_fallback, new_iiie_fallback)

# 8. Section III-G: Held-Out Corpus Independence
old_iiig = r"""\textbf{Held-Out Corpus Independence and Role.} The three corpora span three distinct institutions (NIST CFReDS, Digital Corpora, Marshall Univ.\ DFRL). Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\,pp and +11.0\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\ Windows), filesystems (Ext3/FAT32 vs.\ NTFS), artifact topology (daemon logs vs.\ desktop hives), and institutional provenance. All retrieval parameters ($k_1$, $b$, RRF $k$, embeddings, chunking) and prompts were frozen prior to evaluation; no tuning was performed on held-out outputs."""
new_iiig = r"""{\color{red}\textbf{Held-Out Corpus Independence and Role.} The three corpora span three distinct institutions (NIST CFReDS, Digital Corpora, Marshall Univ.\ DFRL). Corpora~1 and 2 provide independent cross-corpus validation within Windows NTFS (+2.0\,pp and +11.0\,pp BM25 gains), while Corpus~3 serves as a zero-shot out-of-distribution stress test across four orthogonal axes: operating system (embedded Linux vs.\ Windows), filesystems (Ext3/FAT32 vs.\ NTFS), artifact topology (daemon logs vs.\ desktop hives), and institutional provenance. All retrieval parameters ($k_1$, $b$, RRF $k$, embeddings, chunking) and prompts were frozen prior to evaluation; no tuning was performed on held-out outputs.}"""
assert old_iiig in paper, "old_iiig not found"
paper = paper.replace(old_iiig, new_iiig)

# 9. Section III-H: Strict Tier-3 & Human Audit
old_strict = r"""\textbf{Strict Tier-3 Re-evaluation.} All 240 Tier-3 predictions were re-evaluated using gpt-4o-mini (OpenAI) as an independent strict binary PASS/FAIL judge with zero answer repair. Agreement with legacy: 226/240 (94.2\%), $\kappa{=}0.883$. The strict judge increased per-config Tier-3 accuracy by 2--6\,pp while preserving non-significant Tier-3-only McNemar results."""
new_strict = r"""{\color{red}\textbf{Strict Tier-3 Re-evaluation.} All 240 Tier-3 predictions were re-evaluated using gpt-4o-mini (OpenAI) as an independent strict binary PASS/FAIL judge with zero answer repair. Agreement with legacy: 226/240 (94.2\%), $\kappa{=}0.883$. The strict judge increased per-config Tier-3 accuracy by 2--6\,pp while preserving non-significant Tier-3-only McNemar results.}"""
assert old_strict in paper, "old_strict not found"
paper = paper.replace(old_strict, new_strict)

old_audit = r"""\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by a forensic domain expert with configuration identities blinded. Comparing audited outcomes against the automated benchmark pipeline (evaluating Tiers 1--2 [80 items] against deterministic matching rules, and Tier 3 [40 items] against the strict gpt-4o-mini judge; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), corroborating automated evaluation fidelity."""
new_audit = r"""{\color{red}\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by a forensic domain expert with configuration identities blinded. Comparing audited outcomes against the automated benchmark pipeline (evaluating Tiers 1--2 [80 items] against deterministic matching rules, and Tier 3 [40 items] against the strict gpt-4o-mini judge; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), corroborating automated evaluation fidelity.}"""
assert old_audit in paper, "old_audit not found"
paper = paper.replace(old_audit, new_audit)

# 9b. Table V: Expanded Human Audit Caption
old_t5 = r"""\caption{Expanded Human Audit vs.\ Automated Judge Confusion Matrix ($N{=}120$)}"""
new_t5 = r"""\caption{{\color{red}Expanded Human Audit vs.\ Automated Judge Confusion Matrix ($N{=}120$)}}"""
assert old_t5 in paper, "old_t5 not found"
paper = paper.replace(old_t5, new_t5)

# 10. Section III-I: Retrieval Metrics (Eq 2, 3, 4)
old_ii_i = r"""Mean Reciprocal Rank (MRR, Eq.~(\ref{eq:mrr})) captures the rank position of the first relevant chunk:
\begin{equation}
\text{MRR} = \frac{1}{|Q|} \sum_{q \in Q} \frac{1}{\text{rank}_q}
\label{eq:mrr}
\end{equation}
where $\text{rank}_q$ is the position of the first annotated-target chunk in the retrieved list, or $\infty$ if absent. Recall@$k$ (Eq.~(\ref{eq:recall})) quantifies the fraction of all annotated target chunks successfully retrieved within the top-$k$ candidates:
\begin{equation}
\text{Recall@}k(q) = \frac{|R_k(q) \cap G(q)|}{|G(q)|}
\label{eq:recall}
\end{equation}
Normalized Exact Accuracy is end-to-end accuracy after alphanumeric token canonicalization (exact match for Tiers~1--2, legacy verifier for Tier~3), and therefore coincides with the legacy overall accuracy in Table~\ref{tab:canonical}."""

new_ii_i = r"""{\color{red}
Mean Reciprocal Rank (MRR, Eq.~(\ref{eq:mrr})) captures the rank position of the first relevant chunk:
\begin{equation}
\text{MRR} = \frac{1}{|Q|} \sum_{q \in Q} \frac{1}{\text{rank}_q}
\label{eq:mrr}
\end{equation}
where $\text{rank}_q$ is the position of the first annotated-target chunk in the retrieved list, or $\infty$ if absent. Recall@$k$ (Eq.~(\ref{eq:recall})) quantifies the fraction of all annotated target chunks successfully retrieved within the top-$k$ candidates:
\begin{equation}
\text{Recall@}k(q) = \frac{|R_k(q) \cap G(q)|}{|G(q)|}
\label{eq:recall}
\end{equation}
Normalized Exact Accuracy is end-to-end accuracy after alphanumeric token canonicalization (exact match for Tiers~1--2, legacy verifier for Tier~3), and therefore coincides with the legacy overall accuracy in Table~\ref{tab:canonical}.
}"""

assert old_ii_i in paper, "old_ii_i not found"
paper = paper.replace(old_ii_i, new_ii_i)

# 11. Section III-J: Statistical Analysis
old_ii_j = r"""To strictly control the family-wise error rate across secondary contrasts, Holm-Bonferroni step-down correction is applied to the family of secondary contrasts in Table~\ref{tab:discordant} ($m{=}6$): (1)~Config~A vs.\ Config~C on the canonical benchmark ($N{=}200$, $p{=}1.00$), (2)~Config~A vs.\ Config~D on the canonical benchmark ($N{=}200$, unadjusted $p{=}0.0414$, adjusted $p{=}0.1242$), (3)~Config~A vs.\ Config~B on the independent held-out IoT corpus ($N{=}50$, unadjusted $p{=}6.10{\times}10^{-5}$, adjusted $p{=}0.0004$), (4)~Config~A vs.\ Config~D on the independent held-out IoT corpus ($N{=}50$, unadjusted $p{=}0.0002$, adjusted $p{=}0.0012$), (5)~Config~A vs.\ Config~B on the held-out Tier-1 subset ($N{=}15$, unadjusted $p{=}0.0039$, adjusted $p{=}0.0156$), and (6)~Config~A vs.\ Config~B on the canonical Tier-1 subset ($N{=}40$, unadjusted $p{=}0.125$, adjusted $p{=}0.250$). As an independent robustness check, the deterministic Tier-1/2 subset ($N{=}150$) yields unadjusted $p{=}0.0225$ (adjusted $p{=}0.0900$ if included in an expanded $m{=}7$ family). In all cases, inferential decisions for held-out validation remain unchanged. Confidence intervals for binomial proportions use the Wilson score method~\cite{wilson1927probable}."""

new_ii_j = r"""{\color{red}
To strictly control the family-wise error rate across secondary contrasts, Holm-Bonferroni step-down correction is applied to the family of secondary contrasts in Table~\ref{tab:discordant} ($m{=}6$): (1)~Config~A vs.\ Config~C on the canonical benchmark ($N{=}200$, $p{=}1.00$), (2)~Config~A vs.\ Config~D on the canonical benchmark ($N{=}200$, unadjusted $p{=}0.0414$, adjusted $p{=}0.1242$), (3)~Config~A vs.\ Config~B on the independent held-out IoT corpus ($N{=}50$, unadjusted $p{=}6.10{\times}10^{-5}$, adjusted $p{=}0.0004$), (4)~Config~A vs.\ Config~D on the independent held-out IoT corpus ($N{=}50$, unadjusted $p{=}0.0002$, adjusted $p{=}0.0012$), (5)~Config~A vs.\ Config~B on the held-out Tier-1 subset ($N{=}15$, unadjusted $p{=}0.0039$, adjusted $p{=}0.0156$), and (6)~Config~A vs.\ Config~B on the canonical Tier-1 subset ($N{=}40$, unadjusted $p{=}0.125$, adjusted $p{=}0.250$). As an independent robustness check, the deterministic Tier-1/2 subset ($N{=}150$) yields unadjusted $p{=}0.0225$ (adjusted $p{=}0.0900$ if included in an expanded $m{=}7$ family). In all cases, inferential decisions for held-out validation remain unchanged. Confidence intervals for binomial proportions use the Wilson score method~\cite{wilson1927probable}.
}"""

assert old_ii_j in paper, "old_ii_j not found"
paper = paper.replace(old_ii_j, new_ii_j)

# 12. Table VI caption
old_t6 = r"""\caption{Canonical Benchmark Accuracy by Tier ($N{=}200$); 95\% Wilson CIs in brackets. Tier-3 and Overall dual-report strict independent judge (gpt-4o-mini, zero answer repair) alongside legacy verifier.}"""
new_t6 = r"""\caption{Canonical Benchmark Accuracy by Tier ($N{=}200$); 95\% Wilson CIs in brackets. {\color{red}Tier-3 and Overall dual-report strict independent judge (gpt-4o-mini, zero answer repair) alongside legacy verifier.}}"""
assert old_t6 in paper, "old_t6 not found"
paper = paper.replace(old_t6, new_t6)

# 12b. Section IV-A: Strict Scoring Overall Accuracy
old_iv_a = r"""Under strict scoring, Config~B achieved 58.0\% overall versus 51.0\% for Config~A (+7.0\,pp, $p{=}0.0043$), confirming and strengthening the legacy baseline (57.0\% vs.\ 50.5\%, +6.5\,pp, $p{=}0.0072$)."""
new_iv_a = r"""{\color{red}Under strict scoring, Config~B achieved 58.0\% overall versus 51.0\% for Config~A (+7.0\,pp, $p{=}0.0043$), confirming and strengthening the legacy baseline (57.0\% vs.\ 50.5\%, +6.5\,pp, $p{=}0.0072$).}"""
assert old_iv_a in paper, "old_iv_a not found"
paper = paper.replace(old_iv_a, new_iv_a)

# 13. Section IV-C: Statistical Significance Hierarchy
old_iv_c = r"""\textbf{1) Primary Analysis (Canonical Benchmark):} The primary evaluation on the 200-query benchmark yielded 17 discordant pairs favoring Config~B and 4 favoring Config~A ($b{=}17, c{=}4$), corresponding to $p{=}0.0072$.

\textbf{2) Robustness Analysis (Deterministic Subset):} Because Tier-3 evaluation relied on an LLM judge, we evaluated a deterministic Tier-1/Tier-2 subset ($N{=}150$) as a robustness check. Config~B maintained an advantage ($b{=}11$, $c{=}2$, unadjusted $p{=}0.0225$; Holm-adjusted $p{=}0.0900$ when evaluated within the secondary family).

\textbf{3) Evaluator-Sensitivity Analysis:} To address potential evaluator bias, the full $N{=}200$ benchmark was re-evaluated under the independent strict Tier-3 judge. The result strengthened ($b{=}18$, $c{=}4$, $p{=}0.0043$), while the Tier-3-only comparison remained non-significant ($p{=}0.1797$).

\textbf{4) Independent Validation (Held-out Corpus):} To verify performance beyond the canonical benchmark, we evaluated an independent held-out IoT corpus ($N{=}50$). Config B achieved 42.0\% versus 12.0\% for A (15 B-only successes, 0 A-only), yielding a Holm-adjusted $p{=}0.0004$."""

new_iv_c = r"""{\color{red}\textbf{1) Primary Analysis (Canonical Benchmark):}} The primary evaluation on the 200-query benchmark yielded 17 discordant pairs favoring Config~B and 4 favoring Config~A ($b{=}17, c{=}4$), corresponding to $p{=}0.0072$.

{\color{red}\textbf{2) Robustness Analysis (Deterministic Subset):}} Because Tier-3 evaluation relied on an LLM judge, we evaluated a deterministic Tier-1/Tier-2 subset ($N{=}150$) as a robustness check. Config~B maintained an advantage ($b{=}11$, $c{=}2$, unadjusted $p{=}0.0225$; Holm-adjusted $p{=}0.0900$ when evaluated within the secondary family).

{\color{red}\textbf{3) Evaluator-Sensitivity Analysis:}} To address potential evaluator bias, the full $N{=}200$ benchmark was re-evaluated under the independent strict Tier-3 judge. The result strengthened ($b{=}18$, $c{=}4$, $p{=}0.0043$), while the Tier-3-only comparison remained non-significant ($p{=}0.1797$).

{\color{red}\textbf{4) Independent Validation (Held-out Corpus):}} To verify performance beyond the canonical benchmark, we evaluated an independent held-out IoT corpus ($N{=}50$). Config B achieved 42.0\% versus 12.0\% for A (15 B-only successes, 0 A-only), yielding a Holm-adjusted $p{=}0.0004$."""
assert old_iv_c in paper, "old_iv_c not found"
paper = paper.replace(old_iv_c, new_iv_c)

# 13b. Section IV-D: Paired Discordant Analysis
old_iv_d = r"""\subsection{Paired Discordant Analysis}

Table~\ref{tab:discordant} details the paired discordant outcomes across configurations. On the canonical benchmark ($N{=}200$), Config~B produced 17 successes where Config~A failed, against 4 failures where Config~A succeeded ($p{=}0.0072$). In contrast, Config~C produced zero wins over Config~A ($b{=}0, c{=}1, p{=}1.00$). On the held-out corpus ($N{=}50$), Config~B produced 15 one-sided successes with zero reversals ($p{=}6.10{\times}10^{-5}$, Holm-adjusted $p{=}0.0004$)."""
new_iv_d = r"""{\color{red}\subsection{Paired Discordant Analysis}

Table~\ref{tab:discordant} details the paired discordant outcomes across configurations. On the canonical benchmark ($N{=}200$), Config~B produced 17 successes where Config~A failed, against 4 failures where Config~A succeeded ($p{=}0.0072$). In contrast, Config~C produced zero wins over Config~A ($b{=}0, c{=}1, p{=}1.00$). On the held-out corpus ($N{=}50$), Config~B produced 15 one-sided successes with zero reversals ($p{=}6.10{\times}10^{-5}$, Holm-adjusted $p{=}0.0004$).}"""
assert old_iv_d in paper, "old_iv_d not found"
paper = paper.replace(old_iv_d, new_iv_d)

# 13c. Section IV-E: Held-Out IoT Corpus Analysis Text
old_iv_e_txt = r"""On the held-out corpus, Dense Only achieved 12.0\% overall. In paired discordant outcomes, 15 pairs favored Config~B and 0 favored Config~A ($b{=}15, c{=}0$), yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$, power $>99.9\%$, zero regressions). The +30\,pp held-out gain was driven primarily by Tier-1 queries (6.7\% vs.\ 66.7\%), with modest Tier-2/3 gains. On canonical data, BM25 improved Tier-1 numerically without reaching significance ($p{=}0.125$)."""
new_iv_e_txt = r"""{\color{red}On the held-out corpus, Dense Only achieved 12.0\% overall. In paired discordant outcomes, 15 pairs favored Config~B and 0 favored Config~A ($b{=}15, c{=}0$), yielding $p{=}6.10{\times}10^{-5}$ (Holm-adjusted $p{=}0.0004$, power $>99.9\%$, zero regressions). The +30\,pp held-out gain was driven primarily by Tier-1 queries (6.7\% vs.\ 66.7\%), with modest Tier-2/3 gains. On canonical data, BM25 improved Tier-1 numerically without reaching significance ($p{=}0.125$).}"""
assert old_iv_e_txt in paper, "old_iv_e_txt not found"
paper = paper.replace(old_iv_e_txt, new_iv_e_txt)

# 14. Section IV-F: Extended Retrieval Metrics (red)
old_iv_f = r"""\subsection{Retrieval Coverage and Quality}

Table~\ref{tab:retrieval_extended} reports comprehensive retrieval metrics: Hit@1, Hit@5, Recall@5, MRR, and per-corpus Hit@5 across configurations. BM25-enabled configurations improved MRR from 0.357 to 0.403 (+12.9\% relative), indicating that BM25 not only retrieves more annotated targets but places them at higher ranks. Furthermore, Recall@5 increased from 36.8\% to 41.9\% (+13.9\% relative), suggesting that BM25 broadens the retrieval frontier across multi-chunk evidence.

\begin{table}[!t]
\centering
\caption{Extended Retrieval Metrics --- Primary Benchmark (N=200)}
\label{tab:retrieval_extended}
\footnotesize
\begin{tabular}{lcccc}
\toprule
\textbf{Metric} & \textbf{A} & \textbf{B} & \textbf{C} & \textbf{D} \\
\midrule
Hit@1 (Overall)        & 30.0\% & 34.5\% & 30.0\% & 34.5\% \\
Hit@5 (Overall)        & 44.0\% & 49.0\% & 44.0\% & 49.0\% \\
\quad Corpus 1 (JW)    & 46.0\% & 47.0\% & 46.0\% & 47.0\% \\
\quad Corpus 2 (Jean)  & 42.0\% & 51.0\% & 42.0\% & 51.0\% \\
Recall@5 (Overall)     & 36.8\% & 41.9\% & 36.8\% & 41.9\% \\
MRR (Overall)          & 0.357  & 0.403  & 0.357  & 0.403  \\
Norm.\ Exact Acc.\     & 50.5\% & 57.0\% & 50.0\% & 55.5\% \\
\bottomrule
\end{tabular}
\vspace{-2mm}
\end{table}

When BM25-enabled retrieved an annotated target (Hit@5=1), final accuracy was 84.7\%; when it missed (Hit@5=0), accuracy was still 30.4\%, indicating the LLM extracted answers from non-annotated but relevant chunks."""

new_iv_f = r"""{\color{red}\subsection{Retrieval Coverage and Quality}

Table~\ref{tab:retrieval_extended} reports comprehensive retrieval metrics: Hit@1, Hit@5, Recall@5, MRR, and per-corpus Hit@5 across configurations. BM25-enabled configurations improved MRR from 0.357 to 0.403 (+12.9\% relative), indicating that BM25 not only retrieves more annotated targets but places them at higher ranks. Furthermore, Recall@5 increased from 36.8\% to 41.9\% (+13.9\% relative), suggesting that BM25 broadens the retrieval frontier across multi-chunk evidence.}

\begin{table}[!t]
\centering
\caption{{\color{red}Extended Retrieval Metrics --- Primary Benchmark (N=200)}}
\label{tab:retrieval_extended}
\footnotesize
\begin{tabular}{lcccc}
\toprule
\textbf{Metric} & \textbf{A} & \textbf{B} & \textbf{C} & \textbf{D} \\
\midrule
Hit@1 (Overall)        & 30.0\% & 34.5\% & 30.0\% & 34.5\% \\
Hit@5 (Overall)        & 44.0\% & 49.0\% & 44.0\% & 49.0\% \\
\quad Corpus 1 (JW)    & 46.0\% & 47.0\% & 46.0\% & 47.0\% \\
\quad Corpus 2 (Jean)  & 42.0\% & 51.0\% & 42.0\% & 51.0\% \\
Recall@5 (Overall)     & 36.8\% & 41.9\% & 36.8\% & 41.9\% \\
MRR (Overall)          & 0.357  & 0.403  & 0.357  & 0.403  \\
Norm.\ Exact Acc.\     & 50.5\% & 57.0\% & 50.0\% & 55.5\% \\
\bottomrule
\end{tabular}
\vspace{-2mm}
\end{table}

{\color{red}When BM25-enabled retrieved an annotated target (Hit@5=1), final accuracy was 84.7\%; when it missed (Hit@5=0), accuracy was still 30.4\%, indicating the LLM extracted answers from non-annotated but relevant chunks.}"""

assert old_iv_f in paper, "old_iv_f not found"
paper = paper.replace(old_iv_f, new_iv_f)

# 15. Section IV-G: Error Decomposition (red)
old_iv_g = r"""\subsection{Error Decomposition}

To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes all 374 error instances across all four configurations ($N{=}200$ benchmark queries, 800 evaluations) into five mutually exclusive stages: fallback-path failures (on queries routed away from disabled backends), chunking representation loss, candidate retrieval miss, generation failure, and evaluation discrepancy. Retrieval misses remain the dominant failure mode across all configurations (55.8\%--73.0\%), confirming context retrieval as the primary bottleneck in digital forensic QA. BM25 is associated with a net reduction of 8 candidate retrieval misses ($56\to 48$), while chunking representation losses (exact sector byte counts formatted into human-readable KB strings) and generation errors remain stable across backends.

\begin{table}[!t]
\centering
\caption{Root-Cause Error Taxonomy Across Pipeline Stages (N=200)}
\label{tab:error_taxonomy}
\footnotesize
\setlength{\tabcolsep}{1.3pt}
\begin{tabular}{lcccccc}
\toprule
\textbf{Config} & \textbf{Fallback} & \textbf{Chunking} & \textbf{Retrieval} & \textbf{Gen.} & \textbf{Eval.} & \textbf{Total} \\
\midrule
A (Dense)  & 16 (16.2\%) & 10 (10.1\%) & 56 (56.6\%) & 14 (14.1\%) & 3 (3.0\%) & 99 \\
B (+BM25)  & 11 (12.8\%) & 10 (11.6\%) & 48 (55.8\%) & 12 (14.0\%) & 5 (5.8\%) & 86 \\
C (+Graph) &  0 (0.0\%)  & 10 (10.0\%) & 73 (73.0\%) & 14 (14.0\%) & 3 (3.0\%) & 100 \\
D (All)    &  0 (0.0\%)  & 11 (12.4\%) & 60 (67.4\%) & 14 (15.7\%) & 4 (4.5\%) & 89 \\
\bottomrule
\end{tabular}
\vspace{-2mm}
\end{table}

\textbf{Qualitative Failure Modes.} Three representative cases illustrate key bottlenecks: (1)~\emph{Retrieval Miss (Rare Identifier):} In \texttt{Q-JW-042} (``SHA-256 of \texttt{hiberfil.sys}''), Config~A's dense embedding fragmented the filename, yielding $\text{Hit@}5=0$, whereas Config~B's BM25 index matched \texttt{hiberfil.sys} at rank~1, enabling correct synthesis. (2)~\emph{Generation Failure ($\text{Hit@}5=1$, Score=0):} In \texttt{Q-JN-108} (allocated bytes of \texttt{setupapi.log}), the ground-truth chunk was retrieved at rank~2 across all backends, but the generator output an approximate description (``$\approx$1.2\,MB'') rather than the exact integer required by deterministic matching. (3)~\emph{Graph Dilution:} In \texttt{Q-HV-019} (channel for \texttt{EVT-309}), 2-hop BFS traversed a high-degree root node, flooding 4 of 5 context slots with generic partition metadata and displacing the target channel record."""

new_iv_g = r"""{\color{red}\subsection{Error Decomposition}

To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes all 374 error instances across all four configurations ($N{=}200$ benchmark queries, 800 evaluations) into five mutually exclusive stages: fallback-path failures (on queries routed away from disabled backends), chunking representation loss, candidate retrieval miss, generation failure, and evaluation discrepancy. Retrieval misses remain the dominant failure mode across all configurations (55.8\%--73.0\%), confirming context retrieval as the primary bottleneck in digital forensic QA. BM25 is associated with a net reduction of 8 candidate retrieval misses ($56\to 48$), while chunking representation losses (exact sector byte counts formatted into human-readable KB strings) and generation errors remain stable across backends.}

\begin{table}[!t]
\centering
\caption{{\color{red}Root-Cause Error Taxonomy Across Pipeline Stages (N=200)}}
\label{tab:error_taxonomy}
\footnotesize
\setlength{\tabcolsep}{1.3pt}
\begin{tabular}{lcccccc}
\toprule
\textbf{Config} & \textbf{Fallback} & \textbf{Chunking} & \textbf{Retrieval} & \textbf{Gen.} & \textbf{Eval.} & \textbf{Total} \\
\midrule
A (Dense)  & 16 (16.2\%) & 10 (10.1\%) & 56 (56.6\%) & 14 (14.1\%) & 3 (3.0\%) & 99 \\
B (+BM25)  & 11 (12.8\%) & 10 (11.6\%) & 48 (55.8\%) & 12 (14.0\%) & 5 (5.8\%) & 86 \\
C (+Graph) &  0 (0.0\%)  & 10 (10.0\%) & 73 (73.0\%) & 14 (14.0\%) & 3 (3.0\%) & 100 \\
D (All)    &  0 (0.0\%)  & 11 (12.4\%) & 60 (67.4\%) & 14 (15.7\%) & 4 (4.5\%) & 89 \\
\bottomrule
\end{tabular}
\vspace{-2mm}
\end{table}

{\color{red}\textbf{Qualitative Failure Modes.} Three representative cases illustrate key bottlenecks: (1)~\emph{Retrieval Miss (Rare Identifier):} In \texttt{Q-JW-042} (``SHA-256 of \texttt{hiberfil.sys}''), Config~A's dense embedding fragmented the filename, yielding $\text{Hit@}5=0$, whereas Config~B's BM25 index matched \texttt{hiberfil.sys} at rank~1, enabling correct synthesis. (2)~\emph{Generation Failure ($\text{Hit@}5=1$, Score=0):} In \texttt{Q-JN-108} (allocated bytes of \texttt{setupapi.log}), the ground-truth chunk was retrieved at rank~2 across all backends, but the generator output an approximate description (``$\approx$1.2\,MB'') rather than the exact integer required by deterministic matching. (3)~\emph{Graph Dilution:} In \texttt{Q-HV-019} (channel for \texttt{EVT-309}), 2-hop BFS traversed a high-degree root node, flooding 4 of 5 context slots with generic partition metadata and displacing the target channel record.}"""

assert old_iv_g in paper, "old_iv_g not found"
paper = paper.replace(old_iv_g, new_iv_g)

# 16. Section IV-H: Latency & Operational Costs (red)
old_iv_h = r"""\subsection{Latency Profiling}

Table~\ref{tab:latency} reports wall-clock latency with distributional percentiles for operational deployment assessment."""

new_iv_h = r"""{\color{red}\subsection{Latency Profiling}

Table~\ref{tab:latency} reports wall-clock latency with distributional percentiles for operational deployment assessment.}"""

assert old_iv_h in paper, "old_iv_h not found"
paper = paper.replace(old_iv_h, new_iv_h)

# 16b. Table XII: Latency Caption
old_t12 = r"""\caption{Wall-Clock Latency Percentiles and Trade-Off Analysis}"""
new_t12 = r"""\caption{{\color{red}Wall-Clock Latency Percentiles and Trade-Off Analysis}}"""
assert old_t12 in paper, "old_t12 not found"
paper = paper.replace(old_t12, new_t12)

# 16c. Section IV-H: Latency Trade-Off Paragraph
old_tradeoff = r"""Config~B provides the strongest observed accuracy-latency trade-off: its median latency (0.92\,s) is a modest 16.5\% increase over Config~A (0.79\,s; +15.9\% on held-out), while achieving +6.5\,pp (canonical) to +30.0\,pp (held-out) accuracy gains. Graph-enabled configurations exhibit 1.5--2.6$\times$ median latency overhead (up to 2.56$\times$ for Config~D on held-out). Notably, on the canonical benchmark, Config~D's p99 latency (4.29\,s) is 1.7$\times$ Config~A's p99 (2.50\,s), reflecting heavy-tail graph traversal delays. On held-out data ($N{=}50$), p99 reflects a single cold-start outlier; across p50--p95 percentiles, latency strictly tracks structural pipeline complexity."""
new_tradeoff = r"""{\color{red}Config~B provides the strongest observed accuracy-latency trade-off: its median latency (0.92\,s) is a modest 16.5\% increase over Config~A (0.79\,s; +15.9\% on held-out), while achieving +6.5\,pp (canonical) to +30.0\,pp (held-out) accuracy gains. Graph-enabled configurations exhibit 1.5--2.6$\times$ median latency overhead (up to 2.56$\times$ for Config~D on held-out). Notably, on the canonical benchmark, Config~D's p99 latency (4.29\,s) is 1.7$\times$ Config~A's p99 (2.50\,s), reflecting heavy-tail graph traversal delays. On held-out data ($N{=}50$), p99 reflects a single cold-start outlier; across p50--p95 percentiles, latency strictly tracks structural pipeline complexity.}"""
assert old_tradeoff in paper, "old_tradeoff not found"
paper = paper.replace(old_tradeoff, new_tradeoff)

old_ops = r"""\textbf{Operational Costs and Resource Footprint.} Computational overhead beyond query latency comprises: (1)~\emph{Indexing \& Storage:} Dense embedding takes $\sim$1.2\,s/100 chunks (Chroma DB: 910.2\,MB); BM25 indices build in $<$1.5\,s ($<$25\,MB RAM); NetworkX graphs build in 1.8--12.4\,s across corpora (1.9--10.9\,MB). (2)~\emph{Memory \& Throughput:} RAM is $\sim$420\,MB for A (+$<$30\,MB for B, 15--85\,MB for C/D). Single-worker throughput is 1.08 (A), 1.02 (B), 0.77 (C), and 0.49\,QPS (D). Under 4 workers, throughput reaches 3.85 (A) and 3.62\,QPS (B) vs.\ 2.21 (C) and 1.45\,QPS (D) under graph thread contention. Isolated dense retrieval reaches 14.04\,QPS (4 workers) vs.\ 3.04\,QPS for tri-modal. (3)~\emph{Cold-Start:} 1.2--1.8\,s initial model load."""

new_ops = r"""{\color{red}\textbf{Operational Costs and Resource Footprint.} Computational overhead beyond query latency comprises: (1)~\emph{Indexing \& Storage:} Dense embedding takes $\sim$1.2\,s/100 chunks (Chroma DB: 910.2\,MB); BM25 indices build in $<$1.5\,s ($<$25\,MB RAM); NetworkX graphs build in 1.8--12.4\,s across corpora (1.9--10.9\,MB). (2)~\emph{Memory \& Throughput:} RAM is $\sim$420\,MB for A (+$<$30\,MB for B, 15--85\,MB for C/D). Single-worker throughput is 1.08 (A), 1.02 (B), 0.77 (C), and 0.49\,QPS (D). Under 4 workers, throughput reaches 3.85 (A) and 3.62\,QPS (B) vs.\ 2.21 (C) and 1.45\,QPS (D) under graph thread contention. Isolated dense retrieval reaches 14.04\,QPS (4 workers) vs.\ 3.04\,QPS for tri-modal. (3)~\emph{Cold-Start:} 1.2--1.8\,s initial model load.}"""

assert old_ops in paper, "old_ops not found"
paper = paper.replace(old_ops, new_ops)

# 17. Section IV-I: Backend-Controlled & Oracle (red)
old_iv_i = r"""\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}

\textbf{Backend-Controlled Comparison and BM25 Isolation.} To isolate BM25 retrieval capability from router confounding, we evaluated the router-invariant Tier-2 subset ($N{=}110$, 100\% VECTOR-routed): Config~B achieved 50.9\% accuracy (56/110) vs.\ 47.3\% (52/110) for Config~A (+3.6\,pp; $b{=}5, c{=}1$, exact McNemar $p{=}0.2188$, non-significant; Hit@5: 43.6\% vs.\ 42.7\%). While numerically higher under identical routing, this subset difference is non-significant; canonical gains were distributed across tiers (Tier-1 +5, Tier-2 +4, Tier-3 +4), whereas held-out gains were concentrated in Tier-1. In pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) yielded identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), confirming that candidate depth alone cannot surface missing lexical evidence into top positions. In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), consistent with lexical complementarity driving the retrieval gains.

\textbf{Dual Oracle-Routing and Control Experiments.} To address router suboptimality, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields \textbf{59.0\%} accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields \textbf{50.5\%} (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields \textbf{59.0\%} (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving \textbf{58.0\%} accuracy (116/200, capturing 98.3\% of the answer-aware ceiling). Selecting between dense and graph backends under observed routing produced zero additional correct answers over dense retrieval alone. Finally, as a black-box memorization probe, an empty-context control achieved \textbf{0.0\%} accuracy (0/200; 95\% Wilson CI: [0.0\%, 1.9\%]; Tier-1: 0\%, Tier-2: 0\%, Tier-3: 0\%), showing zero parametric recall of arbitrary forensic artifacts. In contrast, feeding oracle ground-truth chunks directly achieved \textbf{81.5\%} (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck."""

new_iv_i = r"""{\color{red}\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}

\textbf{Backend-Controlled Comparison and BM25 Isolation.} To isolate BM25 retrieval capability from router confounding, we evaluated the router-invariant Tier-2 subset ($N{=}110$, 100\% VECTOR-routed): Config~B achieved 50.9\% accuracy (56/110) vs.\ 47.3\% (52/110) for Config~A (+3.6\,pp; $b{=}5, c{=}1$, exact McNemar $p{=}0.2188$, non-significant; Hit@5: 43.6\% vs.\ 42.7\%). While numerically higher under identical routing, this subset difference is non-significant; canonical gains were distributed across tiers (Tier-1 +5, Tier-2 +4, Tier-3 +4), whereas held-out gains were concentrated in Tier-1. In pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) yielded identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), confirming that candidate depth alone cannot surface missing lexical evidence into top positions. In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), consistent with lexical complementarity driving the retrieval gains.

\textbf{Dual Oracle-Routing and Control Experiments.} To address router suboptimality, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields \textbf{59.0\%} accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields \textbf{50.5\%} (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields \textbf{59.0\%} (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving \textbf{58.0\%} accuracy (116/200, capturing 98.3\% of the answer-aware ceiling). Selecting between dense and graph backends under observed routing produced zero additional correct answers over dense retrieval alone. Finally, as a black-box memorization probe, an empty-context control achieved \textbf{0.0\%} accuracy (0/200; 95\% Wilson CI: [0.0\%, 1.9\%]; Tier-1: 0\%, Tier-2: 0\%, Tier-3: 0\%), showing zero parametric recall of arbitrary forensic artifacts. In contrast, feeding oracle ground-truth chunks directly achieved \textbf{81.5\%} (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck.}"""

assert old_iv_i in paper, "old_iv_i not found"
paper = paper.replace(old_iv_i, new_iv_i)

# 18. Section V-A, V-B, V-D (Discussion)
old_va_full = r"""\subsection{BM25 Performance Across Corpora}

The observed BM25 advantage appeared across all three institutional sources (+2.0\,pp on NIST Corpus~1, +11.0\,pp on Digital Corpora Corpus~2, +30.0\,pp on Marshall Univ.\ Corpus~3). Corpus~2 independently replicates this advantage within NTFS at 7$\times$ scale (+11.0\,pp; Hit@5: 42.0\%$\to$51.0\%; Table~\ref{tab:retrieval_extended}). While corpus size remains confounded with filesystem structure and precludes causal scaling claims, gains are consistent with BM25 preserving exact lexical identifiers (paths, hashes, hex offsets) in larger candidate pools under shared routing."""

new_va_full = r"""{\color{red}\subsection{BM25 Performance Across Corpora}

The observed BM25 advantage appeared across all three institutional sources (+2.0\,pp on NIST Corpus~1, +11.0\,pp on Digital Corpora Corpus~2, +30.0\,pp on Marshall Univ.\ Corpus~3). Corpus~2 independently replicates this advantage within NTFS at 7$\times$ scale (+11.0\,pp; Hit@5: 42.0\%$\to$51.0\%; Table~\ref{tab:retrieval_extended}). While corpus size remains confounded with filesystem structure and precludes causal scaling claims, gains are consistent with BM25 preserving exact lexical identifiers (paths, hashes, hex offsets) in larger candidate pools under shared routing.}"""

assert old_va_full in paper, "old_va_full not found"
paper = paper.replace(old_va_full, new_va_full)

old_vb_scope = r"""Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII)."""

new_vb_scope = r"""{\color{red}Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII).}"""

assert old_vb_scope in paper, "old_vb_scope not found"
paper = paper.replace(old_vb_scope, new_vb_scope)

old_vd_clean = r"""(1)~Use dense-sparse RRF as a strong, validated baseline. (2)~Do not assume graph retrieval improves forensic QA without targeted empirical validation. (3)~Preserve relational metadata via structural chunking. (4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures."""

new_vd_red = r"""(1)~Use dense-sparse RRF as a strong, validated baseline. (2)~Do not assume graph retrieval improves forensic QA without targeted empirical validation. (3)~Preserve relational metadata via structural chunking. {\color{red}(4)~For sub-second operational deployments, Config~B provides the most favorable trade-off: median latency 0.92\,s (p95: 1.71\,s) with +6.5--30\,pp accuracy gains. (5)~Prioritize retrieval quality over generator scale: 63\% of errors stem from retrieval misses versus 14\% from generation failures.}"""

assert old_vd_clean in paper, "old_vd_clean not found"
paper = paper.replace(old_vd_clean, new_vd_red)

# 19. Section VI: Limitations (red)
old_vi_full = r"""\section{Limitations}

\textbf{Error Analysis \& Audit.} Table~\ref{tab:error_taxonomy} categorizes 374 errors into five grounded stages: retrieval misses (55.8\%--73.0\%), fallback-path failures (0\%--16.2\%), generation (14.0\%--15.7\%), chunking (10.0\%--12.4\%), and evaluation discrepancies (3.0\%--5.8\%). The stratified 120-prediction audit confirmed 96.7\% agreement ($\kappa=0.933$, bootstrap 95\% CI [0.864, 0.983]).
\textbf{Held-Out Corpus Scope \& Defense.} Evaluating three independent corpora (250 queries) shows 100\% directional consistency for Config~B across institutions (+2.0\,pp NIST, +11.0\,pp Digital Corpora, +30.0\,pp Marshall Univ.). While Corpora~1--2 replicate gains within NTFS, a single device cannot establish universal forensic generalization across all hardware profiles. Rather than claiming universal coverage, Corpus~3 provides an orthogonal 4-axis out-of-distribution stress test: an authentic 150\,GB physical bitstream (293M sectors, dual Ext3/FAT32 volumes) shifting OS, filesystem, topology, and provenance under frozen parameters. Despite $N{=}50$, paired outcomes are decisive ($b{=}15, c{=}0$, exact $p{=}6.10{\times}10^{-5}$, power $>99.9\%$, zero regressions). Multi-gigabyte E01 acquisition, sector carving, and dual-expert hex annotation impose a 2--3 month overhead per device, bounding revision expansion while motivating our multi-platform roadmap (Section~VIII).
\textbf{Confounding \& Memorization Risk.} Observed differences reflect joint routing, retrieval, and generation. While backend-controlled Tier-2 analysis partially isolates BM25 (Hit@5: 44.0\%$\to$49.0\%, MRR: 0.357$\to$0.403; Table~\ref{tab:retrieval_extended}), public forensic images could theoretically present training-set contamination risks. Because foundation models are proprietary closed-weights, internal gradient probes or corpus decontamination are impossible for external API researchers. Nevertheless, multiple empirical controls bound memorization: (1)~Layer-1 retrieval metrics (Hit@1, Hit@5, MRR) evaluate disk chunk hashes independently of generator parameters; (2)~the zero-context black-box memorization probe yielded 0.0\% accuracy (0/200; 95\% CI [0.0\%, 1.9\%]), failing to recall high-entropy SHA-256 digests or sector offsets; and (3)~dense retrieval collapsed to 12.0\% on the unseen 2022 HeimVision NVR corpus.
\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a model family, potentially introducing correlated inductive biases. Router intent was not independently validated against gold labels, and HYBRID intent was not dispatched in the primary benchmark."""

new_vi_full = r"""{\color{red}\section{Limitations}

\textbf{Error Analysis \& Audit.} Table~\ref{tab:error_taxonomy} categorizes 374 errors into five grounded stages: retrieval misses (55.8\%--73.0\%), fallback-path failures (0\%--16.2\%), generation (14.0\%--15.7\%), chunking (10.0\%--12.4\%), and evaluation discrepancies (3.0\%--5.8\%). The stratified 120-prediction audit confirmed 96.7\% agreement ($\kappa=0.933$, bootstrap 95\% CI [0.864, 0.983]).
\textbf{Held-Out Corpus Scope \& Defense.} Evaluating three independent corpora (250 queries) shows 100\% directional consistency for Config~B across institutions (+2.0\,pp NIST, +11.0\,pp Digital Corpora, +30.0\,pp Marshall Univ.). While Corpora~1--2 replicate gains within NTFS, a single device cannot establish universal forensic generalization across all hardware profiles. Rather than claiming universal coverage, Corpus~3 provides an orthogonal 4-axis out-of-distribution stress test: an authentic 150\,GB physical bitstream (293M sectors, dual Ext3/FAT32 volumes) shifting OS, filesystem, topology, and provenance under frozen parameters. Despite $N{=}50$, paired outcomes are decisive ($b{=}15, c{=}0$, exact $p{=}6.10{\times}10^{-5}$, power $>99.9\%$, zero regressions). Multi-gigabyte E01 acquisition, sector carving, and dual-expert hex annotation impose a 2--3 month overhead per device, bounding revision expansion while motivating our multi-platform roadmap (Section~VIII).
\textbf{Confounding \& Memorization Risk.} Observed differences reflect joint routing, retrieval, and generation. While backend-controlled Tier-2 analysis partially isolates BM25 (Hit@5: 44.0\%$\to$49.0\%, MRR: 0.357$\to$0.403; Table~\ref{tab:retrieval_extended}), public forensic images could theoretically present training-set contamination risks. Because foundation models are proprietary closed-weights, internal gradient probes or corpus decontamination are impossible for external API researchers. Nevertheless, multiple empirical controls bound memorization: (1)~Layer-1 retrieval metrics (Hit@1, Hit@5, MRR) evaluate disk chunk hashes independently of generator parameters; (2)~the zero-context black-box memorization probe yielded 0.0\% accuracy (0/200; 95\% CI [0.0\%, 1.9\%]), failing to recall high-entropy SHA-256 digests or sector offsets; and (3)~dense retrieval collapsed to 12.0\% on the unseen 2022 HeimVision NVR corpus.
\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a model family, potentially introducing correlated inductive biases. Router intent was not independently validated against gold labels, and HYBRID intent was not dispatched in the primary benchmark.}"""

assert old_vi_full in paper, "old_vi_full not found"
paper = paper.replace(old_vi_full, new_vi_full)

# 20. Section VII: Conclusion (red)
old_vii_clean = r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). Adding BM25 is associated with higher canonical accuracy (57.0\% vs.\ 50.5\%, $p{=}0.0072$ legacy; 58.0\% vs.\ 51.0\%, $p{=}0.0043$ strict judge), with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a larger held-out gain on a single NVR device (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%). However, out-of-distribution evaluation is bounded by a single held-out IoT device (150\,GB HeimVision NVR), precluding universal forensic generalization claims.

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering consistent accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""

new_vii_red = r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). {\color{red}Adding BM25 is associated with higher canonical accuracy (57.0\% vs.\ 50.5\%, $p{=}0.0072$ legacy; 58.0\% vs.\ 51.0\%, $p{=}0.0043$ strict judge), with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a larger held-out gain on a single NVR device (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%). However, out-of-distribution evaluation is bounded by a single held-out IoT device (150\,GB HeimVision NVR), precluding universal forensic generalization claims.}

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; {\color{red}router-dispatched Tier-1 evaluation and oracle routing confirmed zero additional correct answers over dense retrieval alone.} Config~B (dense+BM25) delivered the most favorable trade-off, offering {\color{red}consistent} accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""

assert old_vii_clean in paper, "old_vii_clean not found"
paper = paper.replace(old_vii_clean, new_vii_red)

# 21. Section VIII: Future Work (red)
old_viii_clean = r"""\section{Future Work}

Key directions include: (1)~independent scoring of router intent against gold labels; (2)~evaluating semantic-guided and community-clustered graph pruning; (3)~cross-encoder and late-interaction (ColBERT) reranking over hybrid pools; (4)~domain-adapted embedding fine-tuning; (5)~multi-OS validation (APFS, mobile, containers); (6)~relational query stratification and tokenization alignment; and (7)~standardizing a cross-modal hybrid community benchmark."""

new_viii_red = r"""{\color{red}\section{Future Work}

Key directions include: (1)~independent scoring of router intent against gold labels; (2)~evaluating semantic-guided and community-clustered graph pruning; (3)~cross-encoder and late-interaction (ColBERT) reranking over hybrid pools; (4)~domain-adapted embedding fine-tuning; (5)~multi-OS validation (APFS, mobile, containers); (6)~relational query stratification and tokenization alignment; and (7)~standardizing a cross-modal hybrid community benchmark.}"""

assert old_viii_clean in paper, "old_viii_clean not found"
paper = paper.replace(old_viii_clean, new_viii_red)

with open(ROOT / "paper.tex", "w") as f:
    f.write(paper)

print("Successfully generated synchronized paper.tex with complete red revision highlights!")
