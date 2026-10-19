#!/usr/bin/env python3
"""
perfect_black_match.py
----------------------
Aligns all black text in paper.tex to match the original submission PDF 100%
verbatim, ensuring that every revised/added sentence is properly enclosed in
{\color{red}...}.
Maintains 100% semantic identity with paper_clean.tex.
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
    # 1. Section II: Restore exact PDF wording for LLM-as-a-judge and report generation
    (
        r"""For evaluation, automated judge frameworks (e.g., RAGAs~\cite{es2024ragas}) are widely used, though our benchmark employs deterministic matching for Tiers~1--2.

\textbf{Positioning Relative to ForensicLLM.} Recent work explores LLMs for forensic investigations~{\color{red}\cite{sharma2025forensicllm,scanlon2023ai}}.""",
        r"""For evaluation, LLM-as-a-judge frameworks (ARES, RAGAs~\cite{es2024ragas}) are widely used, though our benchmark employs deterministic matching for Tiers~1--2.

\textbf{Positioning Relative to ForensicLLM.} Recent work explores LLMs for forensic report generation~{\color{red}\cite{sharma2025forensicllm,scanlon2023ai}}.""",
        r"""For evaluation, automated judge frameworks (e.g., RAGAs~\cite{es2024ragas}) are widely used, though our benchmark employs deterministic matching for Tiers~1--2.

\textbf{Positioning Relative to ForensicLLM.} Recent work explores LLMs for forensic investigations~\cite{sharma2025forensicllm,scanlon2023ai}.""",
        r"""For evaluation, LLM-as-a-judge frameworks (ARES, RAGAs~\cite{es2024ragas}) are widely used, though our benchmark employs deterministic matching for Tiers~1--2.

\textbf{Positioning Relative to ForensicLLM.} Recent work explores LLMs for forensic report generation~\cite{sharma2025forensicllm,scanlon2023ai}."""
    ),

    # 2. Section III-B: Implementation Stack - restore exact PDF black text, mark Fig 1 callout in red
    (
        r"""The pipeline was implemented in Python 3.11.8 on Apple M3 Pro (18\,GB). Key parameters: Chroma v0.4.24~\cite{chroma2023} (cosine distance), all-MiniLM-L6-v2~\cite{reimers2019sentencebert,wang2020minilm} (384-dim embeddings), BM25Okapi ($k_1{=}1.5$, $b{=}0.75$)~\cite{robertson2009bm25}, RRF ($k{=}60$), router via openai/gpt-oss-20b ($T{=}0.0$), generator via openai/gpt-oss-120b ($T{=}0.0$). Random seed~42. Fig.~\ref{fig:pipeline} illustrates the end-to-end system architecture.""",
        r"""The pipeline was implemented in Python 3.11.8 on Apple M3 Pro (18\,GB). Key parameters: Chroma v0.4.24~\cite{chroma2023} (cosine distance), all-MiniLM-L6-v2~\cite{reimers2019sentencebert,wang2020minilm} (384-dim embeddings), BM25Okapi ($k_1{=}1.5$, $b{=}0.75$)~\cite{robertson2009bm25}, RRF ($k{=}60$), top-5 deduplicated context window, NetworkX~\cite{hagberg2008networkx} directed multigraph with 2-hop BFS, router via openai/gpt-oss-20b ($T{=}0.0$), generator via openai/gpt-oss-120b ($T{=}0.0$). Random seed~42. {\color{red}Fig.~\ref{fig:pipeline} illustrates the end-to-end system architecture.}""",
        r"""The pipeline was implemented in Python 3.11.8 on Apple M3 Pro (18\,GB). Key parameters: Chroma v0.4.24~\cite{chroma2023} (cosine distance), all-MiniLM-L6-v2~\cite{reimers2019sentencebert,wang2020minilm} (384-dim embeddings), BM25Okapi ($k_1{=}1.5$, $b{=}0.75$)~\cite{robertson2009bm25}, RRF ($k{=}60$), router via openai/gpt-oss-20b ($T{=}0.0$), generator via openai/gpt-oss-120b ($T{=}0.0$). Random seed~42. Fig.~\ref{fig:pipeline} illustrates the end-to-end system architecture.""",
        r"""The pipeline was implemented in Python 3.11.8 on Apple M3 Pro (18\,GB). Key parameters: Chroma v0.4.24~\cite{chroma2023} (cosine distance), all-MiniLM-L6-v2~\cite{reimers2019sentencebert,wang2020minilm} (384-dim embeddings), BM25Okapi ($k_1{=}1.5$, $b{=}0.75$)~\cite{robertson2009bm25}, RRF ($k{=}60$), top-5 deduplicated context window, NetworkX~\cite{hagberg2008networkx} directed multigraph with 2-hop BFS, router via openai/gpt-oss-20b ($T{=}0.0$), generator via openai/gpt-oss-120b ($T{=}0.0$). Random seed~42. Fig.~\ref{fig:pipeline} illustrates the end-to-end system architecture."""
    ),

    # 3. Section III-E: Observed Routing Distribution - restore exact PDF black text, keep router dispatch breakdown in red
    (
        r"""\textbf{Observed Routing Distribution:} On the canonical benchmark ($N{=}200$), the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%, including all 15 Tier-1 queries) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any benchmark run. {\color{red}When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B.""",
        r"""\textbf{Observed Routing Distribution:} On the canonical benchmark ($N{=}200$), 40 queries (20.0\%) were routed to GRAPH and 160 (80.0\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any run. Because no evaluation query was assigned the HYBRID intent by the fixed router, the present experiments do not independently establish the effectiveness of HYBRID routing. The comparisons therefore characterize backend availability under the observed routing policy. {\color{red}Specifically, the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B.""",
        r"""\textbf{Observed Routing Distribution:} On the canonical benchmark ($N{=}200$), the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%, including all 15 Tier-1 queries) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any benchmark run. When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B.""",
        r"""\textbf{Observed Routing Distribution:} On the canonical benchmark ($N{=}200$), 40 queries (20.0\%) were routed to GRAPH and 160 (80.0\%) to VECTOR. On the held-out corpus ($N{=}50$), 16 queries (32.0\%) were routed to GRAPH and 34 (68.0\%) to VECTOR. No queries were assigned HYBRID intent in any run. Because no evaluation query was assigned the HYBRID intent by the fixed router, the present experiments do not independently establish the effectiveness of HYBRID routing. The comparisons therefore characterize backend availability under the observed routing policy. Specifically, the router dispatched all 40 Tier-1 summary queries (100\%) to GRAPH and all 160 Tier-2 exact-match and Tier-3 relational queries (100\%) to VECTOR. When graph retrieval is disabled (Configs~A and B), queries dispatched to GRAPH fall back to the vector backend: pure dense retrieval in Config~A and dense+BM25 RRF fusion in Config~B."""
    ),

    # 4. Section III-F: Benchmark Corpora - restore exact PDF names in black, mark added 150GB details in red
    (
        r"""Three forensic disk-image corpora were used (Table~\ref{tab:querydist}):
\begin{enumerate}\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}\setlength{\topsep}{1pt}
\item \textbf{Corpus~1 (Jimmy Wilson)} (NTFS, 5,009 files, 5,032 chunks): Canonical corporate investigation from NIST CFReDS/DFRWS~\cite{nist2009cfredsJW} (100 queries).
\item \textbf{Corpus~2 (Jean)} (NTFS, 34,788 files, 34,812 chunks): Large-scale personal computer dataset from Digital Corpora~\cite{garfinkel2009digitalcorpora} (100 queries).
\item \textbf{Corpus~3 (HeimVision)} (150\,GB physical bitstream, dual Ext3/FAT32 volumes, 17,418 carved files, 17,420 chunks): Commercial 4-channel NVR appliance from Marshall Univ.~\cite{mudfrl2022heimvision} (50 queries).
\end{enumerate}""",
        r"""Three forensic disk-image corpora were used (Table~\ref{tab:querydist}):
\begin{enumerate}\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}\setlength{\topsep}{1pt}
\item \textbf{2020 Jimmy Wilson E01} (NTFS, 5,009 files, 5,032 chunks): Canonical corporate investigation from NIST CFReDS/DFRWS~\cite{nist2009cfredsJW} (100 queries).
\item \textbf{NPS 2008 Jean} (NTFS, 34,788 files, 34,812 chunks): Large-scale canonical dataset from Digital Corpora~\cite{garfinkel2009digitalcorpora} (100 queries).
\item \textbf{HeimVision K9604-W DVR} (Linux Ext3 + FAT32, 17,418 files, 17,420 chunks): Held-out IoT surveillance device (4-channel NVR)~\cite{mudfrl2022heimvision} {\color{red}(150\,GB physical bitstream, dual Ext3/FAT32 volumes, 17,418 carved files)} (50 queries).
\end{enumerate}""",
        r"""Three forensic disk-image corpora were used (Table~\ref{tab:querydist}):
\begin{enumerate}\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}\setlength{\topsep}{1pt}
\item \textbf{Corpus~1 (Jimmy Wilson)} (NTFS, 5,009 files, 5,032 chunks): Canonical corporate investigation from NIST CFReDS/DFRWS~\cite{nist2009cfredsJW} (100 queries).
\item \textbf{Corpus~2 (Jean)} (NTFS, 34,788 files, 34,812 chunks): Large-scale personal computer dataset from Digital Corpora~\cite{garfinkel2009digitalcorpora} (100 queries).
\item \textbf{Corpus~3 (HeimVision)} (150\,GB physical bitstream, dual Ext3/FAT32 volumes, 17,418 carved files, 17,420 chunks): Commercial 4-channel NVR appliance from Marshall Univ.~\cite{mudfrl2022heimvision} (50 queries).
\end{enumerate}""",
        r"""Three forensic disk-image corpora were used (Table~\ref{tab:querydist}):
\begin{enumerate}\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}\setlength{\topsep}{1pt}
\item \textbf{2020 Jimmy Wilson E01} (NTFS, 5,009 files, 5,032 chunks): Canonical corporate investigation from NIST CFReDS/DFRWS~\cite{nist2009cfredsJW} (100 queries).
\item \textbf{NPS 2008 Jean} (NTFS, 34,788 files, 34,812 chunks): Large-scale canonical dataset from Digital Corpora~\cite{garfinkel2009digitalcorpora} (100 queries).
\item \textbf{HeimVision K9604-W DVR} (Linux Ext3 + FAT32, 17,418 files, 17,420 chunks): Held-out IoT surveillance device (4-channel NVR)~\cite{mudfrl2022heimvision} (150\,GB physical bitstream, dual Ext3/FAT32 volumes, 17,418 carved files) (50 queries).
\end{enumerate}"""
    ),

    # 5. Section III-I: Hit@5 Metric - restore exact PDF black text, mark Hit@1/MRR expansion in red
    (
        r"""Annotated-target retrieval coverage measures whether at least one pre-annotated benchmark-target chunk appears in the top-$k$ retrieved chunks via Eq.~(\ref{eq:hit5}):
\begin{equation}
\text{Hit@}k(q) = \begin{cases} 1, & R_k(q) \cap G(q) \neq \emptyset \\ 0, & \text{otherwise} \end{cases}
\label{eq:hit5}
\end{equation}""",
        r"""Annotated-target retrieval coverage measures whether at least one pre-annotated benchmark-target chunk appears in the top-5 retrieved chunks:
\begin{equation}
\text{Hit@5}(q) = \begin{cases} 1, & R_5(q) \cap G(q) \neq \emptyset \\ 0, & \text{otherwise} \end{cases}
\label{eq:hit5}
\end{equation}""",
        r"""Annotated-target retrieval coverage measures whether at least one pre-annotated benchmark-target chunk appears in the top-$k$ retrieved chunks via Eq.~(\ref{eq:hit5}):
\begin{equation}
\text{Hit@}k(q) = \begin{cases} 1, & R_k(q) \cap G(q) \neq \emptyset \\ 0, & \text{otherwise} \end{cases}
\label{eq:hit5}
\end{equation}""",
        r"""Annotated-target retrieval coverage measures whether at least one pre-annotated benchmark-target chunk appears in the top-5 retrieved chunks:
\begin{equation}
\text{Hit@5}(q) = \begin{cases} 1, & R_5(q) \cap G(q) \neq \emptyset \\ 0, & \text{otherwise} \end{cases}
\label{eq:hit5}
\end{equation}"""
    ),
    (
        r"""Hit@5 and end-to-end accuracy measure different pipeline stages and do not form a bound relationship. The present study separates \emph{retrieval coverage} (Hit@1, Hit@5, Recall@5, MRR) from \emph{end-to-end answer accuracy} (exact match for Tiers~1--2, proposition entailment for Tier~3) throughout Section~IV.""",
        r"""Hit@5 and end-to-end accuracy measure different pipeline stages and do not form a bound relationship. The present study separates \emph{retrieval coverage} (Hit@5) from \emph{end-to-end answer accuracy} (exact match for Tiers~1--2, proposition entailment for Tier~3) throughout Section~IV. {\color{red}In this revision, retrieval coverage is expanded to Hit@1, Recall@5, and MRR (Section~IV-F).}""",
        r"""Hit@5 and end-to-end accuracy measure different pipeline stages and do not form a bound relationship. The present study separates \emph{retrieval coverage} (Hit@1, Hit@5, Recall@5, MRR) from \emph{end-to-end answer accuracy} (exact match for Tiers~1--2, proposition entailment for Tier~3) throughout Section~IV.""",
        r"""Hit@5 and end-to-end accuracy measure different pipeline stages and do not form a bound relationship. The present study separates \emph{retrieval coverage} (Hit@5) from \emph{end-to-end answer accuracy} (exact match for Tiers~1--2, proposition entailment for Tier~3) throughout Section~IV. In this revision, retrieval coverage is expanded to Hit@1, Recall@5, and MRR (Section~IV-F)."""
    ),

    # 6. Section III-J: Statistical Analysis - restore exact PDF black text
    (
        r"""\subsection{Statistical Analysis}

The designated primary hypothesis evaluates Config~A versus Config~B on the 200-query canonical benchmark using an exact two-sided McNemar test at $\alpha{=}0.05$ without multiplicity adjustment ($p{=}0.0072$, Table~\ref{tab:discordant}).""",
        r"""\subsection{Statistical Analysis}

\textbf{Primary Pre-Specified Hypothesis Test (NOT multiplicity-adjusted):} On the 200-query canonical benchmark, Config B (Dense+BM25) was hypothesized to achieve higher paired correctness rate than Config A (Dense Only). This primary comparison was designated a priori and evaluated independently at $\alpha{=}0.05$ using the exact two-sided McNemar test without multiplicity adjustment ($p{=}0.0072$, Table~\ref{tab:discordant}). This serves as the pre-specified foundational comparison.""",
        r"""\subsection{Statistical Analysis}

The designated primary hypothesis evaluates Config~A versus Config~B on the 200-query canonical benchmark using an exact two-sided McNemar test at $\alpha{=}0.05$ without multiplicity adjustment ($p{=}0.0072$, Table~\ref{tab:discordant}).""",
        r"""\subsection{Statistical Analysis}

\textbf{Primary Pre-Specified Hypothesis Test (NOT multiplicity-adjusted):} On the 200-query canonical benchmark, Config B (Dense+BM25) was hypothesized to achieve higher paired correctness rate than Config A (Dense Only). This primary comparison was designated a priori and evaluated independently at $\alpha{=}0.05$ using the exact two-sided McNemar test without multiplicity adjustment ($p{=}0.0072$, Table~\ref{tab:discordant}). This serves as the pre-specified foundational comparison."""
    ),

    # 7. Section IV-C / IV-E: Restore exact PDF black text
    (
        r"""\subsection{Statistical Significance Hierarchy}

Table~\ref{tab:discordant} summarizes all paired discordant outcomes. The primary comparison evaluates Config A versus Config B on the 200-query canonical benchmark. A deterministic Tier-1/Tier-2 analysis was performed as a robustness check because Tier-3 relied on an LLM evaluator. A strict independent Tier-3 reevaluation was used as an evaluator-sensitivity analysis. Finally, an independently held-out IoT corpus provided external validation.""",
        r"""\subsection{Statistical Significance Hierarchy}

The pre-specified primary comparison was Config A versus Config B on the 200-query canonical benchmark. A deterministic Tier-1/Tier-2 analysis was performed as a robustness check because Tier-3 relied on an LLM evaluator. A strict independent Tier-3 reevaluation was used as an evaluator-sensitivity analysis. Finally, an independently held-out IoT corpus provided external validation. {\color{red}Table~\ref{tab:discordant} summarizes all paired discordant outcomes.}""",
        r"""\subsection{Statistical Significance Hierarchy}

Table~\ref{tab:discordant} summarizes all paired discordant outcomes. The primary comparison evaluates Config A versus Config B on the 200-query canonical benchmark. A deterministic Tier-1/Tier-2 analysis was performed as a robustness check because Tier-3 relied on an LLM evaluator. A strict independent Tier-3 reevaluation was used as an evaluator-sensitivity analysis. Finally, an independently held-out IoT corpus provided external validation.""",
        r"""\subsection{Statistical Significance Hierarchy}

The pre-specified primary comparison was Config A versus Config B on the 200-query canonical benchmark. A deterministic Tier-1/Tier-2 analysis was performed as a robustness check because Tier-3 relied on an LLM evaluator. A strict independent Tier-3 reevaluation was used as an evaluator-sensitivity analysis. Finally, an independently held-out IoT corpus provided external validation. Table~\ref{tab:discordant} summarizes all paired discordant outcomes."""
    ),
    (
        r"""\subsection{Held-Out IoT Corpus (N=50)}

Table~\ref{tab:heimvision} reports per-tier accuracy on the held-out IoT corpus.""",
        r"""\subsection{Held-Out IoT Corpus (N=50)}

{\color{red}Table~\ref{tab:heimvision} reports per-tier accuracy on the held-out IoT corpus.}""",
        r"""\subsection{Held-Out IoT Corpus (N=50)}

Table~\ref{tab:heimvision} reports per-tier accuracy on the held-out IoT corpus.""",
        r"""\subsection{Held-Out IoT Corpus (N=50)}

Table~\ref{tab:heimvision} reports per-tier accuracy on the held-out IoT corpus."""
    ),

    # 8. Section V-B: Graph Retrieval Negative Result - wrap revised paragraph in red
    (
        r"""\subsection{Graph Retrieval Negative Result}

Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). {\color{red}Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII).\}""",
        r"""\subsection{Graph Retrieval Negative Result}

{\color{red}Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII).\}""",
        r"""\subsection{Graph Retrieval Negative Result}

Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII).""",
        r"""\subsection{Graph Retrieval Negative Result}

Graph-enabled configurations showed no overall accuracy advantage over non-graph baselines (Config~C achieved 50.0\% vs.\ 50.5\% for A; Config~D achieved 55.5\% vs.\ 57.0\% for B; both non-significant). Because the router dispatched Tier-3 queries to vector retrieval, Tier-3 comparisons reflect identical execution paths; graph traversal was evaluated only on Tier-1 queries routed to it (Config~C: 57.5\% vs.\ 60.0\% for A). On held-out data, Config~C matched A at 12.0\%, and Config~D reached 38.0\% vs.\ 42.0\% for B. This result is specific to \emph{unpruned two-hop BFS traversal on structural filesystem multigraphs} within a fixed top-5 budget: context dilution and redundant attributes suppress graph utility. Alternative strategies---community clustering~\cite{edge2024graphrag} or semantic pruning---remain future work (Section~VIII)."""
    ),

    # 9. Section VII: Conclusion - restore exact PDF black opening sentence
    (
        r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%).""",
        r"""\section{Conclusion}

This study evaluated dense-only, BM25-enabled, graph-enabled, and all-backend retrieval configurations for forensic QA across NTFS and Linux Ext3/FAT32 filesystems, scoped to all-MiniLM-L6-v2, two-hop BFS, and a shared LLM router. Dense retrieval provides a viable baseline (50.5\%).""",
        r"""\section{Conclusion}

This study evaluated dense, sparse, and graph retrieval configurations for forensic question answering across NTFS and Linux Ext3/FAT32 images. Dense retrieval provides a viable baseline (50.5\%).""",
        r"""\section{Conclusion}

This study evaluated dense-only, BM25-enabled, graph-enabled, and all-backend retrieval configurations for forensic QA across NTFS and Linux Ext3/FAT32 filesystems, scoped to all-MiniLM-L6-v2, two-hop BFS, and a shared LLM router. Dense retrieval provides a viable baseline (50.5\%)."""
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

print("All black text matching successfully perfected!")
