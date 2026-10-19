#!/usr/bin/env python3
"""
update_sync_script.py - Update sync_paper_red.py to match latest paper_clean.tex
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

with open(ROOT / "scripts/evaluation/sync_paper_red.py") as f:
    text = f.read()

# 1. Update old_iiid_clean and new_iiid_red
old_iiid_block = r'''# 6. Section III-D: RRF fusion prose
old_iiid_clean = r"""When BM25 is enabled alongside dense retrieval, the system executes dual-channel candidate retrieval followed by Reciprocal Rank Fusion (RRF~\cite{cormack2009rrf}). Given query $q$, dense candidate generation computes query embedding $\mathbf{e}_q = \text{Embed}(q) \in \mathbb{R}^{384}$ to retrieve top-20 candidates $C_{\text{dense}} = \{d_1, \dots, d_{20}\}$ via cosine similarity. In parallel, sparse candidate generation matches query tokens against the Okapi BM25 index ($k_1=1.5, b=0.75$) to retrieve 20 sparse candidates $C_{\text{sparse}} = \{s_1, \dots, s_{20}\}$. For every document $d \in C_{\text{dense}} \cup C_{\text{sparse}}$, its fused rank score is computed via Eq.~(\ref{eq:rrf}):
\begin{equation}
\text{RRF}(d) = \sum_{r \in \{\text{dense}, \text{sparse}\}} \frac{\mathbb{I}(d \in C_r)}{k + \text{rank}_r(d)}
\label{eq:rrf}
\end{equation}
where $k{=}60$, $\text{rank}_r(d) \in \{1, \dots, 20\}$ denotes the 1-based ordinal rank of document $d$ in candidate list $C_r$, and $\mathbb{I}(\cdot)$ is the indicator function. Documents in only one candidate list receive zero contribution from the missing modality. The candidate pool is sorted by descending $\text{RRF}(d)$, and the top-5 deduplicated chunks are assembled into context. Sentence-level context compression prunes peripheral boilerplate headers while preserving exact artifact tokens. As evaluated in Table~\ref{tab:retrieval_extended}, post-compression context chunks achieve Hit@5 of 44.0\% (Dense) and 49.0\% (Dense+BM25), while raw pre-compression pools achieve 58.0\% (Dense-20) and 65.0\% (Dense+BM25 RRF)."""

new_iiid_red = r"""{\color{red}When BM25 is enabled alongside dense retrieval, the system executes dual-channel candidate retrieval followed by Reciprocal Rank Fusion (RRF~\cite{cormack2009rrf}). Given query $q$, dense candidate generation computes query embedding $\mathbf{e}_q = \text{Embed}(q) \in \mathbb{R}^{384}$ to retrieve top-20 candidates $C_{\text{dense}} = \{d_1, \dots, d_{20}\}$ via cosine similarity. In parallel, sparse candidate generation matches query tokens against the Okapi BM25 index ($k_1=1.5, b=0.75$) to retrieve 20 sparse candidates $C_{\text{sparse}} = \{s_1, \dots, s_{20}\}$. For every document $d \in C_{\text{dense}} \cup C_{\text{sparse}}$, its fused rank score is computed via Eq.~(\ref{eq:rrf}):}
\begin{equation}
\text{RRF}(d) = \sum_{r \in \{\text{dense}, \text{sparse}\}} \frac{\mathbb{I}(d \in C_r)}{k + \text{rank}_r(d)}
\label{eq:rrf}
\end{equation}
{\color{red}where $k{=}60$, $\text{rank}_r(d) \in \{1, \dots, 20\}$ denotes the 1-based ordinal rank of document $d$ in candidate list $C_r$, and $\mathbb{I}(\cdot)$ is the indicator function. Documents in only one candidate list receive zero contribution from the missing modality. The candidate pool is sorted by descending $\text{RRF}(d)$, and the top-5 deduplicated chunks are assembled into context. Sentence-level context compression prunes peripheral boilerplate headers while preserving exact artifact tokens. As evaluated in Table~\ref{tab:retrieval_extended}, post-compression context chunks achieve Hit@5 of 44.0\% (Dense) and 49.0\% (Dense+BM25), while raw pre-compression pools achieve 58.0\% (Dense-20) and 65.0\% (Dense+BM25 RRF).}"""

assert old_iiid_clean in paper, "old_iiid_clean not found"
paper = paper.replace(old_iiid_clean, new_iiid_red)'''

new_iiid_block = r'''# 6. Section III-D: RRF fusion prose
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
paper = paper.replace(old_iiid_clean, new_iiid_red)'''

assert old_iiid_block in text, "old_iiid_block not found"
text = text.replace(old_iiid_block, new_iiid_block)

# 2. Update old_iiif_clean
old_iiif_block = r'''# 7. Section III-F: HYBRID Routing
old_iiif_clean = r"""\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we conducted an exploratory evaluation on 24 synthesized cross-modal queries requiring joint relational and lexical evidence (e.g., correlating encrypted containers with user accounts). Executing the HYBRID retrieval path (fusing two-hop graph neighbor attributes with dense-sparse vector chunks via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), though with overlapping confidence intervals. Scored via deterministic matching rules along forced execution paths, this $N{=}24$ exploratory test indicates that the HYBRID architecture provides complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory statistical family (Section~III-J) and benchmark comparisons characterize backend availability under the observed routing policy."""

new_iiif_red = r"""{\color{red}\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we conducted an exploratory evaluation on 24 synthesized cross-modal queries requiring joint relational and lexical evidence (e.g., correlating encrypted containers with user accounts). Executing the HYBRID retrieval path (fusing two-hop graph neighbor attributes with dense-sparse vector chunks via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), though with overlapping confidence intervals. Scored via deterministic matching rules along forced execution paths, this $N{=}24$ exploratory test indicates that the HYBRID architecture provides complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory statistical family (Section~III-J) and benchmark comparisons characterize backend availability under the observed routing policy.}"""

assert old_iiif_clean in paper, "old_iiif_clean not found"
paper = paper.replace(old_iiif_clean, new_iiif_red)'''

new_iiif_block = r'''# 7. Section III-F: HYBRID Routing
old_iiif_clean = r"""\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J)."""

new_iiif_red = r"""{\color{red}\textbf{HYBRID Routing Analysis \& Targeted Evaluation.} Forensic triage queries naturally bifurcate: aggregate questions (``How many files/users?'') map to GRAPH, while artifact lookups (``What is the hash/path of file~X?'') map to VECTOR. Because standard benchmark queries rarely demand simultaneous relational traversal and lexical lookup, the router dispatched zero queries to HYBRID in the primary 250-query benchmark. To evaluate HYBRID capability independent of router dispatch, we evaluated 24 synthesized cross-modal queries manually constructed from Corpus~1 and Corpus~2 disk images, each requiring joint relational linkage and lexical lookup (e.g., correlating user accounts with encrypted container file hashes). Bypassing the router to force execution paths within Config~D's retrieval pipeline, the HYBRID path (fusing 2-hop graph neighbor metadata with dense+BM25 candidates via RRF) achieved \textbf{62.5\%} accuracy (15/24, 95\% Wilson CI [42.7, 78.8]), numerically higher than forced VECTOR-only (41.7\%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5\%, 9/24, [21.2, 57.3]), with overlapping confidence intervals. Scored via deterministic rules along forced execution paths, this exploratory test suggests that the HYBRID architecture may provide complementary benefit when queries demand cross-modal joins, though it is not part of the pre-specified confirmatory family (Section~III-J).}"""

assert old_iiif_clean in paper, "old_iiif_clean not found"
paper = paper.replace(old_iiif_clean, new_iiif_red)'''

assert old_iiif_block in text, "old_iiif_block not found"
text = text.replace(old_iiif_block, new_iiif_block)

# 3. Update old_audit
old_audit_block = r'''old_audit = r"""\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by two forensic annotators with configuration identities blinded, resolving discrepancies by consensus. The comparison against the independent strict automated judge (gpt-4o-mini; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), strengthening the baseline strict-judge agreement (95.0\%, $\kappa = 0.886$)."""
new_audit = r"""{\color{red}\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by two forensic annotators with configuration identities blinded, resolving discrepancies by consensus. The comparison against the independent strict automated judge (gpt-4o-mini; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), strengthening the baseline strict-judge agreement (95.0\%, $\kappa = 0.886$).}"""'''

new_audit_block = r'''old_audit = r"""\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by a forensic domain expert with configuration identities blinded. Comparing audited outcomes against the automated benchmark pipeline (evaluating Tiers 1--2 [80 items] against deterministic matching rules, and Tier 3 [40 items] against the strict gpt-4o-mini judge; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), corroborating automated evaluation fidelity."""
new_audit = r"""{\color{red}\textbf{Expanded Human Audit.} To assess evaluator reliability, an expanded stratified sample of 120 predictions (40/tier, seed 42, balanced across all three disk-image corpora and all four configurations, averaging 10 predictions per tier-configuration stratum) was independently audited by a forensic domain expert with configuration identities blinded. Comparing audited outcomes against the automated benchmark pipeline (evaluating Tiers 1--2 [80 items] against deterministic matching rules, and Tier 3 [40 items] against the strict gpt-4o-mini judge; Table~\ref{tab:audit}) yielded 96.7\% observed agreement (116/120) and Cohen's $\kappa = 0.933$ (bootstrap 95\% CI: [0.864, 0.983]), corroborating automated evaluation fidelity.}"""'''

assert old_audit_block in text, "old_audit_block not found"
text = text.replace(old_audit_block, new_audit_block)

# 4. Update old_iv_c
old_iv_c_block = r'''# 13. Section IV-C: Statistical Significance Hierarchy
old_iv_c = r"""\textbf{1) Primary Analysis (Canonical Benchmark):} The primary evaluation on the 200-query benchmark yielded $b{=}17$ and $c{=}4$ discordant pairs favoring Config B, corresponding to $p{=}0.0072$.

\textbf{2) Robustness Analysis (Deterministic Subset):} Because Tier-3 evaluation relied on an LLM judge, we evaluated a deterministic Tier-1/Tier-2 subset ($N{=}150$) as a robustness check. Config~B maintained an advantage ($b{=}11$, $c{=}2$, unadjusted $p{=}0.0225$; Holm-adjusted $p{=}0.0900$ when evaluated within the secondary family).

\textbf{3) Evaluator-Sensitivity Analysis:} To address potential evaluator bias, the full $N{=}200$ benchmark was re-evaluated under the independent strict Tier-3 judge. The result strengthened ($b{=}18$, $c{=}4$, $p{=}0.0043$), while the Tier-3-only comparison remained non-significant ($p{=}0.1797$).

\textbf{4) Independent Validation (Held-out Corpus):} To verify performance beyond the canonical benchmark, we evaluated an independent held-out IoT corpus ($N{=}50$). Config B achieved 42.0\% versus 12.0\% for A (15 B-only successes, 0 A-only), yielding a Holm-adjusted $p{=}0.0004$."""

new_iv_c = r"""{\color{red}\textbf{1) Primary Analysis (Canonical Benchmark):}} The primary evaluation on the 200-query benchmark yielded $b{=}17$ and $c{=}4$ discordant pairs favoring Config B, corresponding to $p{=}0.0072$.

{\color{red}\textbf{2) Robustness Analysis (Deterministic Subset):}} Because Tier-3 evaluation relied on an LLM judge, we evaluated a deterministic Tier-1/Tier-2 subset ($N{=}150$) as a robustness check. Config~B maintained an advantage ($b{=}11$, $c{=}2$, unadjusted $p{=}0.0225$; Holm-adjusted $p{=}0.0900$ when evaluated within the secondary family).

{\color{red}\textbf{3) Evaluator-Sensitivity Analysis:}} To address potential evaluator bias, the full $N{=}200$ benchmark was re-evaluated under the independent strict Tier-3 judge. The result strengthened ($b{=}18$, $c{=}4$, $p{=}0.0043$), while the Tier-3-only comparison remained non-significant ($p{=}0.1797$).

{\color{red}\textbf{4) Independent Validation (Held-out Corpus):}} To verify performance beyond the canonical benchmark, we evaluated an independent held-out IoT corpus ($N{=}50$). Config B achieved 42.0\% versus 12.0\% for A (15 B-only successes, 0 A-only), yielding a Holm-adjusted $p{=}0.0004$."""'''

new_iv_c_block = r'''# 13. Section IV-C: Statistical Significance Hierarchy
old_iv_c = r"""\textbf{1) Primary Analysis (Canonical Benchmark):} The primary evaluation on the 200-query benchmark yielded 17 discordant pairs favoring Config~B and 4 favoring Config~A ($b{=}17, c{=}4$), corresponding to $p{=}0.0072$.

\textbf{2) Robustness Analysis (Deterministic Subset):} Because Tier-3 evaluation relied on an LLM judge, we evaluated a deterministic Tier-1/Tier-2 subset ($N{=}150$) as a robustness check. Config~B maintained an advantage ($b{=}11$, $c{=}2$, unadjusted $p{=}0.0225$; Holm-adjusted $p{=}0.0900$ when evaluated within the secondary family).

\textbf{3) Evaluator-Sensitivity Analysis:} To address potential evaluator bias, the full $N{=}200$ benchmark was re-evaluated under the independent strict Tier-3 judge. The result strengthened ($b{=}18$, $c{=}4$, $p{=}0.0043$), while the Tier-3-only comparison remained non-significant ($p{=}0.1797$).

\textbf{4) Independent Validation (Held-out Corpus):} To verify performance beyond the canonical benchmark, we evaluated an independent held-out IoT corpus ($N{=}50$). Config B achieved 42.0\% versus 12.0\% for A (15 B-only successes, 0 A-only), yielding a Holm-adjusted $p{=}0.0004$."""

new_iv_c = r"""{\color{red}\textbf{1) Primary Analysis (Canonical Benchmark):}} The primary evaluation on the 200-query benchmark yielded 17 discordant pairs favoring Config~B and 4 favoring Config~A ($b{=}17, c{=}4$), corresponding to $p{=}0.0072$.

{\color{red}\textbf{2) Robustness Analysis (Deterministic Subset):}} Because Tier-3 evaluation relied on an LLM judge, we evaluated a deterministic Tier-1/Tier-2 subset ($N{=}150$) as a robustness check. Config~B maintained an advantage ($b{=}11$, $c{=}2$, unadjusted $p{=}0.0225$; Holm-adjusted $p{=}0.0900$ when evaluated within the secondary family).

{\color{red}\textbf{3) Evaluator-Sensitivity Analysis:}} To address potential evaluator bias, the full $N{=}200$ benchmark was re-evaluated under the independent strict Tier-3 judge. The result strengthened ($b{=}18$, $c{=}4$, $p{=}0.0043$), while the Tier-3-only comparison remained non-significant ($p{=}0.1797$).

{\color{red}\textbf{4) Independent Validation (Held-out Corpus):}} To verify performance beyond the canonical benchmark, we evaluated an independent held-out IoT corpus ($N{=}50$). Config B achieved 42.0\% versus 12.0\% for A (15 B-only successes, 0 A-only), yielding a Holm-adjusted $p{=}0.0004$."""'''

assert old_iv_c_block in text, "old_iv_c_block not found"
text = text.replace(old_iv_c_block, new_iv_c_block)

# 5. Update old_iv_f (Table X)
old_iv_f_block = r'''old_iv_f = r"""\subsection{Retrieval Coverage and Quality}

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
Norm.\ Exact Acc.\     & 50.5\% & 57.0\% & 50.5\% & 55.5\% \\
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
Norm.\ Exact Acc.\     & 50.5\% & 57.0\% & 50.5\% & 55.5\% \\
\bottomrule
\end{tabular}
\vspace{-2mm}
\end{table}

{\color{red}When BM25-enabled retrieved an annotated target (Hit@5=1), final accuracy was 84.7\%; when it missed (Hit@5=0), accuracy was still 30.4\%, indicating the LLM extracted answers from non-annotated but relevant chunks.}"""'''

new_iv_f_block = r'''old_iv_f = r"""\subsection{Retrieval Coverage and Quality}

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

{\color{red}When BM25-enabled retrieved an annotated target (Hit@5=1), final accuracy was 84.7\%; when it missed (Hit@5=0), accuracy was still 30.4\%, indicating the LLM extracted answers from non-annotated but relevant chunks.}"""'''

assert old_iv_f_block in text, "old_iv_f_block not found"
text = text.replace(old_iv_f_block, new_iv_f_block)

# 6. Update old_iv_g (Table XI)
old_iv_g_block = r'''# 15. Section IV-G: Error Decomposition (red)
old_iv_g = r"""\subsection{Error Decomposition}

To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes all 374 error instances across all four configurations ($N{=}200$ benchmark queries, 800 evaluations) into five mutually exclusive stages: routing misdirection, chunking representation loss, candidate retrieval miss, generation failure, and evaluation discrepancy. Retrieval misses remain the dominant failure mode across all configurations (55.8\%--73.0\%), confirming context retrieval as the primary bottleneck in digital forensic QA. BM25 is associated with a net reduction of 8 candidate retrieval misses ($56\to 48$), while chunking representation losses (exact sector byte counts formatted into human-readable KB strings) and generation errors remain stable across backends.

\begin{table}[!t]
\centering
\caption{Root-Cause Error Taxonomy Across Pipeline Stages (N=200)}
\label{tab:error_taxonomy}
\footnotesize
\setlength{\tabcolsep}{1.3pt}
\begin{tabular}{lcccccc}
\toprule
\textbf{Config} & \textbf{Routing} & \textbf{Chunking} & \textbf{Retrieval} & \textbf{Gen.} & \textbf{Eval.} & \textbf{Total} \\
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

To isolate root causes of failure across the pipeline, Table~\ref{tab:error_taxonomy} categorizes all 374 error instances across all four configurations ($N{=}200$ benchmark queries, 800 evaluations) into five mutually exclusive stages: routing misdirection, chunking representation loss, candidate retrieval miss, generation failure, and evaluation discrepancy. Retrieval misses remain the dominant failure mode across all configurations (55.8\%--73.0\%), confirming context retrieval as the primary bottleneck in digital forensic QA. BM25 is associated with a net reduction of 8 candidate retrieval misses ($56\to 48$), while chunking representation losses (exact sector byte counts formatted into human-readable KB strings) and generation errors remain stable across backends.}

\begin{table}[!t]
\centering
\caption{{\color{red}Root-Cause Error Taxonomy Across Pipeline Stages (N=200)}}
\label{tab:error_taxonomy}
\footnotesize
\setlength{\tabcolsep}{1.3pt}
\begin{tabular}{lcccccc}
\toprule
\textbf{Config} & \textbf{Routing} & \textbf{Chunking} & \textbf{Retrieval} & \textbf{Gen.} & \textbf{Eval.} & \textbf{Total} \\
\midrule
A (Dense)  & 16 (16.2\%) & 10 (10.1\%) & 56 (56.6\%) & 14 (14.1\%) & 3 (3.0\%) & 99 \\
B (+BM25)  & 11 (12.8\%) & 10 (11.6\%) & 48 (55.8\%) & 12 (14.0\%) & 5 (5.8\%) & 86 \\
C (+Graph) &  0 (0.0\%)  & 10 (10.0\%) & 73 (73.0\%) & 14 (14.0\%) & 3 (3.0\%) & 100 \\
D (All)    &  0 (0.0\%)  & 11 (12.4\%) & 60 (67.4\%) & 14 (15.7\%) & 4 (4.5\%) & 89 \\
\bottomrule
\end{tabular}
\vspace{-2mm}
\end{table}

{\color{red}\textbf{Qualitative Failure Modes.} Three representative cases illustrate key bottlenecks: (1)~\emph{Retrieval Miss (Rare Identifier):} In \texttt{Q-JW-042} (``SHA-256 of \texttt{hiberfil.sys}''), Config~A's dense embedding fragmented the filename, yielding $\text{Hit@}5=0$, whereas Config~B's BM25 index matched \texttt{hiberfil.sys} at rank~1, enabling correct synthesis. (2)~\emph{Generation Failure ($\text{Hit@}5=1$, Score=0):} In \texttt{Q-JN-108} (allocated bytes of \texttt{setupapi.log}), the ground-truth chunk was retrieved at rank~2 across all backends, but the generator output an approximate description (``$\approx$1.2\,MB'') rather than the exact integer required by deterministic matching. (3)~\emph{Graph Dilution:} In \texttt{Q-HV-019} (channel for \texttt{EVT-309}), 2-hop BFS traversed a high-degree root node, flooding 4 of 5 context slots with generic partition metadata and displacing the target channel record.}"""'''

new_iv_g_block = r'''# 15. Section IV-G: Error Decomposition (red)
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

{\color{red}\textbf{Qualitative Failure Modes.} Three representative cases illustrate key bottlenecks: (1)~\emph{Retrieval Miss (Rare Identifier):} In \texttt{Q-JW-042} (``SHA-256 of \texttt{hiberfil.sys}''), Config~A's dense embedding fragmented the filename, yielding $\text{Hit@}5=0$, whereas Config~B's BM25 index matched \texttt{hiberfil.sys} at rank~1, enabling correct synthesis. (2)~\emph{Generation Failure ($\text{Hit@}5=1$, Score=0):} In \texttt{Q-JN-108} (allocated bytes of \texttt{setupapi.log}), the ground-truth chunk was retrieved at rank~2 across all backends, but the generator output an approximate description (``$\approx$1.2\,MB'') rather than the exact integer required by deterministic matching. (3)~\emph{Graph Dilution:} In \texttt{Q-HV-019} (channel for \texttt{EVT-309}), 2-hop BFS traversed a high-degree root node, flooding 4 of 5 context slots with generic partition metadata and displacing the target channel record.}"""'''

assert old_iv_g_block in text, "old_iv_g_block not found"
text = text.replace(old_iv_g_block, new_iv_g_block)

# 7. Update old_iv_i (Section IV-I)
old_iv_i_block = r'''# 17. Section IV-I: Backend-Controlled & Oracle (red)
old_iv_i = r"""\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}

\textbf{Backend-Controlled Comparison and BM25 Isolation.} To isolate BM25 retrieval capability from router confounding, we evaluated the router-invariant Tier-2 subset ($N{=}110$, 100\% VECTOR-routed): Config~B achieved 50.9\% accuracy (56/110) vs.\ 47.3\% (52/110) for Config~A (+3.6\,pp; $b{=}5, c{=}1$, exact McNemar $p{=}0.2188$, non-significant; Hit@5: 43.6\% vs.\ 42.7\%). While numerically higher under identical routing, this subset difference is non-significant, indicating headline gains concentrated in Tier-1 queries. Evaluating pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) produced identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), confirming that extending candidate depth without a complementary modality cannot introduce missing lexical evidence into top positions. In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), demonstrating that lexical complementarity drives the retrieval gains.

\textbf{Dual Oracle-Routing and Control Experiments.} To address router suboptimality, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields \textbf{59.0\%} accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields \textbf{50.5\%} (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields \textbf{59.0\%} (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving \textbf{58.0\%} accuracy (116/200, capturing 98.3\% of the answer-aware ceiling). Selecting between dense and graph backends under observed routing produced zero additional correct answers over dense retrieval alone. Finally, a no-context ablation achieved \textbf{0.0\%} accuracy (0/200; no parametric recall), whereas feeding oracle ground-truth chunks directly achieved \textbf{81.5\%} (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck."""

new_iv_i = r"""{\color{red}\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}

\textbf{Backend-Controlled Comparison and BM25 Isolation.} To isolate BM25 retrieval capability from router confounding, we evaluated the router-invariant Tier-2 subset ($N{=}110$, 100\% VECTOR-routed): Config~B achieved 50.9\% accuracy (56/110) vs.\ 47.3\% (52/110) for Config~A (+3.6\,pp; $b{=}5, c{=}1$, exact McNemar $p{=}0.2188$, non-significant; Hit@5: 43.6\% vs.\ 42.7\%). While numerically higher under identical routing, this subset difference is non-significant, indicating headline gains concentrated in Tier-1 queries. Evaluating pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) produced identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), confirming that extending candidate depth without a complementary modality cannot introduce missing lexical evidence into top positions. In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), demonstrating that lexical complementarity drives the retrieval gains.

\textbf{Dual Oracle-Routing and Control Experiments.} To address router suboptimality, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields \textbf{59.0\%} accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields \textbf{50.5\%} (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields \textbf{59.0\%} (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving \textbf{58.0\%} accuracy (116/200, capturing 98.3\% of the answer-aware ceiling). Selecting between dense and graph backends under observed routing produced zero additional correct answers over dense retrieval alone. Finally, a no-context ablation achieved \textbf{0.0\%} accuracy (0/200; no parametric recall), whereas feeding oracle ground-truth chunks directly achieved \textbf{81.5\%} (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck.}"""'''

new_iv_i_block = r'''# 17. Section IV-I: Backend-Controlled & Oracle (red)
old_iv_i = r"""\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}

\textbf{Backend-Controlled Comparison and BM25 Isolation.} To isolate BM25 retrieval capability from router confounding, we evaluated the router-invariant Tier-2 subset ($N{=}110$, 100\% VECTOR-routed): Config~B achieved 50.9\% accuracy (56/110) vs.\ 47.3\% (52/110) for Config~A (+3.6\,pp; $b{=}5, c{=}1$, exact McNemar $p{=}0.2188$, non-significant; Hit@5: 43.6\% vs.\ 42.7\%). While numerically higher under identical routing, this subset difference is non-significant; on the canonical benchmark, gains were distributed across tiers (Tier-1 +5, Tier-2 +4, Tier-3 +4 queries), whereas on the held-out corpus gains were concentrated in Tier-1. Evaluating pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) produced identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), consistent with candidate depth alone failing to introduce missing lexical evidence into top positions (identical top-5 holds by construction). In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), consistent with lexical complementarity driving the retrieval gains.

\textbf{Dual Oracle-Routing and Control Experiments.} To address router suboptimality, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields \textbf{59.0\%} accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields \textbf{50.5\%} (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields \textbf{59.0\%} (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving \textbf{58.0\%} accuracy (116/200, capturing 98.3\% of the answer-aware ceiling). Selecting between dense and graph backends under observed routing produced zero additional correct answers over dense retrieval alone. Finally, a no-context ablation achieved \textbf{0.0\%} accuracy (0/200; no parametric recall), whereas feeding oracle ground-truth chunks directly achieved \textbf{81.5\%} (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck."""

new_iv_i = r"""{\color{red}\subsection{Backend-Controlled, Isolation, and Oracle-Routing Analysis}

\textbf{Backend-Controlled Comparison and BM25 Isolation.} To isolate BM25 retrieval capability from router confounding, we evaluated the router-invariant Tier-2 subset ($N{=}110$, 100\% VECTOR-routed): Config~B achieved 50.9\% accuracy (56/110) vs.\ 47.3\% (52/110) for Config~A (+3.6\,pp; $b{=}5, c{=}1$, exact McNemar $p{=}0.2188$, non-significant; Hit@5: 43.6\% vs.\ 42.7\%). While numerically higher under identical routing, this subset difference is non-significant; on the canonical benchmark, gains were distributed across tiers (Tier-1 +5, Tier-2 +4, Tier-3 +4 queries), whereas on the held-out corpus gains were concentrated in Tier-1. Evaluating pre-compression candidate pools, a 40-candidate dense pool (\emph{Dense-40}) produced identical top-5 candidates to \emph{Dense-20} (Hit@5: 58.0\%, Recall@5: 49.6\%, MRR: 0.479), consistent with candidate depth alone failing to introduce missing lexical evidence into top positions (identical top-5 holds by construction). In contrast, fusing 20 dense and 20 sparse candidates via RRF elevated Hit@5 to \textbf{65.0\%} (+7.0\,pp), Recall@5 to \textbf{54.7\%} (+5.1\,pp), and Tier-2 Hit@5 to \textbf{68.2\%} (vs.\ 63.6\% for Dense-40), consistent with lexical complementarity driving the retrieval gains.

\textbf{Dual Oracle-Routing and Control Experiments.} To address router suboptimality, we evaluated two oracle regimes across the 200-query benchmark: (1)~\emph{Oracle A (Answer-Aware Upper Bound)} dispatches each query to whichever backend answered correctly: Oracle(A, B) yields \textbf{59.0\%} accuracy (118/200, +2.0\,pp over B); Oracle(A, C) yields \textbf{50.5\%} (101/200, matching Dense alone with 0 graph wins); Oracle(All 4) yields \textbf{59.0\%} (118/200). (2)~\emph{Oracle B (Retrieval-Evidence Oracle)} dispatches each query to whichever backend ranks the ground-truth target highest prior to generation, achieving \textbf{58.0\%} accuracy (116/200, capturing 98.3\% of the answer-aware ceiling). Selecting between dense and graph backends under observed routing produced zero additional correct answers over dense retrieval alone. Finally, a no-context ablation achieved \textbf{0.0\%} accuracy (0/200; no parametric recall), whereas feeding oracle ground-truth chunks directly achieved \textbf{81.5\%} (163/200; Tier-1: 100\%, Tier-2: 80.9\%, Tier-3: 68.0\%), confirming retrieval as the primary performance bottleneck.}"""'''

assert old_iv_i_block in text, "old_iv_i_block not found"
text = text.replace(old_iv_i_block, new_iv_i_block)

# 8. Update Section V-B (Graph Retrieval Negative Result)
old_vb_block = r'''old_vb_scope = r"""\textbf{Scope of Negative Result.} This finding is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 context budget: context dilution from redundant traversal nodes and low marginal gain from graph traversal (relational attributes already co-occur within chunks) are plausible factors that may suppress graph utility. Furthermore, because the benchmark router dispatched relational queries to the vector backend, graph traversal was not evaluated on relational queries in the primary benchmark. Alternative strategies---community-clustered summarization~\cite{edge2024graphrag}, semantic-guided pruning, or adaptive-depth traversal---may yield different results and are identified as future work (Section~VIII)."""

new_vb_scope = r"""{\color{red}\textbf{Scope of Negative Result.} This finding is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 context budget: context dilution from redundant traversal nodes and low marginal gain from graph traversal (relational attributes already co-occur within chunks) are plausible factors that may suppress graph utility. Furthermore, because the benchmark router dispatched relational queries to the vector backend, graph traversal was not evaluated on relational queries in the primary benchmark. Alternative strategies---community-clustered summarization~\cite{edge2024graphrag}, semantic-guided pruning, or adaptive-depth traversal---may yield different results and are identified as future work (Section~VIII).}"""

assert old_vb_scope in paper, "old_vb_scope not found"
paper = paper.replace(old_vb_scope, new_vb_scope)'''

new_vb_block = r'''old_vb_scope = r"""Because the benchmark router dispatched Tier-3 queries to the vector backend, Tier-3 comparisons between Config~C and A (and D and B) reflect identical execution paths rather than graph performance; graph traversal was evaluated only on the Tier-1 queries routed to it (where Config~C achieved 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This finding is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community-clustered summarization~\cite{edge2024graphrag}, semantic pruning, or adaptive traversal---are left as future work (Section~VIII)."""

new_vb_scope = r"""{\color{red}Because the benchmark router dispatched Tier-3 queries to the vector backend, Tier-3 comparisons between Config~C and A (and D and B) reflect identical execution paths rather than graph performance; graph traversal was evaluated only on the Tier-1 queries routed to it (where Config~C achieved 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This finding is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community-clustered summarization~\cite{edge2024graphrag}, semantic pruning, or adaptive traversal---are left as future work (Section~VIII).}"""

assert old_vb_scope in paper, "old_vb_scope not found"
paper = paper.replace(old_vb_scope, new_vb_scope)'''

assert old_vb_block in text, "old_vb_block not found"
text = text.replace(old_vb_block, new_vb_block)

# 9. Update Section VI (Limitations)
old_vi_block = r'''# 19. Section VI: Limitations (red)
old_vi_full = r"""\section{Limitations}

\textbf{Error Analysis \& Audit.} Table~\ref{tab:error_taxonomy} categorizes 374 errors into five grounded stages: retrieval misses (55.8\%--73.0\%), routing boundaries (0\%--16.2\%), generation (14.0\%--15.7\%), chunking (10.0\%--12.4\%), and evaluation discrepancies (3.0\%--5.8\%). The stratified 120-prediction audit confirmed 96.7\% agreement ($\kappa=0.933$, bootstrap 95\% CI [0.864, 0.983]).
\textbf{Corpus Scope \& Generalization.} Evaluating three corpora (NIST, Digital Corpora, Marshall Univ.) validates cross-corpus consistency, but a single held-out IoT device cannot establish universal forensic generalization. E01 acquisition, sector carving, and hex annotation impose substantial expansion overhead. Corpus~3 (150\,GB HeimVision NVR) serves as an out-of-distribution stress test across OS, filesystem, topology, and provenance; the 12.0\%$\to$42.0\% held-out gain ($p{=}6.10{\times}10^{-5}$) shows robustness under frozen parameters, though held-out Tier-3 ($N{=}10$) exhibits wide Wilson CIs [0.057, 0.510].
\textbf{Confounding \& Memorization.} Differences reflect joint routing, retrieval, and generation. Backend-controlled Tier-2 analysis partially isolates BM25 (Hit@5: 44.0\%$\to$49.0\%, MRR: 0.357$\to$0.403; Table~\ref{tab:retrieval_extended}). Memorization is counter-indicated by arbitrary SHA-256 targets, 0.0\% no-context accuracy, and dense-only collapse to 12.0\% on held-out data.
\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a common model family, potentially introducing correlated inductive biases."""

new_vi_full = r"""{\color{red}\section{Limitations}

\textbf{Error Analysis \& Audit.} Table~\ref{tab:error_taxonomy} categorizes 374 errors into five grounded stages: retrieval misses (55.8\%--73.0\%), routing boundaries (0\%--16.2\%), generation (14.0\%--15.7\%), chunking (10.0\%--12.4\%), and evaluation discrepancies (3.0\%--5.8\%). The stratified 120-prediction audit confirmed 96.7\% agreement ($\kappa=0.933$, bootstrap 95\% CI [0.864, 0.983]).
\textbf{Corpus Scope \& Generalization.} Evaluating three corpora (NIST, Digital Corpora, Marshall Univ.) validates cross-corpus consistency, but a single held-out IoT device cannot establish universal forensic generalization. E01 acquisition, sector carving, and hex annotation impose substantial expansion overhead. Corpus~3 (150\,GB HeimVision NVR) serves as an out-of-distribution stress test across OS, filesystem, topology, and provenance; the 12.0\%$\to$42.0\% held-out gain ($p{=}6.10{\times}10^{-5}$) shows robustness under frozen parameters, though held-out Tier-3 ($N{=}10$) exhibits wide Wilson CIs [0.057, 0.510].
\textbf{Confounding \& Memorization.} Differences reflect joint routing, retrieval, and generation. Backend-controlled Tier-2 analysis partially isolates BM25 (Hit@5: 44.0\%$\to$49.0\%, MRR: 0.357$\to$0.403; Table~\ref{tab:retrieval_extended}). Memorization is counter-indicated by arbitrary SHA-256 targets, 0.0\% no-context accuracy, and dense-only collapse to 12.0\% on held-out data.
\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a common model family, potentially introducing correlated inductive biases.}"""'''

new_vi_block = r'''# 19. Section VI: Limitations (red)
old_vi_full = r"""\section{Limitations}

\textbf{Error Analysis \& Audit.} Table~\ref{tab:error_taxonomy} categorizes 374 errors into five grounded stages: retrieval misses (55.8\%--73.0\%), fallback-path failures (0\%--16.2\%), generation (14.0\%--15.7\%), chunking (10.0\%--12.4\%), and evaluation discrepancies (3.0\%--5.8\%). The stratified 120-prediction audit confirmed 96.7\% agreement ($\kappa=0.933$, bootstrap 95\% CI [0.864, 0.983]).
\textbf{Corpus Scope \& Generalization.} Evaluating three corpora (NIST, Digital Corpora, Marshall Univ.) validates cross-corpus consistency, but a single held-out IoT device cannot establish universal forensic generalization. E01 acquisition, sector carving, and hex annotation impose substantial expansion overhead. Corpus~3 (150\,GB HeimVision NVR) serves as an out-of-distribution stress test across OS, filesystem, topology, and provenance; the 12.0\%$\to$42.0\% held-out gain ($p{=}6.10{\times}10^{-5}$) suggests preliminary out-of-distribution resilience under frozen parameters, though held-out Tier-3 ($N{=}10$) exhibits wide Wilson CIs [0.057, 0.510].
\textbf{Confounding \& Memorization.} Differences reflect joint routing, retrieval, and generation. Backend-controlled Tier-2 analysis partially isolates BM25 (Hit@5: 44.0\%$\to$49.0\%, MRR: 0.357$\to$0.403; Table~\ref{tab:retrieval_extended}). Memorization is counter-indicated by arbitrary SHA-256 targets, 0.0\% no-context accuracy, and dense-only collapse to 12.0\% on held-out data.
\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a common model family, potentially introducing correlated inductive biases. Additionally, the router was not independently validated against gold intent labels, and HYBRID intent was never dispatched in the primary 250-query benchmark."""

new_vi_full = r"""{\color{red}\section{Limitations}

\textbf{Error Analysis \& Audit.} Table~\ref{tab:error_taxonomy} categorizes 374 errors into five grounded stages: retrieval misses (55.8\%--73.0\%), fallback-path failures (0\%--16.2\%), generation (14.0\%--15.7\%), chunking (10.0\%--12.4\%), and evaluation discrepancies (3.0\%--5.8\%). The stratified 120-prediction audit confirmed 96.7\% agreement ($\kappa=0.933$, bootstrap 95\% CI [0.864, 0.983]).
\textbf{Corpus Scope \& Generalization.} Evaluating three corpora (NIST, Digital Corpora, Marshall Univ.) validates cross-corpus consistency, but a single held-out IoT device cannot establish universal forensic generalization. E01 acquisition, sector carving, and hex annotation impose substantial expansion overhead. Corpus~3 (150\,GB HeimVision NVR) serves as an out-of-distribution stress test across OS, filesystem, topology, and provenance; the 12.0\%$\to$42.0\% held-out gain ($p{=}6.10{\times}10^{-5}$) suggests preliminary out-of-distribution resilience under frozen parameters, though held-out Tier-3 ($N{=}10$) exhibits wide Wilson CIs [0.057, 0.510].
\textbf{Confounding \& Memorization.} Differences reflect joint routing, retrieval, and generation. Backend-controlled Tier-2 analysis partially isolates BM25 (Hit@5: 44.0\%$\to$49.0\%, MRR: 0.357$\to$0.403; Table~\ref{tab:retrieval_extended}). Memorization is counter-indicated by arbitrary SHA-256 targets, 0.0\% no-context accuracy, and dense-only collapse to 12.0\% on held-out data.
\textbf{Design Constraints.} Graph findings are bounded by unpruned 2-hop BFS (Section~VIII). The router (openai/gpt-oss-20b) and generator (openai/gpt-oss-120b) share a common model family, potentially introducing correlated inductive biases. Additionally, the router was not independently validated against gold intent labels, and HYBRID intent was never dispatched in the primary 250-query benchmark.}"""'''

assert old_vi_block in text, "old_vi_block not found"
text = text.replace(old_vi_block, new_vi_block)

# 10. Update Section VII (Conclusion)
old_vii_block = r'''# 20. Section VII: Conclusion (red)
old_vii_clean = r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). Adding BM25 significantly improves canonical accuracy to 57.0\% under strict ($p{=}0.0043$) and legacy ($p{=}0.0072$) judges, with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a substantial held-out gain (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%).

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; oracle routing confirmed zero additional correct answers over dense retrieval alone under observed routing. Config~B (dense+BM25) delivered the most favorable trade-off, offering robust accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""

new_vii_red = r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). {\color{red}Adding BM25 significantly improves canonical accuracy to 57.0\% under strict ($p{=}0.0043$) and legacy ($p{=}0.0072$) judges, with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a substantial held-out gain (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%).}

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; {\color{red}oracle routing confirmed zero additional correct answers over dense retrieval alone under observed routing.} Config~B (dense+BM25) delivered the most favorable trade-off, offering robust accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""'''

new_vii_block = r'''# 20. Section VII: Conclusion (red)
old_vii_clean = r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). Adding BM25 significantly improves canonical accuracy to 57.0\% under strict ($p{=}0.0043$) and legacy ($p{=}0.0072$) judges, with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a substantial held-out gain (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%). However, out-of-distribution evaluation is bounded by a single held-out IoT device (150\,GB HeimVision NVR), which cannot establish universal forensic generalization.

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; because the router dispatched Tier-3 queries to vector retrieval, graph traversal was evaluated only on the Tier-1 queries routed to it, where oracle routing confirmed zero additional correct answers over dense retrieval alone. Config~B (dense+BM25) delivered the most favorable trade-off, offering robust accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""

new_vii_red = r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%). {\color{red}Adding BM25 significantly improves canonical accuracy to 57.0\% under strict ($p{=}0.0043$) and legacy ($p{=}0.0072$) judges, with deterministic Tier-1/2 ($N{=}150$) showing an unadjusted advantage ($b{=}11, c{=}2, p{=}0.0225$; Holm $p{=}0.0900$). In router-invariant Tier-2 queries ($N{=}110$), BM25 reached 50.9\% vs.\ 47.3\% ($b{=}5, c{=}1, p{=}0.2188$), alongside a substantial held-out gain (12.0\%$\to$42.0\%, Holm $p{=}0.0004$). BM25 expanded retrieval coverage: Hit@1 (30.0\%$\to$34.5\%), Hit@5 (44.0\%$\to$49.0\%), Recall@5 (36.8\%$\to$41.9\%), and MRR (0.357$\to$0.403). Retrieval misses dominated errors (237/374, 63.4\%) over generation failures (54, 14.4\%). However, out-of-distribution evaluation is bounded by a single held-out IoT device (150\,GB HeimVision NVR), which cannot establish universal forensic generalization.}

Conversely, unpruned two-hop graph retrieval provided no measurable accuracy benefit while incurring 1.5--2.6$\times$ median latency overhead; {\color{red}because the router dispatched Tier-3 queries to vector retrieval, graph traversal was evaluated only on the Tier-1 queries routed to it, where oracle routing confirmed zero additional correct answers over dense retrieval alone.} Config~B (dense+BM25) delivered the most favorable trade-off, offering robust accuracy gains with a modest +16.5\% median latency increase (0.92\,s vs.\ 0.79\,s)."""'''

assert old_vii_block in text, "old_vii_block not found"
text = text.replace(old_vii_block, new_vii_block)

# 11. Update Section VIII (Future Work)
old_viii_block = r'''# 21. Section VIII: Future Work (red)
old_viii_clean = r"""\section{Future Work}

Key directions include:
(1)~\textbf{Router Intent Evaluation:} Independent scoring against gold intent labels to decompose routing vs.\ backend errors.
(2)~\textbf{Graph Traversal Ablation:} Systematic evaluation of semantic-guided, adaptive-depth, and community-clustered pruning.
(3)~\textbf{Dynamic Reranking:} Cross-encoder and late-interaction (ColBERT) reranking over hybrid pools for rare numeric identifiers.
(4)~\textbf{Embedding Comparison:} Benchmarking domain-adapted dense embeddings to determine whether fine-tuning narrows BM25 gains.
(5)~\textbf{Multi-OS Validation:} Ingesting raw bitstreams across additional environments (macOS APFS, Android/iOS ext4/F2FS, containers).
(6)~\textbf{Query Stratification:} Stratifying relational queries into 1-hop/2-hop sub-tiers and cross-artifact joins.
(7)~\textbf{Granular Alignment:} Tokenization boundary repairs for hexadecimal hashes and character-level artifact precision.
(8)~\textbf{Community Benchmark:} Expanding the 24-query cross-modal hybrid test into a standardized community benchmark."""

new_viii_red = r"""{\color{red}\section{Future Work}

Key directions include:
(1)~\textbf{Router Intent Evaluation:} Independent scoring against gold intent labels to decompose routing vs.\ backend errors.
(2)~\textbf{Graph Traversal Ablation:} Systematic evaluation of semantic-guided, adaptive-depth, and community-clustered pruning.
(3)~\textbf{Dynamic Reranking:} Cross-encoder and late-interaction (ColBERT) reranking over hybrid pools for rare numeric identifiers.
(4)~\textbf{Embedding Comparison:} Benchmarking domain-adapted dense embeddings to determine whether fine-tuning narrows BM25 gains.
(5)~\textbf{Multi-OS Validation:} Ingesting raw bitstreams across additional environments (macOS APFS, Android/iOS ext4/F2FS, containers).
(6)~\textbf{Query Stratification:} Stratifying relational queries into 1-hop/2-hop sub-tiers and cross-artifact joins.
(7)~\textbf{Granular Alignment:} Tokenization boundary repairs for hexadecimal hashes and character-level artifact precision.
(8)~\textbf{Community Benchmark:} Expanding the 24-query cross-modal hybrid test into a standardized community benchmark.}"""'''

new_viii_block = r'''# 21. Section VIII: Future Work (red)
old_viii_clean = r"""\section{Future Work}

Key directions include: (1)~independent scoring of router intent against gold labels; (2)~evaluating semantic-guided and community-clustered graph pruning; (3)~cross-encoder and late-interaction (ColBERT) reranking over hybrid pools; (4)~domain-adapted embedding fine-tuning; (5)~multi-OS validation (APFS, mobile, containers); (6)~relational query stratification and tokenization alignment; and (7)~standardizing a cross-modal hybrid community benchmark."""

new_viii_red = r"""{\color{red}\section{Future Work}

Key directions include: (1)~independent scoring of router intent against gold labels; (2)~evaluating semantic-guided and community-clustered graph pruning; (3)~cross-encoder and late-interaction (ColBERT) reranking over hybrid pools; (4)~domain-adapted embedding fine-tuning; (5)~multi-OS validation (APFS, mobile, containers); (6)~relational query stratification and tokenization alignment; and (7)~standardizing a cross-modal hybrid community benchmark.}"""'''

assert old_viii_block in text, "old_viii_block not found"
text = text.replace(old_viii_block, new_viii_block)

with open(ROOT / "scripts/evaluation/sync_paper_red.py", "w") as f:
    f.write(text)

print("Successfully updated sync_paper_red.py!")
