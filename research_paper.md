An Empirical Evaluation of Dense, Sparse, and Graph-Enabled Retrieval for Digital Forensic Question Answering

Abstract

Retrieval-augmented generation (RAG) for digital forensics must support heterogeneous queries ranging from exact file identifiers and paths to summary statistics and relational artifact associations. This work presents an empirical evaluation of four end-to-end retrieval configurations across 250 grounded queries derived from three forensic disk-image corpora: Jimmy Wilson E01 (NTFS, 5,032 chunks), NPS 2008 Jean (NTFS, 34,812 chunks), and a held-out HeimVision K9604-W DVR corpus (Linux Ext3 + FAT32, 17,420 chunks). The benchmark comprises 55 summary/aggregation queries (Tier 1), 135 exact keyword/identifier queries (Tier 2), and 60 relational multi-hop queries (Tier 3). The primary pre-specified statistical comparison uses the 200-query canonical subset comprising Jimmy Wilson E01 and NPS 2008 Jean, while the full 250-query benchmark additionally includes the independent, held-out HeimVision K9604-W corpus. Every query was constructed under five explicit methodological constraints, with annotated benchmark-target chunks mapped to ChromaDB.

On the 200-query canonical benchmark, the BM25-enabled configuration achieved 57.0% accuracy compared with 50.5% for Dense Only. The paired difference was statistically significant under the pre-specified exact two-sided McNemar test ($b=17$, $c=4$, $p=0.0072$). On the independent, held-out HeimVision corpus, the BM25-enabled configuration achieved 42.0% compared with 12.0% for Dense Only ($b=15$, $c=0$, exact two-sided McNemar $p=6.1\times10^{-5}$; Holm-adjusted $p=0.0004$). Annotated-target retrieval coverage (Hit@5) increased from 38.8% to 48.4% across the full benchmark and from 18.0% to 46.0% on HeimVision. The observed accuracy difference between the BM25-enabled and Dense Only configurations was +2.0 percentage points on Jimmy Wilson, +11.0 percentage points on NPS Jean, and +30.0 percentage points on HeimVision.

Graph-enabled configurations did not demonstrate an accuracy advantage under the evaluated graph construction, routing, and context-integration design, while introducing substantial latency. Mean latency increased by approximately 10%–12% for the BM25-enabled configuration relative to Dense Only, compared with 1.45×–1.46× for the graph-only configuration and 2.08×–2.27× for the all-backend configuration. Because the evaluated systems differ in backend availability while sharing a common router and fallback policy, the observed differences should be interpreted as configuration-level associations rather than isolated causal effects of individual retrieval components.

1. Introduction

Digital forensic investigations increasingly require automated assistance
to locate, synthesize, and verify evidence across massive disk images. A
single corporate, criminal, or IoT disk image can contain tens of thousands
of files, registry hives, event logs, and metadata records. While modern
forensic parsers can extract these artifacts into structured JSON reports,
investigators must still perform question answering across disparate
evidence representations.

Retrieval-augmented generation (RAG) [1] provides a natural-language
interface for forensic querying. However, forensic questions span
radically different retrieval demands:

1. Summary and aggregation queries request report-level counts and
statistics (e.g., total files, deleted file counts, filesystem block
sizes, extension distributions) that appear in overview headers.

2. Exact-match identifier queries request specific SHA-256 hashes, file
paths, registry keys, and inode numbers where character-level lexical
precision is essential.

3. Relational queries request multi-hop associations (e.g., user-to-file
ownership, software installation footprints, browser history, recent
document shortcuts) that connect multiple forensic artifacts.

To address these demands, recent literature has frequently proposed complex
multi-component and graph-augmented RAG frameworks, proposing that knowledge graphs have been proposed as a mechanism for improving multi-hop reasoning [5]--[7]. However,
knowledge graphs introduce significant operational costs: graph indexing
overhead, complex entity-relation extraction pipelines, and increased query
latency.

This paper conducts a controlled evaluation of four end-to-end configurations arranged in a 2×2 backend-availability matrix and evaluated across 250 grounded queries (1,000 configuration-query evaluations) spanning
Windows NTFS and Linux Ext3/FAT32 systems to evaluate the empirical
contributions of dense, sparse, and graph retrieval components in digital
forensics.

To ensure conceptual clarity, our investigation explicitly delineates three
operational dimensions of forensic question answering:
- Candidate Evidence Retrieval Coverage: The ability of the retrieval stage
  to surface relevant supporting forensic chunks into the context window
  (measured by Hit@5).
- End-to-End Fact Extraction Accuracy: The ability of the generation model
  to synthesize the exact factual answer when conditioned on retrieved context
  (measured by strict exact matching and proposition entailment).
- Relational Reasoning Quality: The ability of the pipeline to synthesize
  multi-hop entity associations across disparate artifact records (evaluated
  on Tier-3 queries).

We address four research questions:

**RQ1:** Does the BM25-enabled end-to-end configuration achieve a statistically significant difference in paired overall accuracy relative to Dense Only on the pre-specified canonical benchmark, and how does the observed difference vary across forensic query tiers?

**RQ2:** Does the graph-enabled configuration achieve higher accuracy than the non-graph configurations under the evaluated graph construction, routing, and context-integration design, particularly for relational forensic queries, and does it justify its additional latency?

**RQ3:** Does the BM25-enabled end-to-end configuration retain its performance advantage on the independent, held-out HeimVision IoT forensic corpus across Linux Ext3 and FAT32 filesystems without corpus-specific retrieval-parameter tuning?

RQ4: What are the accuracy and latency trade-offs across the evaluated
forensic retrieval configurations?

Our findings show that the BM25-enabled configuration achieves a statistically significant paired difference in accuracy favoring Config B over Dense Only in the pre-specified
primary canonical test (p = 0.0072) and on the held-out IoT benchmark
(Holm-adjusted p-value = 0.0004) while increasing measured mean end-to-end latency by approximately 10%–12%,
whereas the evaluated graph-augmented configurations did not demonstrate an
accuracy advantage under the evaluated design and increased query latency by 2.08×--2.27× in the
tri-component configuration.

2. Related Work

2.1 Foundational Retrieval-Augmented Generation

Retrieval-augmented generation was introduced by Lewis et al. [1] to combine
pre-trained parametric sequence-to-sequence language models with non-parametric
dense retrieval indices, allowing models to dynamically condition on external
knowledge without full fine-tuning.

2.2 Dense-Sparse Hybrid Retrieval and Reciprocal Rank Fusion

Dense semantic retrieval models (such as Sentence-Transformers [18]) map
queries and passages into continuous vector spaces to capture semantic
similarity and paraphrase. However, dense retrievers frequently suffer from
semantic drift when matching literal tokens, exact file paths, or numeric
hashes. Sparse lexical models, such as BM25 [2], rank documents based on
exact term frequency and inverse document frequency, preserving lexical
precision.

Reciprocal Rank Fusion (RRF) [3] provides a robust, score-agnostic method
for combining the ranked outputs of dense and sparse retrievers without
requiring score normalization. Recent benchmarks across heterogeneous
documents confirm that BM25 remains highly competitive for exact and
numerical retrieval tasks [4].

2.3 Graph-Augmented RAG and Metadata Traversal

Graph-based RAG architectures represent domain entities and their
relationships as knowledge graphs to facilitate multi-hop reasoning and
global context summarization [5]--[7]. In digital forensics, filesystem
trees and registry hierarchies naturally form graph-like structures
(containment, ownership, execution).

However, graph-based RAG systems often face practical challenges: graph
extraction can be noisy, graph traversals can retrieve neighbor nodes that
expand context size, and graph queries introduce additional computational
latency [6]. This paper directly evaluates whether an in-memory graph
traversal delivers empirical benefits over flat dense-sparse retrieval on
forensic disk images.

2.4 Adaptive Query Routing and RAG Evaluation

Adaptive query routing systems classify incoming user queries to select
optimal retrieval backends [8]--[10]. In our evaluation, an LLM-based router
distinguishes between semantic, lexical, and relational intents.

For evaluation, automated LLM-as-a-judge frameworks (e.g., ARES [11], RAGAs
[12]) are widely used. To ensure evaluation rigor, our benchmark employs
deterministic subpath normalization and regex matching for exact identifier
and summary queries, and an explicit, factual proposition entailment judge
evaluated against an independent human audit for relational queries.

2.5 LLM Applications in Digital Forensics

Recent studies have explored local LLMs for forensic report generation,
timeline analysis, and artifact summarization [13]--[16]. Our work builds
on this foundation by benchmarking retrieval architectures on parsed forensic report corpora derived from complete disk images.

3. System Architecture and Methodology


| Term                                 | Meaning                                                                                                             |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| Query tier                           | Benchmark task category: Tier 1, 2, or 3                                                                            |
| Router intent                        | Runtime routing decision: GRAPH, VECTOR, or HYBRID                                                                  |
| Answer ground truth                  | Expected factual answer/value                                                                                       |
| Annotated benchmark-target chunk set | Pre-annotated chunks judged sufficient to support the benchmark query; not necessarily exhaustive                   |
| Annotated-Target Retrieval Coverage (Hit@5) | Whether at least one annotated benchmark-target chunk appears in the top five retrieved chunks                      |
| End-to-end accuracy                  | Binary benchmark correctness: deterministic matching for Tiers 1–2 and proposition-entailment acceptance for Tier 3 |

3.1 End-to-End System Configurations

**Important interpretation note.** The configurations are end-to-end backend-availability variants rather than strictly isolated component ablations. Because the same router determines which backend is invoked, enabling or disabling a backend can change the execution path for a query through deterministic fallback.

The evaluation pipeline compares four distinct end-to-end system
configurations within a unified RAG framework:

|                   | Graph Disabled             | Graph Enabled               |
| ----------------- | -------------------------- | --------------------------- |
| **BM25 Disabled** | **Config A: Dense Only**   | **Config C: Dense + Graph** |
| **BM25 Enabled**  | **Config B: Dense + BM25** | **Config D: All Backends**  |

**Interpretation of Configuration Comparisons.** The four configurations represent end-to-end backend-availability variants rather than isolated component ablations. The same query router is used across configurations, and disabling a requested backend can trigger deterministic fallback behavior. Consequently, enabling BM25 or graph retrieval can alter the runtime execution path for a query. Observed differences between configurations therefore characterize the performance of the complete configurations under the shared routing and fallback policy and should not be interpreted as isolated causal effects of individual retrieval components.

- **Config A (Dense Only):** Dense vector retrieval using Chroma [19].
- **Config B (BM25-Enabled Hybrid):** Hybrid dense-sparse retrieval with Reciprocal Rank Fusion (RRF). Because the shared router can assign queries to GRAPH, VECTOR, or HYBRID intent, enabling BM25 does not guarantee that BM25 participates in every query. When the router assigns a query to VECTOR (or HYBRID) intent, the top-20 dense and top-20 BM25 candidates are fused using RRF. When a query is routed to GRAPH while graph retrieval is disabled, the request falls back to dense vector retrieval. Consequently, Config B is an end-to-end backend-availability configuration rather than a uniform per-query BM25 intervention.
- Config C (Graph-Enabled): Dense vector retrieval augmented with in-memory
  NetworkX graph traversal when routed to relational intents.
- **Config D (All Backends):** Full end-to-end pipeline in which dense retrieval, BM25 retrieval, and graph traversal are available to the LLM query router. The router determines the retrieval path for each query; therefore, the presence of a backend in the configuration does not imply that the backend executes for every query.



3.2 Implementation Stack and Reproducibility Parameters

The experimental pipeline was implemented in Python 3.11.8 on Apple Silicon
hardware (Apple M3 Pro, 18GB Unified Memory, macOS 14.4). All locally controlled sampling procedures and benchmark sampling used random seed 42.

Table 3.1: Complete Experimental Reproducibility Parameters

| Component / Step       | Software / Parameter    | Specification / Value                                  |
| ---------------------- | ----------------------- | ------------------------------------------------------ |
| Vector DB              | Chroma v0.4.24 [19]     | Cosine distance metric                                 |
| Embedding Model        | all-MiniLM-L6-v2 [18], [24] | SentenceTransformer, 384 dimensions                    |
| Sparse Retrieval       | rank_bm25 v0.2.2 [2]    | BM25Okapi, k1 = 1.5, b = 0.75                          |
| Candidate Pool (Dense) | Top-20 retrieved chunks | Candidate selection pool                               |
| Candidate Pool (BM25)  | Top-20 retrieved chunks | Candidate selection pool                               |
| RRF Fusion             | Reciprocal Rank Fusion  | k = 60                                                 |
| Final Context Window   | Top-5 unique chunks     | Deduplicated by chunk identifier                       |
| Graph Engine           | NetworkX v3.2.1 [20]    | Directed in-memory multigraph                          |
| Graph Traversal        | Breadth-first expansion | Fixed depth = 2 hops                                   |
| Query Router           | openai/gpt-oss-20b      | Intent routing via Groq API, temperature = 0.0         |
| Answer Generator       | openai/gpt-oss-120b     | QA synthesis via Groq API, temperature = 0.0           |
| Tier-3 Judge           | openai/gpt-oss-120b     | Proposition entailment via Groq API, temperature = 0.1 |
| Random Seed            | 42                      | Fixed across all runs                                  |

3.3 Dense Retrieval & Semantic Chunking

Forensic reports are partitioned using structural/semantic chunking:
- Overview chunk: Report-level filesystem statistics and partition tables.
- Extension statistics chunk: Frequency distribution of all file extensions.
- Artifact chunks: Individual forensic file records containing path, inode,
  size, timestamps, and SHA-256 hash prefix.
- Timeline chunks: Grouped chronological activity records.

3.4 Sparse BM25 Retrieval & RRF Fusion

Sparse lexical retrieval uses BM25Okapi. When BM25 is active, the top-20
candidates from dense retrieval and top-20 candidates from BM25 are fused
using Reciprocal Rank Fusion:

[ RRF(d) = \sum_{r \in R} \frac{1}{k + \text{rank}_r(d)} ]

where k = 60 is the smoothing constant. The top-5 deduplicated candidates
form the context provided to the LLM. Only documents appearing in either
top-20 candidate list are scored, deduplicated by unique chunk ID.

Because BM25 availability can alter the retrieval path selected by the shared router, the comparison between Config A and Config B estimates the difference between two end-to-end configurations under the fixed routing and fallback policy. It does not isolate the causal contribution of BM25 independently of routing behavior.

3.5 Structured Knowledge Graph Implementation

The forensic knowledge graph is constructed in NetworkX directly from the
parsed report objects using directed multi-relational edges:
- Jimmy Wilson E01: 5,203 nodes and 8,988 edges across relation types
  HAS_FILE, HAS_EXTENSION_COUNT, HAS_FILESYSTEM, HAS_USER, and HAS_INSTANCE. Graph node counts exceed file/chunk counts because the graph contains both file nodes and structural metadata entities such as filesystem, user, extension-count, and instance nodes.
- NPS 2008 Jean: 35,914 nodes and 66,682 edges across relation types
  HAS_FILE, HAS_EXTENSION_COUNT, HAS_FILESYSTEM, and HAS_USER.
- HeimVision K9604-W DVR: 17,427 nodes and 34,583 edges connecting the
  device root (`Device:HeimVision_K9604-W`), partition nodes (`primary (1)
  [Ext3]` and `primary (2) [FAT32]`), extension nodes, and file nodes via
  HAS_FILE, HAS_EXTENSION_COUNT, HAS_FILESYSTEM, and HAS_USER relations.

Graph Retrieval Protocol: When graph traversal is invoked, the engine
resolves entity anchors from the query, traverses adjacent edges up to a
depth of 2 hops, extracts attributes from traversed neighbor nodes and appends the resulting structural metadata to the retrieved context alongside vector-retrieved chunks.

3.6 Query Routing and Fallback Mechanics

Queries are classified using an LLM router (openai/gpt-oss-20b) into three possible intents:
- GRAPH: Aggregate counts, filesystem metadata, user accounts, and statistics.
- VECTOR: Specific file paths, hashes, histories, and event timelines.
- HYBRID: Complex forensic reasoning requiring both structural metadata and specific content. Although HYBRID was defined as a valid routing class, no benchmark queries were assigned this class in the observed evaluation runs.

The router prompt and model configuration were held fixed across all four
configurations; only backend availability differed.

**Fallback Mechanics:**

1. **Router fallback:** If router inference fails because of a network timeout or malformed output, the system falls back deterministically to VECTOR intent. This fallback is an operational recovery mechanism rather than a separately evaluated routing class.
2. **Backend fallback:** If the router requests a modality that is disabled in the active configuration, the request falls back to dense vector retrieval. When BM25 is enabled, queries routed to VECTOR intent execute a hybrid dense-sparse retrieval path, fusing BM25 candidates with dense candidates using RRF.

Observed Runtime Routing Distribution: Across the 200 canonical queries, the observed runtime routing assignments were GRAPH for 40 queries (20.0%) and VECTOR for 160 queries (80.0%); no queries were assigned HYBRID intent. On HeimVision (N=50), GRAPH was selected for 16 queries (32.0%) and VECTOR for 34 queries (68.0%); no queries were assigned HYBRID intent. (Note: The specific cross-tabulation of routing intents against query tiers, such as Tier-3, was not retained in the final evaluation logs).

The HYBRID routing class was therefore defined by the system but was not experimentally exercised by any benchmark query in the observed runs. Conclusions about HYBRID routing cannot consequently be drawn from this evaluation. Router classification accuracy was not
independently evaluated against ground-truth intent labels because routing
assignments were not retained as separate supervised targets.

3.7 Benchmark Corpora, Construction, and Validation

The benchmark comprises three distinct forensic disk image corpora:
1. Jimmy Wilson E01 (NTFS, 5,009 files, 5,032 chunks): Canonical corporate
investigation dataset from NIST CFReDS / DFRWS repository [21] (100 queries).
2. NPS 2008 Jean (NTFS, 34,788 files, 34,812 chunks): Large-scale canonical
dataset from the Digital Corpora research archive [22] (100 queries).
3. HeimVision K9604-W DVR (Linux Ext3 + FAT32, 17,418 files, 17,420 chunks. Chunk counts exceed file counts where structural overview/statistics chunks are included in addition to per-file records.):
Modern, held-out IoT surveillance device acquired in 2022 by Marshall
University Digital Forensics Research Laboratory [23] (50 queries).

3.7.1 Tier Stratification & Dataset Distribution
The benchmark tier describes the information requirement of the query, whereas router intent describes the backend selected at runtime. These labels are therefore not equivalent. For example, a Tier-3 relational query may be routed to VECTOR rather than GRAPH.

Across the complete 250-query benchmark, 55 queries were Tier 1, 135 Tier 2,
and 60 Tier 3:

Table 3.2: Query Distribution by Dataset and Tier
--------------------------------------------------------------------------------
Dataset                 Tier 1 (Summary)  Tier 2 (Exact)  Tier 3 (Relational)  Total
--------------------------------------------------------------------------------
Jimmy Wilson E01        20                55              25                   100
NPS 2008 Jean           20                55              25                   100
HeimVision K9604-W DVR  15                25              10                    50
Total                   55               135              60                   250
--------------------------------------------------------------------------------

3.7.2 Construction Protocol & Anti-Padding Validation
To prevent synthetic inflation and ensure benchmark integrity, all 250
queries were constructed under five explicit methodological constraints:
(a) Grounded Queries to Verifiable Facts: Every query is "grounded," meaning it targets an authentic, verifiable artifact extracted directly from parsed disk reports and confirmed to exist in the image metadata.
(b) Non-Templated Distinct Entities: To prevent padding the benchmark with trivial variants, automated uniqueness checks ensured every Tier-2 query targets a unique, distinct file path, inode, or hash; zero duplicate or generic paths exist.
(c) Exact Target Values: Ground truth consists of unambiguous exact strings, file sizes in bytes, integer counts, or specific entity names.
(d) Diverse Representation: Queries span various systems, user profiles, system directories, and video storage partitions.
(e) **Complete Benchmark-Target Mapping:** All 250 queries (250/250) have pre-annotated, verified benchmark-target chunk IDs indexed in Chroma [19]. These annotations define the benchmark's retrieval-target set and are not claimed to enumerate every context from which a correct answer could be inferred.

3.7.3 Held-Out Benchmark Leakage Statement
The HeimVision corpus was held out from retrieval-parameter development and
was not used to select embedding models, chunking boundaries, BM25
constants, or routing rules. Query construction and ground-truth annotation
were performed directly from authentic FTK Imager acquisition logs and
verified CSV file listings prior to evaluation.

3.7.4 Data and Code Availability
Full per-query prediction logs—including query identifiers, input text,
annotated ground-truth entities, retrieved candidate chunk IDs, raw model
generation strings, automated judge decisions, and wall-clock execution
latencies—as well as the benchmark dataset (`benchmark_dataset.json`) are
available for research reproducibility via an anonymized repository.

3.8 Generation and Evaluation Protocol

- Inference Pipeline:
  1. Query intent classification via `openai/gpt-oss-20b`.
  2. Context retrieval and RRF fusion across enabled modalities.
  3. Context-grounded answer synthesis via `openai/gpt-oss-120b` (temperature 0.0).
  Note on Generation Protocol: The verifier was applied strictly to Tier-3 queries after generation. Its verified output, including the rejection string when applicable, constituted the final answer scored in the evaluation. Tier-1 and Tier-2 queries bypassed the LLM verifier and were scored using exact deterministic string matching.

- Evaluation Protocol:
  * Tier 1 & Tier 2: Evaluated using deterministic matching rules:

Table 3.3: Deterministic Matching Rules by Query Type (Tiers 1 & 2)
--------------------------------------------------------------------------------
Query Type              Matching Logic                   Tolerance / Rule
--------------------------------------------------------------------------------
Exact File Path         Normalized subpath match         Case-insensitive, / vs \
File Hash / Inode       Exact alphanumeric token match   Word boundary regex
File Size in Bytes      Exact integer quantity           Exact numeric match
Report Counts (T1)      Exact integer quantity           Exact numeric match
File Extensions (T1)    Exact token match                Word boundary regex
Relational Claims (T3)  LLM Proposition Judge            Binary entailment (Y/N)
--------------------------------------------------------------------------------

  * Tier 3: Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions (accuracy denotes binary acceptance by the proposition-entailment judge) (accepting valid
    factual entailments, rejecting missing information claims or wrong
    entities).

- Human Audit Calibration: To evaluate potential model-family bias of the
  automated judge, an equal-allocation stratified sample of 30 predictions, comprising 10 predictions from each tier (10 randomly selected
  from each tier using random seed 42) was audited by a human evaluator with
  configuration identities blinded.

Table 3.4: Human Audit vs. Automated Judge Confusion Matrix (N = 30)
--------------------------------------------------------------------------------
                                Judge Correct (1)  Judge Incorrect (0)  Total
--------------------------------------------------------------------------------
Human Evaluator Correct (1)     16                 1                    17
Human Evaluator Incorrect (0)    1                 12                   13
Total                           17                 13                   30
--------------------------------------------------------------------------------

  From Table 3.4:
  - Observed Agreement Po = (16 + 12) / 30 = 28 / 30 = 93.33% (0.9333).
  - Expected Agreement by Chance Pe = ((17/30)*(17/30)) + ((13/30)*(13/30))
    = (0.5667 * 0.5667) + (0.4333 * 0.4333) = 0.3211 + 0.1878 = 0.5089.
  - Cohen's Kappa κ = (0.9333 - 0.5089) / (1.0 - 0.5089) = 0.4244 / 0.4911
    = 0.864.
  The observed agreement was 93.33%, with Cohen's κ = 0.864, indicating substantial agreement in this 30-prediction calibration sample. Because the sample was designed for calibration rather than population-level reliability estimation, this result should not be interpreted as a general estimate of judge reliability.

3.9 Annotated-Target Retrieval Coverage (Hit@5)

Candidate evidence retrieval measures whether at least one pre-annotated benchmark-target chunk appears among the five highest-ranked retrieved chunks. These annotations define the retrieval targets used for benchmark evaluation but are not claimed to enumerate every context from which a correct answer could potentially be inferred:

[ Hit@5(q) = \begin{cases} 1, & R_5(q) \cap G(q) \neq \emptyset \\ 0, & \text{otherwise} \end{cases} ]

where R_5(q) is the set of 5 retrieved chunk identifiers and G(q) is the set
of ground-truth supporting chunk identifiers for query q. Overall Hit@5 is
the mean over all N queries:

[ Hit@5 = \frac{1}{N} \sum_{q=1}^{N} Hit@5(q) ]

**Relationship to End-to-End Accuracy.** Hit@5 and end-to-end answer accuracy measure different stages of the pipeline and are not expected to form an upper- or lower-bound relationship. Hit@5 evaluates whether a pre-annotated benchmark-target chunk was retrieved. End-to-end accuracy evaluates whether the final generated answer satisfies the benchmark's correctness criterion. A query may receive a correct answer without retrieving an annotated target chunk if another retrieved chunk contains sufficient evidence to support the answer. Conversely, retrieval of an annotated target chunk does not guarantee a correct final answer because generation, extraction, or verification may still fail. Accordingly, differences between Hit@5 and answer accuracy should not be interpreted directly as retrieval or generation error rates without additional per-query failure analysis.

3.10 Statistical Analysis & Multiplicity Control

Primary Pre-specified Hypothesis Test: **H1:** On the canonical 200-query benchmark, Config B will produce a higher paired correctness rate than Config A.

This primary hypothesis (Canonical Config A vs. Config B overall, N = 200) was designated a priori and evaluated independently at α = 0.05 using the exact two-sided McNemar test to evaluate the paired binary outcomes. Because each query was evaluated by both configurations, correctness outcomes were paired at the query level. This primary test was not multiplicity-adjusted.

Prespecified Secondary Testing Family: To control the family-wise error rate
across all secondary dataset and tier-specific contrasts (m = 7), p-values
were adjusted using the Holm-Bonferroni procedure calculated from exact
unrounded binomial probabilities:
1. HeimVision A vs. B Overall (N=50, raw p = 0.000061, Holm-adjusted p-value = 0.0004)
2. HeimVision A vs. D Overall (N=50, raw p = 0.000244, Holm-adjusted p-value = 0.0015)
3. HeimVision Tier-1 A vs. B (N=15, raw p = 0.003906, Holm-adjusted p-value = 0.0195)
4. Canonical A vs. D Overall (N=200, raw p = 0.041389, Holm-adjusted p-value = 0.1656)
5. Canonical Tier-1 A vs. B (N=40, raw p = 0.125000, Holm-adjusted p-value = 0.3750)
6. HeimVision Tier-2 A vs. B (N=25, raw p = 0.125000, Holm-adjusted p-value = 0.3750)
7. Canonical A vs. C Overall (N=200, raw p = 1.000000, Holm-adjusted p-value = 1.0000)

Confidence intervals for individual binomial proportions are computed using
the Wilson score method [17] with 95% coverage.

Non-Dominated Frontier Definition: In a multi-objective space evaluating accuracy
(to be maximized) and mean latency (to be minimized), a retrieval
configuration X is dominated by configuration Y if Y achieves at
least equal accuracy and lower or equal latency, with strictly better
performance in at least one objective. A configuration is non-dominated
(non-dominated) if no other evaluated configuration dominates it.

4. Experimental Results

4.1 Canonical Benchmark Performance (N = 200)

Table 4.1: Canonical Benchmark Accuracy by Tier (N = 200)
--------------------------------------------------------------------------------------------------------
Configuration        Tier 1 (N=40)    Tier 2 (N=110)   Tier 3 (N=50)    Overall (N=200)   vs. Config A (Unadj p)  vs. Config A (Holm-adjusted p)
--------------------------------------------------------------------------------------------------------
Config A (Dense)     57.5% [42.2,71.5] 47.3% [38.2,56.5] 52.0% [38.5,65.2] 50.5% [43.6,57.3]  —                       —
Config B (+BM25)     70.0% [54.6,81.9] 50.9% [41.7,60.1] 60.0% [46.2,72.4] 57.0% [50.1,63.7]  p = 0.0072 ** (Primary) p = 0.0072 ** (Primary)
Config C (+Graph)    57.5% [42.2,71.5] 47.3% [38.2,56.5] 50.0% [36.6,63.4] 50.0% [43.2,56.8]  p = 1.0000              p = 1.0000
Config D (All Backends)  70.0% [54.6,81.9] 50.0% [40.8,59.2] 56.0% [42.3,68.8] 55.5% [48.6,62.2]  p = 0.0414 *            p = 0.1656 (ns)
--------------------------------------------------------------------------------------------------------

Table 4.2: Per-Dataset Final QA Accuracy Breakdown (N = 250)
--------------------------------------------------------------------------------------------------------
Corpus & Scale (Chunks)     Config A (Dense)  Config B (+BM25)  Config C (+Graph) Config D (All Backends)  Config B Diff
--------------------------------------------------------------------------------------------------------
Jimmy Wilson E01 (5,032)    52.0% (52/100)    54.0% (54/100)    52.0% (52/100)    53.0% (53/100)       +2.0 pp
NPS 2008 Jean (34,812)      49.0% (49/100)    60.0% (60/100)    48.0% (48/100)    58.0% (58/100)      +11.0 pp
HeimVision DVR (17,420)     12.0% (6/50)      42.0% (21/50)     12.0% (6/50)      38.0% (19/50)       +30.0 pp
Overall Benchmark (57,264)  42.8% (107/250)   54.0% (135/250)   42.4% (106/250)   52.0% (130/250)     +11.2 pp
--------------------------------------------------------------------------------------------------------

4.2 Statistical Significance of Hybrid Retrieval (Config A vs. Config B)

Across the canonical 200 queries, Config B achieved 114 correct answers (57.0%), compared with 101 (50.5%) for Config A. The paired contingency table is:

                         Config B Correct   Config B Incorrect     Total

Config A Correct                     97                    4        101
Config A Incorrect                   17                   82         99
Total                               114                   86        200

Among the 21 discordant query pairs, Config B was correct when Config A was incorrect on 17 queries, whereas Config A was correct when Config B was incorrect on 4 queries.

For the primary Config A versus Config B comparison, let $b=17$ denote queries for which Config A was incorrect and Config B was correct, and let $c=4$ denote queries for which Config A was correct and Config B was incorrect. The total number of discordant pairs is therefore $b+c=21$.

The exact two-sided McNemar test using the binomial distribution yields:

$$
p = 2P[X\leq \min(b,c)], \qquad X\sim Binomial(21,0.5)
$$

and:

$$
p=0.0072.
$$

The result provides evidence that the BM25-enabled configuration achieved a statistically significant improvement over Dense Only on the pre-specified canonical benchmark.

4.3 Configuration Comparisons and Paired Discordant Analysis

Table 4.3: Paired Discordant Outcomes and Exact Statistical Inference

| Comparison            | Dataset / Scope          | A correct, B incorrect | A incorrect, B correct | Discordant | Exact two-sided p | Holm-adjusted p |
| --------------------- | ------------------------ | ---------------------: | ---------------------: | ---------: | ----------------: | --------------: |
| Config A vs. Config B | Canonical (N=200)        |                      4 |                     17 |         21 |            0.0072 |         0.0072* |
| Config A vs. Config C | Canonical (N=200)        |                      1 |                      0 |          1 |            1.0000 |          1.0000 |
| Config A vs. Config D | Canonical (N=200)        |                      5 |                     15 |         20 |            0.0414 |          0.1656 |
| Config B vs. Config D | Canonical (N=200)        |                      3 |                      0 |          3 |            0.2500 |               — |
| Config A vs. Config B | HeimVision (N=50)        |                      0 |                     15 |         15 |          6.1×10⁻⁵ |          0.0004 |
| Config A vs. Config C | HeimVision (N=50)        |                      0 |                      0 |          0 |            1.0000 |               — |
| Config A vs. Config D | HeimVision (N=50)        |                      0 |                     13 |         13 |            0.0002 |          0.0015 |
| Config B vs. Config D | HeimVision (N=50)        |                      2 |                      0 |          2 |            0.5000 |               — |
| Config A vs. Config B | HeimVision Tier 1 (N=15) |                      0 |                      9 |          9 |            0.0039 |          0.0195 |
| Config A vs. Config B | Canonical Tier 1 (N=40)  |                      1 |                      6 |          7 |            0.1250 |          0.3750 |
| Config A vs. Config B | Canonical Tier 3 (N=50)  |                      2 |                      6 |          8 |       Descriptive |               — |

4.3.1 System-Level Contrasts
Because backend availability can alter router-selected execution paths, factorial-style contrasts between configuration groups are not interpreted as isolated component effects. The primary inferential comparison is the pre-specified paired Config A versus Config B comparison on the canonical benchmark; other configuration comparisons are reported descriptively or as pre-specified secondary tests where applicable.

4.3.2 Tier-2 Routing Note
Config D scored 55/110 compared with 56/110 for Config B on Tier 2. The configurations differed on one observed Tier-2 query, `NPS-T2-51`, for which the shared router assigned GRAPH intent and Config D therefore invoked graph retrieval. This illustrates how backend availability can alter execution paths even when the same router is used.

4.4 Held-Out IoT Dataset Performance: HeimVision K9604-W (N = 50)

Config A and Config C produced identical aggregate accuracy on HeimVision (12.0%), although this equality reflects the observed predictions and does not imply that graph retrieval was unused in Config C. The held-out HeimVision dataset provides an evaluation on a previously held-out IoT surveillance-device corpus spanning Linux Ext3 and FAT32 without corpus-specific selection of the embedding model, chunking boundaries, BM25 parameters, or routing rules:

Table 4.4: Held-Out HeimVision Benchmark Accuracy by Tier (N = 50)
--------------------------------------------------------------------------------------------------------
Configuration        Tier 1 (N=15)    Tier 2 (N=25)    Tier 3 (N=10)    Overall (N=50)    vs. Config A (Unadj p)  vs. Config A (Holm-adjusted p)
--------------------------------------------------------------------------------------------------------
Config A (Dense)      6.7% [0.012,0.298] 12.0% [0.042,0.300] 20.0% [0.057,0.510] 12.0% [0.056,0.238]  —                       —
Config B (+BM25)     66.7% [0.417,0.848] 28.0% [0.143,0.476] 40.0% [0.168,0.687] 42.0% [0.294,0.558]  p = 6.1 × 10⁻⁵ ***      p = 0.0004 ***
Config C (+Graph)     6.7% [0.012,0.298] 12.0% [0.042,0.300] 20.0% [0.057,0.510] 12.0% [0.056,0.238]  p = 1.0000              p = 1.0000
Config D (All Backends)  60.0% [0.357,0.802] 28.0% [0.143,0.476] 30.0% [0.108,0.603] 38.0% [0.259,0.518]  p = 0.0002 ***          p = 0.0015 ***
--------------------------------------------------------------------------------------------------------

On this held-out corpus:
1. Dense Only achieves 12.0% overall (6.7% on summary queries).
2. In the paired discordant outcomes, there were 15 discordant pairs favoring
Config B and 0 favoring Config A, yielding an exact two-sided McNemar probability of:

$$
p=2(0.5)^{15}=6.10\times10^{-5}.
$$

The Holm-adjusted p-value was 0.0004. On Tier 1 summary queries, the BM25-enabled configuration achieved 66.7% versus 6.7% for Dense Only (9
discordant pairs favoring B, 0 favoring A; unadjusted p-value = 0.0039, Holm-adjusted
p = 0.0195).
3. On Tier 3 relational queries (N=10), Config D achieved 30.0% versus 40.0% for Config B; this difference is descriptive because the two configurations can invoke different retrieval paths under the shared router.

4.5 Annotated-Target Retrieval Coverage (Hit@5)

Table 4.5: Annotated-Target Retrieval Coverage (Hit@5)
--------------------------------------------------------------------------------
Dataset                 Config A: Dense   Config B: +BM25   Config C: +Graph  Config D: Tri-Comp
--------------------------------------------------------------------------------
Jimmy Wilson (N=100)    46.00%            47.00%            46.00%            47.00%
NPS Jean (N=100)        42.00%            51.00%            42.00%            51.00%
HeimVision DVR (N=50)   18.00%            46.00%            18.00%            46.00%
Overall Benchmark (N=250) 38.80%          48.40%            38.80%            48.40%
--------------------------------------------------------------------------------

On the 17,420-chunk HeimVision corpus, the BM25-enabled configuration achieved higher Hit@5 than Dense Only, although the configuration remained subject to the shared router and its fallback mechanics. On HeimVision, Hit@5 increased from 18.00% to 46.00% (+28.00 pp). Across all 250 queries, the BM25-enabled configuration achieved a Hit@5 of 48.40%, up from 38.80% (+9.60 pp).

4.6 Latency Profiling and Trade-Off Analysis

Latency was benchmarked per query over complete sequential execution on an NVIDIA A100 GPU cluster. Latency differences were evaluated descriptively; formal statistical tests for latency differences were not pre-specified and are not reported.
Apple Silicon hardware. Measured time represents wall-clock duration from
query submission to answer synthesis ($t_{\text{end}} - t_{\text{start}}$),
including local embedding generation, vector and BM25 retrieval, NetworkX
graph extraction, network roundtrip to the Groq API endpoint, and LLM answer
synthesis (with models and indices pre-loaded in memory).

Table 4.6: Wall-Clock Latency Profiles (Mean ± SD and Median [IQR])
--------------------------------------------------------------------------------------------------------
Dataset & Config     Mean Latency    Std Dev    Median Latency [IQR]       Multiplier  Accuracy  Dominance Status
--------------------------------------------------------------------------------------------------------
Canonical (N=200)
  Config A (Dense)   0.89 s          0.42 s     0.79 s [0.65 s, 1.00 s]    1.00×       50.5%     Non-dominated (Fastest) ★
  Config B (+BM25)   0.98 s          0.41 s     0.92 s [0.75 s, 1.09 s]    1.10×       57.0%     Non-dominated (Highest Accuracy) ★
  Config C (+Graph)  1.29 s          0.55 s     1.16 s [0.93 s, 1.47 s]    1.45×       50.0%     Dominated (by A, B)
  Config D (All Backends)     2.02 s          0.87 s     1.82 s [1.37 s, 2.52 s]    2.27×       55.5%     Dominated (by B)

HeimVision (N=50)
  Config A (Dense)   0.83 s          0.89 s     0.63 s [0.55 s, 0.82 s]    1.00×       12.0%     Non-dominated (Fastest) ★
  Config B (+BM25)   0.93 s          0.75 s     0.73 s [0.61 s, 0.91 s]    1.12×       42.0%     Non-dominated (Highest Accuracy) ★
  Config C (+Graph)  1.21 s          0.45 s     1.03 s [0.91 s, 1.42 s]    1.46×       12.0%     Dominated (by A, B)
  Config D (All Backends)     1.73 s          0.68 s     1.61 s [1.27 s, 1.95 s]    2.08×       38.0%     Dominated (by B)
--------------------------------------------------------------------------------------------------------

Trade-Off Analysis: In multi-objective terms, both Config A (fastest) and
Config B (highest accuracy) define the non-dominated frontier.
Config B provides the most favorable trade-off: it achieves a +6.5 pp
(canonical) to +30.0 pp (HeimVision) accuracy gain over Config A while increasing measured mean end-to-end latency by approximately 10%–12%. In contrast, Config C is dominated by both A
and B (lower accuracy and higher latency), and Config D is dominated by B
(lower accuracy and 2.08×--2.27× higher latency).

5. Discussion

5.1 Performance of the BM25-Enabled Configuration Across Corpus Scales

The BM25-enabled configuration outperformed Dense Only by 2.0 percentage points on Jimmy Wilson, 11.0 percentage points on NPS Jean, and 30.0 percentage points on HeimVision. The magnitude of the observed difference therefore varied substantially across corpora.

Dense retrieval performed relatively competitively on the approximately 5,000-chunk Jimmy Wilson corpus, whereas larger corpora showed larger observed differences between the Dense Only and BM25-enabled configurations. One possible explanation is that larger corpora contain more lexically similar and semantically related forensic records, increasing the difficulty of retrieving records containing rare identifiers using semantic similarity alone. However, this mechanism was not directly measured in the present study and therefore remains a hypothesis rather than an established causal explanation.

BM25 uses exact token statistics and can preserve lexical signals such as filenames, paths, hexadecimal identifiers, and numerical values. The observed increases in Hit@5 on NPS Jean (+9.0 percentage points) and HeimVision (+28.0 percentage points) are consistent with BM25 availability improving retrieval coverage for such lexical signals. Because the configurations also share routing and fallback behavior, these observations characterize the BM25-enabled configuration rather than an isolated causal effect of BM25.

5.2 Evaluating Graph Retrieval Availability and Context Integration

In the evaluated implementation, making graph retrieval available did not demonstrate an accuracy advantage over the corresponding non-graph configurations and introduced substantial latency overhead. Config C achieved 50.0% accuracy on the canonical benchmark compared with 50.5% for Config A, while Config D achieved 55.5% compared with 57.0% for Config B. On HeimVision, Config C and Config A both achieved 12.0%, while Config D achieved 38.0% compared with 42.0% for Config B.

These results should be interpreted specifically within the evaluated graph construction, routing, traversal, and context-integration design. They do not establish that graph retrieval is ineffective for digital forensic question answering generally.

One possible explanation is context dilution, whereby structurally related nodes introduced through traversal compete with directly relevant evidence within the fixed context budget. However, context composition, evidence salience, and graph-induced distraction were not directly measured and therefore this explanation remains speculative.

The structural chunking strategy used in this study also places several locally related attributes—such as file path, owner, inode, and hash—within individual artifact chunks. Consequently, some relational questions may not require explicit graph traversal. Future experiments should isolate graph construction, traversal depth, context selection, and routing decisions to determine under which conditions graph retrieval provides measurable benefit.

5.3 Retrieval Coverage and Downstream Answer Accuracy

Candidate evidence retrieval and final answer generation represent distinct operational stages. Across the 250-query benchmark, the BM25-enabled configuration achieved 48.4% Hit@5 compared with 38.8% for Dense Only, while end-to-end accuracy was 54.0% compared with 42.8%, respectively.

These metrics should not be interpreted as direct estimates of retrieval and generation failure rates. A Hit@5 miss does not necessarily imply that the generator lacked sufficient evidence, because a non-annotated chunk may contain information sufficient to answer the query. Conversely, a Hit@5 hit does not guarantee a correct answer because the generation or extraction stage may still fail.

To illustrate this, we calculated conditional accuracy on the canonical subset ($N=200$). When the BM25-enabled configuration successfully retrieved an annotated target chunk ($Hit@5=1$), the final generated answer was correct only 84.7% of the time, indicating generation or extraction failures despite sufficient context. When it failed to retrieve an annotated target ($Hit@5=0$), the generated answer was still correct 30.4% of the time, demonstrating that the LLM successfully extracted answers from other semantically relevant chunks outside the exhaustive ground-truth set.

Accordingly, the observed difference between Hit@5 and final accuracy motivates a more granular per-query error analysis separating (1) retrieval-target misses, (2) retrieval of sufficient but non-annotated evidence, (3) generation or extraction errors despite sufficient context, and (4) verification failures. Such an analysis is outside the scope of the present benchmark.

5.4 Operational Recommendations for Forensic AI

1. **Use BM25-enabled dense-sparse retrieval with RRF as a strong baseline for forensic disk-image QA, while validating performance on the target corpus and workload.**
2. **Do not assume that graph augmentation improves forensic QA.** In the evaluated implementation, graph-enabled configurations increased latency without demonstrating an accuracy advantage.
3. **Preserve locally relevant relational metadata through structural chunking where possible**, particularly when common forensic questions can be answered from individual artifact records without multi-hop graph traversal.

6. Limitations

6.1 Human Audit Calibration Limitation

These results provide calibration evidence but should not be interpreted as a population-level estimate of judge reliability.

6.2 Small Subtier Sample Sizes on HeimVision

While the overall HeimVision dataset comprises 50 queries across 17,420
chunks, individual subtiers contain smaller sample sizes (e.g., Tier 3
relational queries, N = 10), resulting in wider 95% Wilson confidence
intervals ([0.057, 0.510] for Dense; [0.168, 0.687] for BM25). While the
overall A-vs-B comparison achieves strong significance (p = 6.1 × 10⁻⁵),
subtier findings should be interpreted with appropriate caution.

6.3 Single-Vendor IoT Scope

The held-out evaluation was conducted on a single IoT surveillance device
(HeimVision K9604-W DVR). Although this provides an held-out
test across Linux Ext3 and FAT32 filesystems, future work should expand
evaluations across multiple IoT vendors, mobile devices (Android/iOS),
and cloud infrastructure logs.

6.4 Judge Reliability and Self-Evaluation Risk

The generation model and the Tier-3 proposition entailment judge both
utilized the `openai/gpt-oss-120b` architecture. Although automated LLM
judges are widely established in RAG benchmarking [11], [12], because both generation and Tier-3 evaluation used the same `openai/gpt-oss-120b` model family, correlated model behavior may introduce evaluation bias. In our study,
this risk was mitigated by using deterministic string and regex matching for
Tiers 1 and 2 (representing 76% of all queries) and evaluating the Tier-3
judge against an independent human audit (The audit showed 93.3% observed agreement and Cohen's κ = 0.864).

6.5 Public Corpus Leakage Risk

The canonical corpora (Jimmy Wilson and NPS Jean) are well-known public
forensic images. While the held-out HeimVision dataset addresses
training-data contamination for IoT evidence, potential prior exposure or memorization effects on canonical datasets cannot be completely ruled out.

6.6 Router Evaluation Scope

Our evaluation benchmarked complete retrieval configurations under a shared
open-weights router (openai/gpt-oss-20b). The study evaluated end-to-end
pipeline performance rather than isolating routing accuracy independently
from backend retrieval effectiveness.

6.7 Unexercised HYBRID Routing Class

The benchmark implementation defined a HYBRID intent class for complex queries requiring both structural metadata and specific artifact content. However, the `openai/gpt-oss-20b` router did not assign this intent to any of the 250 evaluated queries. Consequently, the performance of the system under HYBRID routing intent remains unexercised and cannot be characterized by this study.

7. Conclusion

This study presented an empirical evaluation of dense-only, BM25-enabled, graph-enabled, and all-backend retrieval configurations for digital forensic question answering across 250 grounded queries from three forensic disk-image corpora.

First, the BM25-enabled configuration achieved higher end-to-end accuracy than Dense Only on the pre-specified 200-query canonical benchmark, increasing accuracy from 50.5% to 57.0%. The paired difference favored Config B and was statistically significant under the exact two-sided McNemar test (p = 0.0072). The same configuration achieved a larger improvement on the held-out HeimVision corpus, increasing accuracy from 12.0% to 42.0% (Holm-adjusted p-value = 0.0004).

Second, the BM25-enabled configuration also improved candidate-evidence coverage, increasing Hit@5 from 38.8% to 48.4% across the full benchmark and from 18.0% to 46.0% on HeimVision. These results indicate that lexical retrieval can be valuable for forensic workloads containing exact paths, identifiers, hashes, filenames, and other corpus-specific lexical signals.

Third, graph-enabled configurations did not demonstrate an accuracy advantage in the evaluated implementation. The graph-enabled configurations required higher measured latency, with the graph-only augmentation configuration requiring approximately 1.45×–1.46× the Dense Only latency and the all-backend configuration requiring approximately 2.08×–2.27×. These results characterize the specific graph construction, traversal, routing, and context-integration design evaluated here rather than graph retrieval as a general technique.

Finally, the observed accuracy–latency frontier consisted of Dense Only as the fastest configuration and the BM25-enabled configuration as the highest-accuracy configuration. Under the evaluated workload, the BM25-enabled configuration therefore provided the strongest observed accuracy–latency trade-off in the evaluated workload, while graph augmentation warrants further investigation with improved graph construction, routing, and context-integration strategies.



Appendix A. LLM Prompts and Routing Implementations

A.1 Tier-3 Verification Prompt
To detect and reject unsupported claims in multi-hop answers, Tier-3 outputs were evaluated using a proposition-entailment judge (temperature=0.1). The exact prompt template is:

The verification prompt was executed via the Groq API using the `openai/gpt-oss-120b` identifier with the following reproducibility parameters:
- Temperature: `0.1` (fixed across all Tier-3 evaluations)
- Max tokens: `4000`
- Response parsing: The verifier output was checked for the rejection string using the pre-specified substring rule.
- Any `<think>` reasoning tokens generated by the model are automatically stripped before final string comparison.


```text
You are a fact-checker for forensic analysis reports.

Context:
{context_text}

Generated Answer:
{answer}

Original Question:
{query}

Your job is to ensure the Generated Answer is fully supported by the Context.
CRITICAL RULE: If the Generated Answer contains hallucinated facts, guesses, or information not explicitly present in the Context, you MUST reject it entirely.
If you reject it, your output MUST be EXACTLY this string: "The report does not contain this information." Do not explain why. Do not apologize. Just output that exact string.
If the Generated Answer is supported by the Context, you may output the Generated Answer as is, or correct minor inaccuracies if necessary. DO NOT output <think> reasoning.

Verified Answer:
```



## A.2 Router Classification Prompt

The LLM intent router (openai/gpt-oss-20b) determines which retrieval backend to invoke. The prompt uses a zero-temperature (T=0.0) deterministic setting:

```text
You are a forensic RAG query router. Classify the query into EXACTLY ONE of:

GRAPH  — Use when the query asks for:
         - Aggregate counts/totals (how many files, how many users, how many deleted)
         - File system metadata (filesystem type, block size, partition info)
         - User accounts or ownership lists (all users, who owns files)
         - Encryption statistics (total encrypted items)
         - File extension statistics or top file types
         - Network artifact counts
         Examples: "How many files exist?", "List all user accounts",
                   "What is the filesystem?", "How many encrypted items?"

VECTOR — Use when the query asks for:
         - Specific file paths, names, or locations
         - Specific SHA-256 hashes or timestamps for a named file
         - Browser/internet history content
         - Whether a specific named file or artifact exists ("is there a file named X?")
         - Whether a specific feature exists ("does the system have temp files?", "are there image files?")
         - Timeline of specific events
         Examples: "What is the SHA-256 of ntuser.dat?", "What folder is Notepad.lnk in?",
                   "Are there any image files?", "Does the system have temporary internet files?",
                   "Did anyone access watux.exe?"

HYBRID — Use when the query requires BOTH structural metadata AND specific artifact content
         for complex forensic reasoning or evidence correlation.
         Examples: "What evidence suggests the user was hiding data?",
                   "Reconstruct the timeline of suspicious activity"

Respond with ONLY the single word: GRAPH, VECTOR, or HYBRID. No explanation.
```

**Note:** Router intent is a runtime retrieval decision and is independent of the benchmark's Tier-1/Tier-2/Tier-3 labels.

## A.3 QA Generation System Prompt

The final answer synthesis (openai/gpt-oss-120b) operates at zero temperature (T=0.0) with the following system instruction:

```text
You are a strict, factual digital forensics AI assistant. Your goal is to answer the user's query based ONLY on the provided Context.

CRITICAL RULES:
1. NO EXTERNAL KNOWLEDGE. If the answer is not in the Context, say "The provided context does not contain information to answer this."
2. CITE EVIDENCE. If the Context contains specific file paths, timestamps, or metadata, include them exactly as written.
3. BE CONCISE. Answer the question directly without unnecessary conversational filler. Do not start with "Based on the context..."
4. For counting queries ("how many"), provide the exact number supported by the context. List individual items only when explicitly requested or when doing so does not introduce unsupported information.
```

References

[1] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal,
H. Küttler, M. Lewis, W. Yih, T. Rocktäschel, S. Riedel, and D. Kiela,
"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," in
Proc. Advances in Neural Information Processing Systems (NeurIPS), vol. 33,
pp. 9459--9474, 2020.

[2] S. Robertson and H. Zaragoza, "The Probabilistic Relevance
Framework: BM25 and Beyond," Foundations and Trends in Information
Retrieval, vol. 3, no. 4, pp. 333--389, 2009.

[3] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, "Reciprocal Rank
Fusion Outperforms Condorcet and Individual Rank Learning Methods," in
Proc. SIGIR, 2009, pp. 758--759.

[4] M. Akarsu, R. K. Karaman, and C. Mierbach, "From BM25 to
Corrective RAG: Benchmarking Retrieval Strategies for Text-and-Table
Documents," arXiv preprint arXiv:2604.01733, 2026.

[5] D. Edge et al., "From Local to Global: A Graph RAG Approach to
Query-Focused Summarization," arXiv preprint arXiv:2404.16130, 2024.

[6] B. Peng, Y. Zhu, Y. Liu, X. Bo, H. Shi, C. Hong, Y. Zhang, and
S. Tang, "Graph Retrieval-Augmented Generation: A Survey," arXiv
preprint arXiv:2408.08921, 2024.

[7] M. Poliakov and N. Shvai, "Multi-Meta-RAG: Improving RAG for
Multi-Hop Queries Using Database Filtering with LLM-Extracted Metadata,"
arXiv preprint arXiv:2406.13213, 2024.

[8] J. Huang, Y. Chen, et al., "Layered Query Retrieval: An Adaptive
Framework for Retrieval-Augmented Generation in Complex Question
Answering for Large Language Models," Applied Sciences, vol. 14,
no. 23, art. 11014, 2024.

[9] A. Hashmi, "Adaptive Query Routing: A Tier-Based Framework for
Hybrid Retrieval Across Financial, Legal, and Medical Documents," arXiv
preprint arXiv:2604.14222, 2026.

[10] Y. Guo, M. Su, S. Guan, Z. Sun, X. Jin, J. Guo, and X. Cheng,
"RouteRAG: Efficient Retrieval-Augmented Generation from Text and Graph
via Reinforcement Learning," in Findings of the Association for Computational Linguistics: ACL 2026, 2026.

[11] J. Saad-Falcon, O. Khattab, C. Potts, and M. Zaharia, "ARES: An
Automated Evaluation Framework for Retrieval-Augmented Generation
Systems," in Proc. NAACL, 2024.

[12] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, "RAGAs:
Automated Evaluation of Retrieval Augmented Generation," in Proc. 18th
EACL, System Demonstrations, 2024, pp. 150--158.

[13] B. Sharma, J. Ghawaly, K. McCleary, A. M. Webb, and I. Baggili,
"ForensicLLM: A Local Large Language Model for Digital Forensics,"
Forensic Science International: Digital Investigation, vol. 52,
art. 301872, DFRWS EU, 2025.

[14] F. Y. Loumachi, M. C. Ghanem, and M. A. Ferrag, "GenDFIR:
Advancing Cyber Incident Timeline Analysis Through Retrieval-Augmented
Generation and Large Language Models," arXiv preprint
arXiv:2409.02572, 2024.

[15] M. Chernyshev, Z. Baig, N. Syed, R. Doss, and M. Shore,
"LLM-Assisted Digital Forensic Investigations of Prompt Injection
Attacks: Evidence Analysis and Representation," in Proc. EAI ICDF2C,
2025.

[16] Y. Chakir and I. Lahsen-Cherif, "ForensicsData: A Digital
Forensics Dataset for Large Language Models," in Proc. WiMob, 2025
(also arXiv preprint arXiv:2509.05331).

[17] E. B. Wilson, "Probable Inference, the Law of Succession, and
Statistical Inference," Journal of the American Statistical Association,
vol. 22, no. 158, pp. 209--212, 1927.

[18] N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings
using Siamese BERT-Networks," in Proc. EMNLP-IJCNLP, 2019, pp. 3982--3992.

[19] Chroma Core, "Chroma: The AI-native open-source embedding database," Software Documentation, 2023. [Online]. Available: https://docs.trychroma.com/

[20] A. A. Hagberg, D. A. Schult, and P. J. Swart, "Exploring Network
Structure, Dynamics, and Function using NetworkX," in Proc. 7th Python
in Science Conf. (SciPy), 2008, pp. 11--15.

[21] NIST, "Computer Forensic Reference Data Sets (CFReDS): Jimmy Wilson
Corporate Email Investigation Image," National Institute of Standards
and Technology, 2009.

Appendix B. Granular Tier × Dataset Accuracy Breakdown

The following table provides the full unaggregated performance across every dataset and tier for the evaluated configurations.

Table B.1: Dataset × Tier × Configuration Answer Accuracy
--------------------------------------------------------------------------------------------------------
Dataset                 Tier    Config A (Dense)   Config B (+BM25)  Config C (+Graph)  Config D (All Backends)
--------------------------------------------------------------------------------------------------------
Jimmy Wilson E01        Tier 1  70.0%              80.0%             70.0%              80.0%
Jimmy Wilson E01        Tier 2  41.8%              43.6%             41.8%              43.6%
Jimmy Wilson E01        Tier 3  60.0%              56.0%             60.0%              52.0%
NPS 2008 Jean           Tier 1  45.0%              60.0%             45.0%              60.0%
NPS 2008 Jean           Tier 2  52.7%              58.2%             52.7%              56.4%
NPS 2008 Jean           Tier 3  44.0%              64.0%             40.0%              60.0%
HeimVision DVR          Tier 1  6.7%               66.7%             6.7%               60.0%
HeimVision DVR          Tier 2  12.0%              28.0%             12.0%              28.0%
HeimVision DVR          Tier 3  20.0%              40.0%             20.0%              30.0%
--------------------------------------------------------------------------------------------------------

Appendix C. Conditional Answer Accuracy Analysis

Candidate evidence retrieval (Hit@5) and answer generation are distinct stages. To characterize this, we calculated conditional answer accuracy based on Hit@5 coverage across the 200-query canonical subset (Hit@5 data was unrecorded for HeimVision, preventing a full 250-query analysis).

Table C.1: Canonical Conditional Answer Accuracy (N=200)
--------------------------------------------------------------------------------------------------------
Configuration              Overall Accuracy  Accuracy given Hit@5 = 1    Accuracy given Hit@5 = 0
--------------------------------------------------------------------------------------------------------
Config A (Dense Only)      50.5%             81.8% (N=88)                25.9% (N=112)
Config B (Dense+BM25)      57.0%             84.7% (N=98)                30.4% (N=102)
Config C (Dense+Graph)     50.0%             81.8% (N=88)                25.0% (N=112)
Config D (All Backends)    55.5%             83.7% (N=98)                28.4% (N=102)
--------------------------------------------------------------------------------------------------------
This confirms that retrieving an annotated target chunk does not guarantee extraction success (81.8%–84.7% accuracy), and missing an annotated chunk does not guarantee failure (25.0%–30.4% accuracy), as the model can often derive correct answers from other semantic contexts.

[22] S. L. Garfinkel et al., "Digital Corpora: A Resource for
Forensic Research and Education," in Proc. DFRWS, 2009.

[23] Marshall University Digital Forensics Research Laboratory (MU-DFRL),
"HeimVision K9604-W 4-Channel NVR Forensic Image and Acquisition Log,"
Marshall University, 2022.

[24] W. Wang, F. Wei, L. Dong, H. Bao, N. Yang, and M. Zhou, "MiniLM: Deep Self-Attention Distillation for Task-Agnostic Compression of Pre-Trained Transformers," in Proc. Advances in Neural Information Processing Systems (NeurIPS), vol. 33, 2020, pp. 5776--5788.
