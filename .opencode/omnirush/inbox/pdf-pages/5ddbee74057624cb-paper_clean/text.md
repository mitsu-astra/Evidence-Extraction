# paper_clean.pdf

pages: 8
sha256: 5ddbee74057624cbd92faa1cc817c5be227a2e6839b6f6a156cddc3219e0aa4c

--- page 1 ---
2026 International Conference on Intelligent Computing and Secure Communication Systems (ICICSCS)
An Empirical Evaluation of Dense, Sparse, and
Graph-Enabled Retrieval for Digital Forensic
Question Answering
Kishorebabu Dasari
Professor
Department of Computer Science and Engineering
Keshav Memorial Institute of Technology
Hyderabad, Telangana, India
dasari2kishore@gmail.com
Anurag Krishna Vennela*
Student
Department of Computer Science and Engineering
Keshav Memorial Institute of Technology
Hyderabad, Telangana, India
anuragkrishnavennela@gmail.com
Sweehar Akkala
Student
Department of Computer Science and Engineering
Keshav Memorial Institute of Technology
Hyderabad, Telangana, India
akkalasweehar@gmail.com
Jakkala Abhinav Yadav
Student
Department of Computer Science and Engineering
Keshav Memorial Institute of Technology
Hyderabad, Telangana, India
jabhinavyadav27@gmail.com
Amrutha Tadepalli
Student
Department of Computer Science and Engineering
Keshav Memorial Institute of Technology
Hyderabad, Telangana, India
tvsamrutha@gmail.com
Pranay Gaurav Airva
Student
Department of Computer Science and Engineering
Keshav Memorial Institute of Technology
Hyderabad, Telangana, India
pranaygaurav.airva@gmail.com
Abstract—Retrieval-augmented generation (RAG) for digital
forensics must handle exact identifiers, summary statistics, and
relational artifact queries. This study evaluates four end-to-end
retrieval configurations on 250 grounded queries from three
forensic disk-image corpora: a 200-query NTFS benchmark and a
50-query held-out IoT NVR corpus using Linux Ext3 and FAT32.
The dense+BM25 configuration had higher observed canonical
accuracy (57.0% vs. 50.5%, p=0.0072, McNemar) and held￾out accuracy (42.0% vs. 12.0%, Holm-adjusted p=0.0004).
The BM25-enabled configuration also had higher observed
Hit@1 (30.0%→34.5%), Hit@5 (44.0%→49.0%), Recall@5
(36.8%→41.9%), and MRR (0.357→0.403); retrieval misses ac￾counted for 237 of 374 errors (63.4%). On router-invariant Tier-2
queries (N=110), the increase from 47.3% to 50.9% was non￾significant (b=5, c=1, p=0.2188). Graph-enabled configurations
added latency without a compensating accuracy advantage under
the evaluated router and structural-graph design; the oracle
analysis found no additional correct answers from selecting the
evaluated graph backend over dense retrieval alone under the
observed benchmark execution paths. Because all configurations
share a router and fallback policy, the results characterize
configuration-level associations rather than isolated causal effects.
Index Terms—Digital forensics, retrieval-augmented genera￾tion, BM25, knowledge graph, hybrid retrieval, forensic question
answering
I. INTRODUCTION
Digital forensic investigations increasingly require auto￾mated assistance to locate, synthesize, and verify evidence
across massive disk images containing tens of thousands of
files, registry hives, event logs, and metadata records. While
modern forensic parsers extract artifacts into structured JSON
reports, investigators must still perform question answering
across disparate evidence representations.
RAG [1] provides a natural-language interface for forensic
querying. However, forensic questions span radically different
retrieval demands: (1) summary/aggregation queries request￾ing report-level counts and statistics; (2) exact-match identifier
queries requesting specific SHA-256 hashes, file paths, reg￾istry keys, and inode numbers where character-level lexical
precision is essential; and (3) relational queries requesting
multi-hop associations connecting multiple forensic artifacts.
Recent literature has proposed complex graph-augmented
RAG frameworks [2], hypothesizing that knowledge graphs
improve multi-hop reasoning. However, knowledge graphs in￾troduce significant operational costs: graph indexing overhead,
complex entity-relation extraction pipelines, and increased
query latency.
This paper evaluates four end-to-end configurations in a
2×2 backend-availability matrix over 250 grounded queries
(1,000 configuration-query evaluations) spanning Windows
NTFS and Linux Ext3/FAT32 systems. It characterizes ac￾curacy, annotated-target retrieval coverage, and latency for
established dense, sparse, and graph retrieval in a common
forensic QA pipeline. The study provides: (1) a grounded
benchmark and evaluation protocol; (2) a controlled cross￾corpus comparison; (3) evidence on the BM25-enabled config￾uration with an independent held-out comparison; (4) separate
retrieval-coverage and answer evaluation; (5) oracle-routing
and candidate-isolation analyses; and (6) accuracy–latency
analysis of the evaluated graph path. This paper addresses four
research questions:
RQ1: Is the BM25-enabled configuration associated with
higher forensic QA accuracy than dense-only retrieval on the
primary benchmark?
RQ2: Under the observed router and structural NetworkX
graph design, does graph augmentation improve forensic QA,
particularly for relational queries, sufficiently to justify its
additional computational cost?
RQ3: Does the BM25-enabled configuration retain its ob￾served accuracy difference on the single held-out IoT NVR
corpus without corpus-specific tuning?
RQ4: What accuracy-latency trade-offs are observed across
the retrieval configurations?
979-8-3195-2455-3/26/$31.00 ©2026 IEEE

--- page 2 ---
II. RELATED WORK
Foundational RAG. Lewis and colleagues [1] introduced
RAG to combine pre-trained parametric models with non￾parametric dense retrieval indices. Recent adaptive retrieval
work further distinguishes retrieval, augmentation, and gener￾ation stages [3].
Dense-Sparse Hybrid Retrieval. Dense models (e.g.,
Sentence-Transformers [4]) capture semantic similarity but
suffer from semantic drift on literal tokens and numeric
hashes. Recent dense retrievers use corpus-aware pre-training,
contrastive span prediction, and relevance-aware contrastive
learning [5]–[7]. Learned sparse representations such as
SPLADE preserve lexical signals while expanding terms [8],
[9]. BM25 [10] preserves lexical precision via exact term
frequency; benchmark work also compares dense and sparse
retrieval under heterogeneous conditions [11]. Reciprocal
Rank Fusion (RRF) [12] provides a score-agnostic method
for combining ranked outputs, while late-interaction retrieval
offers a multi-vector alternative [13].
Graph-Augmented RAG. Graph-based architectures rep￾resent domain entities and relationships as knowledge graphs
for multi-hop reasoning (e.g., survey literature [2] and QA￾GNN [14]). However, graph extraction can be noisy and
traversals introduce additional latency [2].
Adaptive Routing & Evaluation. Adaptive query routing
systems select appropriate retrieval backends [15]. For eval￾uation, automated judge frameworks such as ARES [16] and
RAGAs [17] are widely used, though the benchmark employs
deterministic matching for Tiers 1–2.
Positioning Relative to ForensicLLM. Recent work ex￾plores LLMs for forensic investigations [18], [19]. Table I
distinguishes this study from ForensicLLM [18]. This work
is complementary to ForensicLLM. Rather than studying
domain-specific model adaptation, it evaluates the behavior of
alternative retrieval configurations under a common generator
and routing stack. Because the tasks, models, benchmarks, and
evaluation protocols differ, the reported numerical results are
not directly comparable.
TABLE I
POSITIONING RELATIVE TO FORENSICLLM [18]
Dimension ForensicLLM This Work
Objective Report generation Retrieval-architecture QA
Retrieval RAG included; diff. setup Dense/BM25/Graph ablation
Model adapt. Fine-tuned local LLM None (general-purpose)
Benchmark Separate evaluation 250 grounded queries
Canon. acc. Not directly comparable 50.5–57.0%
Held-out acc. Not evaluated 12.0–42.0%
III. SYSTEM ARCHITECTURE AND METHODOLOGY
A. End-to-End System Configurations
The evaluation compares four configurations within a uni￾fied RAG framework, arranged in a 2×2 backend-availability
matrix (Table II). These are end-to-end backend-availability
variants; the same query router determines which backend
is invoked. Enabling or disabling a backend can change the
execution path through deterministic fallback.
TABLE II
CONFIGURATION MATRIX (2×2 BACKEND AVAILABILITY)
Graph Off Graph On
BM25 Off A: Dense Only C: Dense+Graph
BM25 On B: Dense+BM25 D: All Backends
Retrieval Backends
E01/RAW
Disk Image
Forensic
Extraction
JSON/Graph
Store
Query LLM Router
(gpt-oss-20b)
Graph: NetworkX
2-hop BFS
Dense: ChromaDB
+ BM25 RRF
Hybrid:
Graph+Vector
Context Assembly
& Compression
LLM Generator
(gpt-oss-120b) Answer
Fig. 1. End-to-end system architecture. The LLM router classifies query
intent and dispatches to the appropriate retrieval backend. Context assembly
incorporates sentence-level compression prior to generation. Dashed arrow
indicates HYBRID was absent from the primary 250-query benchmark;
evaluated separately in an exploratory 24-query cross-modal set.
Config A uses dense vector retrieval via Chroma [20]. Con￾fig B adds BM25 with RRF fusion of top-20 dense and top-20
BM25 candidates. Config C adds in-memory NetworkX [21]
graph traversal. Config D enables all three backends.
B. Implementation Stack
The pipeline was implemented in Python 3.11.8 on Apple
M3 Pro (18 GB). Key parameters: Chroma v0.4.24 [20] (cosine
distance), all-MiniLM-L6-v2 [4], [22] (384-dim embeddings),
BM25Okapi (k1=1.5, b=0.75) [10], RRF (k=60), top-5 dedu￾plicated context window, NetworkX [21] directed multigraph
with 2-hop BFS, gpt-oss-20b router via Groq (T=0.0), and
gpt-oss-120b generator via Groq (T=0.0). Random seed 42.
Fig. 1 illustrates the end-to-end system architecture.
C. Dense Retrieval & Semantic Chunking
Forensic reports are partitioned using structural/semantic
chunking: overview chunks (filesystem statistics, partition
tables), extension statistics chunks, artifact chunks (path, in￾ode, size, timestamps, SHA-256), and timeline chunks. The
evaluation uses all-MiniLM-L6-v2 (384 dimensions) [4], [22]
for dense retrieval, chosen for operational feasibility in this
evaluation. Its default 256-token maximum can truncate longer
chunks; truncation was not separately ablated. Deployment on
edge devices or in air-gapped labs was not directly measured;
larger models may achieve stronger encoding, but were not
compared here.
D. Sparse BM25 Retrieval & RRF Fusion
When BM25 is enabled alongside dense retrieval, the sys￾tem executes dual-channel candidate retrieval followed by Re￾ciprocal Rank Fusion (RRF [12]). The BM25 index lowercases
text and applies whitespace splitting, leaving punctuation at￾tached to path and hash tokens. Given query q, dense candidate
generation computes query embedding eq = Embed(q) ∈
R
384 to retrieve top-20 candidates Cdense = {d1, . . . , d20}
via cosine similarity. In parallel, sparse candidate genera￾tion matches query tokens against the Okapi BM25 index
(k1 = 1.5, b = 0.75) to retrieve 20 sparse candidates Csparse =

--- page 3 ---
{s1, . . . , s20}. For every document d ∈ Cdense ∪ Csparse, its
fused rank score is computed via Eq. (1):
RRF(d) = ∑
r∈{dense,sparse}
I(d ∈ Cr)
k + rankr(d)
(1)
where k=60, rankr(d) ∈ {1, . . . , 20} denotes the 1-based
ordinal rank of document d in candidate list Cr, and I(·)
is the indicator function. Documents in only one candidate
list receive zero contribution from the missing modality. The
candidate pool is sorted by descending RRF(d), and the top￾5 deduplicated chunks are assembled into context. Sentence￾level context compression prunes peripheral boilerplate head￾ers while preserving exact artifact tokens. Hit@5 is 44.0%
(Dense) and 49.0% (Dense+BM25) after compression; the
candidate-isolation study reports the raw pre-compression pool
at 58.0% (Dense-20) and 65.0% (Dense+BM25 RRF; Sec￾tion IV-I).
E. Structured Knowledge Graph
The forensic knowledge graph is constructed in Net￾workX [21] directly from parsed report objects using di￾rected multi-relational edges: the NTFS corporate image has
5,203 nodes and 8,988 edges, the NTFS archival image
has 35,914 nodes and 66,682 edges, and the IoT NVR
image has 17,427 nodes and 34,583 edges. Graph node
counts exceed file/chunk counts because the graph contains
both file nodes and structural metadata entities (filesys￾tem, user, extension-count, and instance nodes). Edge rela￾tion types include HAS_FILE, HAS_EXTENSION_COUNT,
HAS_FILESYSTEM, HAS_USER, and HAS_INSTANCE.
Graph Retrieval Protocol. When graph traversal is invoked,
the engine resolves entity anchors from the query, traverses
adjacent edges up to a depth of 2 hops via breadth-first ex￾pansion, and extracts attributes from traversed neighbor nodes.
Traversed graph nodes are serialized as structured metadata
text blocks that are combined with vector-retrieved candidate
chunks within the generator’s fixed 5-slot context window.
When high-degree nodes are traversed, multiple serialized
graph blocks populate the top-5 candidate slots, displacing
vector-retrieved chunks and creating context dilution. This
placement sensitivity is consistent with evidence that relevant
information can be harder for language models to use when
it occurs in the middle of a long context [23]. Traversal
Depth Rationale. The two-hop BFS was selected as a fixed,
bounded traversal depth for the structural relationships repre￾sented in the constructed forensic graphs. The bounded depth
limits expansion through high-degree metadata nodes (such as
filesystem and extension-count hubs) while permitting short
relational chains between users, files, and volume instances.
Longer traversals risk introducing noise in dense forensic
graphs, where high-degree nodes create spurious paths and
cause context dilution.
F. Query Routing and Fallback
An LLM router (gpt-oss-20b via Groq) classifies queries
into three possible intents: GRAPH (aggregate counts, filesys￾tem metadata, user accounts), VECTOR (specific file paths,
hashes, event timelines), or HYBRID (complex reasoning
requiring both structural metadata and specific content). The
router prompt and model were fixed across configurations;
only backend availability differed. Fallback Mechanics:
(1) Router fallback: If router inference fails due to network
timeout or malformed output, the system falls back deter￾ministically to VECTOR intent. (2) Backend fallback: If the
router requests a modality disabled in the active configuration,
the request falls back to the configuration’s available vector
backend: pure dense retrieval in Configs A and C, and hybrid
dense+BM25 retrieval with RRF in Configs B and D. Ob￾served Routing Distribution: On the canonical benchmark
(N=200), the router dispatched all 40 Tier-1 summary queries
(100%) to GRAPH and all 160 Tier-2 exact-match and Tier￾3 relational queries (100%) to VECTOR. On the held-out
NVR corpus (N=50), 16 queries (32.0%, including all 15
Tier-1 queries) were routed to GRAPH and 34 (68.0%) to
VECTOR. No queries were assigned HYBRID intent in any
benchmark run. When graph retrieval is disabled (Configs A
and B), queries dispatched to GRAPH fall back to the vector
backend: pure dense retrieval in Config A and dense+BM25
RRF fusion in Config B. Config B’s observed Tier-1 differ￾ence (57.5%→70.0%) was observed through this dense-sparse
fallback path. Conversely, under Config C (where graph is
enabled), the 160 Tier-2 and Tier-3 queries routed to VECTOR
executed the dense vector retrieval path without invoking
graph traversal; the graph backend was evaluated exclusively
on the 40 Tier-1 queries dispatched to GRAPH. Forensic
triage queries naturally bifurcate: aggregate questions (“How
many files/users?”) map to GRAPH, while artifact lookups
(“What is the hash/path of file X?”) map to VECTOR. Be￾cause standard benchmark queries rarely demand simultaneous
relational traversal and lexical lookup, the router dispatched
zero queries to HYBRID in the primary 250-query bench￾mark. To explore whether the HYBRID architecture could
theoretically offer utility under queries designed specifically
for cross-modal joins, an exploratory post-hoc investigation
was conducted on 24 synthesized cross-modal queries man￾ually constructed from Corpus 1 and Corpus 2 disk images
(e.g., correlating user accounts with encrypted container file
hashes). Bypassing the router to force execution paths within
Config D’s retrieval pipeline, the HYBRID path (fusing 2-
hop graph neighbor metadata with dense+BM25 candidates
via RRF) achieved 62.5% accuracy (15/24, 95% Wilson CI
[42.7, 78.8]), numerically higher than forced VECTOR-only
(41.7%, 10/24, [24.5, 61.2]) and forced GRAPH-only (37.5%,
9/24, [21.2, 57.3]), with overlapping confidence intervals. This
synthetic evaluation is strictly exploratory and hypothesis￾generating; it was conducted post-hoc to probe architectural
limits, is deliberately not part of the pre-specified confirmatory
testing family (Section III-J), and does not alter the primary
benchmark conclusions.
G. Benchmark Corpora and Construction
Three forensic disk-image corpora were used (Table III):

--- page 4 ---
TABLE III
QUERY DISTRIBUTION BY DATASET AND TIER
Dataset T1 T2 T3 Total
Corpus 1 (Jimmy Wilson, NTFS) 20 55 25 100
Corpus 2 (Jean, NTFS) 20 55 25 100
Corpus 3 (HeimVision, IoT NVR) 15 25 10 50
Total 55 135 60 250
TABLE IV
DETERMINISTIC MATCHING RULES BY QUERY TYPE (TIERS 1 & 2)
Query Type Matching Logic Tolerance
Exact File Path Normalized subpath Case-insens., / vs \
Hash / Inode Alphanumeric token Word boundary regex
File Size (bytes) Exact integer Numeric match
Report Counts (T1) Exact integer Numeric match
File Extensions (T1) Exact token Word boundary regex
Relational (T3) Legacy LLM verifier Descriptive
1) Corpus 1 (Jimmy Wilson) (NTFS, 5,009 files, 5,032
chunks): Canonical corporate investigation from NIST
CFReDS/DFRWS [24] (100 queries).
2) Corpus 2 (Jean) (NTFS, 34,788 files, 34,812 chunks):
Large-scale personal computer dataset from Digital Cor￾pora [25] (100 queries).
3) Corpus 3 (HeimVision) (150 GB physical bitstream,
dual Ext3/FAT32 volumes, 17,418 carved files, 17,420
chunks): Commercial 4-channel Network Video
Recorder (NVR) appliance from Marshall Univ. [26]
(50 queries).
All 250 queries satisfy five constraints: (a) grounded to
verifiable artifacts, (b) non-templated distinct entities, (c) exact
target values, (d) diverse representation, and (e) complete
benchmark-target mapping with pre-annotated chunk IDs in
Chroma [20].
The three corpora originate from distinct public forensic￾data sources (NIST CFReDS, Digital Corpora, Marshall Univ.
DFRL). Corpora 1 and 2 provide a Windows NTFS com￾parison (+2.0 pp and +11.0 pp BM25-associated differences);
Corpus 3 is a single held-out comparison differing in OS,
filesystem, artifact topology, and provenance. Retrieval pa￾rameters and prompts were frozen; no held-out tuning was
performed, and this corpus does not establish generalization
beyond the evaluated device.
H. Generation and Evaluation Protocol
The inference pipeline has three stages: query intent clas￾sification via gpt-oss-20b through Groq, retrieval/RRF fusion,
and answer synthesis via gpt-oss-120b through Groq (T=0.0).
Tiers 1–2 use deterministic matching (Table IV); Tier-3 uses
the gpt-oss-120b verifier through Groq (T=0.1), which per￾mitted minor correction, so its labels are less strict.
For scoring sensitivity, all 240 Tier-3 predictions were re￾evaluated using gpt-4o-mini (OpenAI) as a separate strict
binary PASS/FAIL judge with zero repair. Agreement with the
legacy evaluator was 94.2% (226/240, κ=0.883); per-config
Tier-3 accuracy increased 2–6 pp while Tier-3-only McNemar
results remained non-significant. This is a scoring sensitivity
analysis, not an independent ground-truth adjudication.
TABLE V
EXPANDED HUMAN AUDIT VS. AUTOMATED JUDGE CONFUSION MATRIX
(N=120)
Judge Corr. Judge Incorr. Total
Human Correct 59 3 62
Human Incorrect 1 57 58
Total 60 60 120
To assess evaluator agreement on a broader stratified sam￾ple, a forensic domain expert among the authors audited
120 predictions (40/tier, seed 42, balanced across all three
disk-image corpora and all four configurations, averaging
10 predictions per tier-configuration stratum) with configura￾tion identities blinded. Comparing audited outcomes against
the automated benchmark pipeline (evaluating Tiers 1–2 [80
items] against deterministic matching rules, and Tier 3 [40
items] against the strict gpt-4o-mini judge; Table V) yielded
96.7% observed agreement (116/120) and Cohen’s κ = 0.933
(bootstrap 95% CI: [0.864, 0.983]). Because the auditor was an
author, this is an agreement check rather than an independent
audit.
I. Retrieval Quality Metrics
Annotated-target retrieval coverage measures whether at
least one pre-annotated benchmark-target chunk appears in the
top-k retrieved chunks via Eq. (2):
Hit@k(q) = {
1, Rk(q) ∩ G(q) ̸= ∅
0, otherwise
(2)
Mean Reciprocal Rank (MRR, Eq. (3)) captures the rank
position of the first relevant chunk:
MRR =
1
|Q|
∑
q∈Q
1
rankq
(3)
where rankq is the position of the first annotated-target chunk
in the retrieved list, or ∞ if absent. Recall@k (Eq. (4)) quan￾tifies the fraction of all annotated target chunks successfully
retrieved within the top-k candidates:
Recall@k(q) = |Rk(q) ∩ G(q)|
|G(q)|
(4)
Legacy E2E Accuracy is end-to-end accuracy under the legacy
scoring protocol: alphanumeric token canonicalization with
exact matching for Tiers 1–2 and the legacy verifier for Tier 3.
It is therefore the legacy overall accuracy in Table VI, not an
exact-match measure for the full benchmark.
Hit@5 and end-to-end accuracy measure different pipeline
stages and do not form a bound relationship. Hit@5 also
refers to two retrieval stages here: the headline table uses post￾compression context, whereas Section IV-I uses the raw can￾didate pool. The study therefore separates retrieval coverage
(Hit@1, Hit@5, Recall@5, MRR) from end-to-end answer
accuracy (exact match for Tiers 1–2, proposition entailment
for Tier 3).
J. Statistical Analysis
The designated primary hypothesis evaluates Config A ver￾sus Config B on the 200-query canonical benchmark using an

--- page 5 ---
exact two-sided McNemar test at α=0.05 without multiplicity
adjustment (p=0.0072).
To strictly control the family-wise error rate across sec￾ondary contrasts, Holm-Bonferroni step-down correction is
applied to the six secondary contrasts listed in the paired￾discordance analysis below (m=6): (1) Config A vs. Config C
on the canonical benchmark (N=200, p=1.00), (2) Config A
vs. Config D on the canonical benchmark (N=200, unadjusted
p=0.0414, adjusted p=0.1242), (3) Config A vs. Config B
on the single held-out IoT NVR corpus (N=50, unadjusted
p=6.10×10−5
, adjusted p=0.0004), (4) Config A vs. Config D
on the single held-out IoT NVR corpus (N=50, unadjusted
p=0.0002, adjusted p=0.0012), (5) Config A vs. Config B
on the held-out Tier-1 subset (N=15, unadjusted p=0.0039,
adjusted p=0.0156), and (6) Config A vs. Config B on the
canonical Tier-1 subset (N=40, unadjusted p=0.125, adjusted
p=0.250). As an independent robustness check, the determin￾istic Tier-1/2 subset (N=150) yields unadjusted p=0.0225;
its Holm-adjusted p=0.0900 applies only if this contrast is
included in an expanded m=7 family. These corrections do
not change the inferential decisions reported for the held-out
comparison. Confidence intervals for binomial proportions use
the Wilson score method [27].
IV. EXPERIMENTAL RESULTS
A. Canonical Benchmark (N=200)
Table VI reports accuracy by tier. Config B achieved 57.0%
overall versus 50.5% for Config A. Under strict scoring (gpt￾4o-mini, zero answer repair), Config B achieved 58.0% overall
versus 51.0% for Config A (+7.0 pp, p=0.0043), confirming
and strengthening the legacy baseline (57.0% vs. 50.5%,
+6.5 pp, p=0.0072).
Strict Tier-3 binary re-evaluation (gpt-4o-mini): Config A
54.0%, B 64.0%, C 54.0%, D 62.0%. Tier-3-only McNemar
tests remain non-significant under both protocols (strict: b=7,
c=2, p=0.1797; legacy: b=6, c=2, p=0.2891).
B. Per-Dataset Accuracy (N=250)
Table VII breaks down accuracy by corpus. The BM25-
enabled configuration had higher observed accuracy than
Dense Only by +2.0 pp on Corpus 1, +11.0 pp on Corpus 2,
and +30.0 pp on Corpus 3.
The observed configuration-level difference for the BM25-
enabled setup was larger on the larger and single held-out
corpora.
C. Statistical Significance Hierarchy
Table VIII summarizes all paired discordant outcomes. The
primary comparison evaluates Config A versus Config B on the
200-query canonical benchmark. A deterministic Tier-1/Tier-2
analysis was performed as a robustness check because Tier￾3 relied on an LLM evaluator. A separate strict Tier-3 re￾evaluation was used as a scoring-sensitivity analysis. Finally,
a single held-out IoT NVR corpus provided an additional
comparison under frozen parameters; it does not establish
broad external validity.
In the primary confirmatory evaluation on the 200-query
benchmark, 17 discordant pairs favored Config B and 4 fa￾vored Config A (b=17, c=4), yielding a statistically significant
paired difference between the dense-only and dense+BM25
configurations (p=0.0072).
As a robustness check restricted to the deterministic Tier￾1/Tier-2 subset (N=150), where scoring is governed by pro￾grammatic matching rules rather than an LLM judge, Config B
maintained an unadjusted difference (b=11, c=2, p=0.0225);
the Holm-adjusted p=0.0900 applies if this contrast is in￾cluded in the expanded m=7 family.
Evaluating sensitivity to the judging methodology across
the full N=200 benchmark under the independent strict Tier￾3 judge, this statistical outcome further strengthened (b=18,
c=4, p=0.0043), while the Tier-3-only comparison remained
non-significant (p=0.1797).
Finally, on the single held-out IoT NVR corpus (N=50),
Config B achieved 42.0% accuracy versus 12.0% for Config A
(15 B-only successes, 0 A-only), yielding an exact McNemar
p=6.10×10−5
(Holm-adjusted p=0.0004). This is an observed
configuration-level difference on the evaluated device; its
generalizability remains bounded by that single NVR corpus.
D. Paired Discordant Analysis
Table VIII details the paired discordant outcomes across
configurations. On the canonical benchmark (N=200), Con￾fig B produced 17 successes where Config A failed,
against 4 failures where Config A succeeded (p=0.0072).
In contrast, Config C produced zero wins over Config A
(b=0, c=1, p=1.00). On the held-out corpus (N=50), Con￾fig B produced 15 one-sided successes with zero reversals
(p=6.10×10−5
, Holm-adjusted p=0.0004).
E. Held-Out IoT NVR Corpus (N=50)
Table IX reports per-tier accuracy on the held-out IoT NVR
corpus.
On the held-out NVR corpus, Dense Only achieved 12.0%
overall. In paired discordant outcomes, 15 pairs favored
Config B and 0 favored Config A (b=15, c=0), yielding
p=6.10×10−5
(Holm-adjusted p=0.0004; zero discordant
pairs favored Config A). The +30 pp held-out configuration
difference was concentrated primarily in Tier-1 queries (6.7%
vs. 66.7%), with modest Tier-2/3 differences. On canonical
data, the BM25-enabled configuration had higher observed
Tier-1 accuracy without reaching significance (p=0.125).
F. Retrieval Coverage and Quality
Table X reports retrieval metrics for the primary 200-query
NTFS benchmark; its per-corpus rows cover Corpora 1–2.
Held-out NVR end-to-end accuracy is reported separately, but
held-out retrieval coverage is not reported here. The BM25-
enabled configurations had higher observed MRR (0.357 to
0.403, +12.9% relative) and Recall@5 (36.8% to 41.9%,
+13.9% relative) than the dense-only configurations. These
differences indicate higher observed annotated-target coverage

--- page 6 ---
TABLE VI
CANONICAL BENCHMARK ACCURACY BY TIER (N=200); 95% WILSON CIS IN BRACKETS. TIER-3 AND OVERALL DUAL-REPORT STRICT
INDEPENDENT JUDGE (GPT-4O-MINI, ZERO ANSWER REPAIR) ALONGSIDE LEGACY VERIFIER.
Config Tier 1 (40) Tier 2 (110) Tier 3: Strict / Leg. (50) Overall: Strict / Leg. (200) p (Strict / Leg.)
A (Dense) 57.5% [42.2,71.5] 47.3% [38.2,56.5] 54.0% [40.4,67.0] / 52.0% [38.5,65.2] 51.0% [44.1,57.8] / 50.5% [43.6,57.3] —
B (+BM25) 70.0% [54.6,81.9] 50.9% [41.7,60.1] 64.0% [50.1,75.9] / 60.0% [46.2,72.4] 58.0% [51.1,64.6] / 57.0% [50.1,63.7] 0.0043** / 0.0072**
C (+Graph) 57.5% [42.2,71.5] 47.3% [38.2,56.5] 54.0% [40.4,67.0] / 50.0% [36.6,63.4] 51.0% [44.1,57.8] / 50.0% [43.2,56.8] 1.0000 / 1.0000
D (All) 70.0% [54.6,81.9] 50.0% [40.8,59.2] 62.0% [48.2,74.1] / 56.0% [42.3,68.8] 57.0% [50.1,63.7] / 55.5% [48.6,62.2] 0.0118* / 0.0414*
TABLE VII
PER-DATASET ACCURACY (N=250)
Corpus A B C D
Corpus 1 (Jimmy Wilson) 52.0% 54.0% 52.0% 53.0%
Corpus 2 (Jean) 49.0% 60.0% 48.0% 58.0%
Corpus 3 (HeimVision) 12.0% 42.0% 12.0% 38.0%
Overall 42.8% 54.0% 42.4% 52.0%
TABLE VIII
PAIRED DISCORDANT OUTCOMES AND STATISTICAL INFERENCE
Comparison Scope b c p Holm
A vs. B Canon. (200) 17 4 .0072** —
A vs. C Canon. (200) 0 1 1.00 1.00
A vs. D Canon. (200) 15 5 .0414 .1242
A vs. B Held-out (50) 15 0 6.1e-5 .0004
A vs. D Held-out (50) 13 0 .0002 .0012
A vs. B H-out T1 (15) 9 0 .0039 .0156
A vs. B Canon. T1 (40) 6 1 .125 .250
TABLE IX
HELD-OUT IOT NVR CORPUS ACCURACY BY TIER (N=50)
Config T1 (15) T2 (25) T3 (10) All (50)
A (Dense) 6.7% 12.0% 20.0% 12.0%
B (+BM25) 66.7% 28.0% 40.0% 42.0%
C (+Graph) 6.7% 12.0% 20.0% 12.0%
D (All) 60.0% 28.0% 30.0% 38.0%
TABLE X
EXTENDED RETRIEVAL METRICS — PRIMARY BENCHMARK (N=200)
Metric A B C D
Hit@1 (Overall) 30.0% 34.5% 30.0% 34.5%
Hit@5 (Overall) 44.0% 49.0% 44.0% 49.0%
Corpus 1 (JW) 46.0% 47.0% 46.0% 47.0%
Corpus 2 (Jean) 42.0% 51.0% 42.0% 51.0%
Recall@5 (Overall) 36.8% 41.9% 36.8% 41.9%
MRR (Overall) 0.357 0.403 0.357 0.403
Legacy E2E Acc. 50.5% 57.0% 50.0% 55.5%
and rank quality for the evaluated configurations, without
isolating a causal BM25 contribution.
At the final post-compression context stage, when the
BM25-enabled configuration retrieved an annotated target
(Hit@5=1), final accuracy was 84.7%; when it missed
(Hit@5=0), accuracy was still 30.4%, indicating that some an￾swers were produced from non-annotated but relevant chunks.
G. Error Decomposition
To isolate root causes of failure across the pipeline, Table XI
categorizes the 374 incorrect outcomes observed across all
800 configuration-query evaluations on the canonical bench￾mark (N=200 queries × 4 configurations) into five mutually
exclusive stages: fallback-path failures (on queries routed
away from disabled backends), chunking representation loss,
TABLE XI
ROOT-CAUSE ERROR TAXONOMY ACROSS PIPELINE STAGES (N=200)
Config Fallback Chunking Retrieval Gen. Eval. Total
A (Dense) 16 (16.2%) 10 (10.1%) 56 (56.6%) 14 (14.1%) 3 (3.0%) 99
B (+BM25) 11 (12.8%) 10 (11.6%) 48 (55.8%) 12 (14.0%) 5 (5.8%) 86
C (+Graph) 0 (0.0%) 10 (10.0%) 73 (73.0%) 14 (14.0%) 3 (3.0%) 100
D (All) 0 (0.0%) 11 (12.4%) 60 (67.4%) 14 (15.7%) 4 (4.5%) 89
candidate retrieval miss, generation failure, and evaluation
discrepancy. Retrieval misses remain the dominant failure
mode across all configurations (55.8%–73.0%), indicating that
retrieval errors constituted the largest observed error category
in this evaluation. BM25 is associated with a net reduction
of 8 candidate retrieval misses (56 → 48), while chunking
representation losses (exact sector byte counts formatted into
human-readable KB strings) and generation errors remain
stable across backends.
Qualitative examination of error instances highlights three
primary bottleneck patterns: first, retrieval misses on rare iden￾tifiers, as in Q-JW-042 (“SHA-256 of hiberfil.sys”),
where Config A’s dense embedding fragmented the file￾name (Hit@5 = 0), whereas Config B’s BM25 index
matched hiberfil.sys at rank 1, enabling correct syn￾thesis; second, generation failures despite successful retrieval
(Hit@5 = 1, Score=0), as in Q-JN-108 (allocated bytes
of setupapi.log), where the ground-truth chunk was
retrieved at rank 2 across all backends, but the generator
output an approximate description (“≈1.2 MB”) rather than
the exact integer required by deterministic matching; and
third, graph context dilution, as in Q-HV-019 (channel for
EVT-309), where two-hop BFS traversed a high-degree root
node, flooding four of the five context slots with generic
partition metadata and displacing the target channel record.
H. Latency Profiling
Table XII reports wall-clock latency with distributional
percentiles for operational deployment assessment.
Config B achieved higher observed accuracy than Con￾fig A (+6.5 pp canonical, +30.0 pp held-out) with a com￾paratively modest increase in median latency: 0.92 s versus
0.79 s (+16.5% on canonical, +15.9% on held-out). Relative
to the corresponding non-graph configurations, graph-enabled
Config C and Config D exhibited approximately 1.47–2.21×
higher median latency across the canonical and held-out
benchmarks. Config D’s held-out median latency was 1.61 s
versus 0.63 s for Config A (2.56×), reflecting the combined
effect of BM25 and graph-enabled execution. Notably, on
the canonical benchmark, Config D’s p99 latency (4.29 s)

--- page 7 ---
TABLE XII
WALL-CLOCK LATENCY PERCENTILES AND TRADE-OFF ANALYSIS
Config p50 p90 p95 p99 Acc. Dom.
Canonical (N=200)
A (Dense) 0.79 s 1.38 s 1.69 s 2.50 s 50.5% ND⋆
B (+BM25) 0.92 s 1.31 s 1.71 s 2.55 s 57.0% ND⋆
C (+Graph) 1.16 s 1.94 s 2.08 s 2.80 s 50.0% Dom.
D (All) 1.82 s 3.34 s 3.73 s 4.29 s 55.5% Dom.
Held-out (N=50)
A (Dense) 0.63 s 1.04 s 1.41 s 4.18 s 12.0% ND⋆
B (+BM25) 0.73 s 1.33 s 1.64 s 4.08 s 42.0% ND⋆
C (+Graph) 1.04 s 1.78 s 2.08 s 2.62 s 12.0% Dom.
D (All) 1.61 s 2.48 s 3.14 s 3.70 s 38.0% Dom.
ND⋆: non-dominated; Dom.: dominated.
is 1.7× Config A’s p99 (2.50 s), reflecting heavy-tail graph
traversal delays. On held-out data (N=50), the p99 values are
influenced by a small number of high-latency observations;
across the p50–p95 percentiles, latency generally increased
with structural pipeline complexity.
Beyond query latency, operational overhead encompasses
indexing costs, memory footprints, and throughput. Dense
embedding requires ∼1.2 s/100 chunks (Chroma vector DB
footprint: 910.2 MB on disk), BM25 builds in <1.5 s (<25 MB
RAM), and NetworkX graphs build in 1.8–12.4 s (1.9–
10.9 MB). RAM baseline is ∼420 MB for Config A (+<30 MB
for B, 15–85 MB for C/D). Single-worker throughput is 1.08
(A), 1.02 (B), 0.77 (C), and 0.49 QPS (D); under four con￾current workers, throughput reaches 3.85 (A) and 3.62 QPS
(B), versus 2.21 (C) and 1.45 QPS (D) under graph thread
contention. In isolated retrieval without generation, dense
retrieval reaches 14.04 QPS versus 3.04 QPS for tri-modal
retrieval. Cold-start initialization incurs a 1.2–1.8 s overhead.
I. Backend-Controlled, Isolation, and Oracle-Routing Analy￾sis
To assess retrieval behavior under shared routing, the router￾invariant Tier-2 subset (N=110, 100% VECTOR-routed) gave
Config B 50.9% accuracy (56/110) vs. 47.3% (52/110) for
A (+3.6 pp; b=5, c=1, p=0.2188; final-stage Hit@5: 43.6%
vs. 42.7%), a non-significant difference. VECTOR denotes
the same routing decision, not identical sampled outputs; the
B/D difference (50.9% vs. 50.0%) is treated as run-level
generation/API variability. Canonical gains were observed
across all tiers, while the held-out difference was concentrated
in Tier-1. In the raw candidate-pool ablation, Dense-40 had
the same top-5 candidates and metrics as Dense-20 (Hit@5
58.0%, Recall@5 49.6%, MRR 0.479), so increasing dense
depth from 20 to 40 did not change retrieval here. RRF over
20 dense and 20 sparse candidates yielded raw-pool Hit@5
65.0%, Recall@5 54.7%, and Tier-2 Hit@5 68.2% (vs. 63.6%
for Dense-40). Without a BM25-only answer-level arm, these
differences do not isolate a causal BM25 effect or establish
complementarity as the sole explanation.
To characterize routing ceilings, not a deployable policy,
two oracle regimes were evaluated on the 200-query bench￾mark. The Answer-Aware Oracle uses answer correctness in
hindsight: A+B yields 59.0% (118/200), A+C 50.5% (101/200,
no graph wins), and all four 59.0% (118/200). The Retrieval￾Evidence Oracle uses annotated target rank before generation
and yields 58.0% (116/200), or 98.3% of the answer-aware
ceiling. Under the observed router paths, where graph traversal
was used only for GRAPH-routed queries, the evaluated
structural graph backend added no correct answers over dense
retrieval; this conclusion is scoped to that path. An empty￾context control achieved 0.0% (0/200; 95% Wilson CI: [0.0%,
1.9%]), providing no observed evidence of correct paramet￾ric recall in this probe. Feeding oracle ground-truth chunks
achieved 81.5% (163/200), indicating that retrieval errors were
the largest observed error category.
V. DISCUSSION
A. BM25 Performance Across Corpora
The BM25-enabled configuration had higher observed ac￾curacy on all three data sources (+2.0 pp, +11.0 pp, and
+30.0 pp). Corpus 2 shows the same direction within NTFS
at 7× scale (+11.0 pp; Hit@5: 42.0%→51.0%; Table X).
Because corpus size is confounded with filesystem structure
and no BM25-only answer-level arm was evaluated, these
observations do not establish causal scaling; the mechanism
of the observed difference remains unresolved by this design.
B. Graph Retrieval Negative Result
Under the observed router and unpruned two-hop BFS
design, graph-enabled configurations had no overall accuracy
advantage (C 50.0% vs. A 50.5%; D 55.5% vs. B 57.0%;
both non-significant). Tier-3 used the shared vector path but a
variable legacy verifier; graph traversal was evaluated only on
routed Tier-1 queries (C 57.5% vs. A 57.5%). On the single
held-out NVR corpus, C matched A (12.0%) and D was below
B (38.0% vs. 42.0%). This is scoped to unpruned two-hop
NetworkX BFS on structural filesystem multigraphs with fixed
top-5 context and does not establish a general negative result
for graph-augmented RAG; alternative traversals or pruning
may differ (Section VIII).
C. Operational Recommendations
(1) Use BM25-enabled dense-sparse retrieval with RRF as a
baseline candidate, validating on target corpora, where lexical
matching facilitates manual traceability to source artifacts.
(2) Do not assume graph augmentation improves forensic QA
without empirical validation. (3) Preserve locally relevant re￾lational metadata through structural chunking where possible.
(4) For deployments targeting a median latency under one
second, Config B achieved higher observed accuracy (+6.5–
30 pp) with a modest latency increase: median 0.92 s (p95:
1.71 s) versus 0.79 s for Config A. (5) The observed error
distribution indicates that retrieval errors were substantially
more frequent than generation failures in this evaluation.
VI. LIMITATIONS
Several boundaries qualify the findings. First, the held-out
evaluation covers one physical IoT device (150 GB HeimVi￾sion NVR), not all embedded hardware or proprietary filesys￾tems. Second, a shared LLM router means the Tier-2 and

--- page 8 ---
oracle analyses only partially isolate components. Third, the
graph result is limited to the observed router and unpruned
two-hop NetworkX BFS over structural filesystem multigraphs
with fixed top-5 context, not graph-augmented RAG generally.
Fourth, Tier-3 labels use a legacy verifier that permitted minor
correction; the separate strict re-evaluation is a sensitivity
analysis, so Tier-1/2 and Tier-3 scores are not identical
measurements. Finally, the gpt-oss router and generator are
open-weight models served through Groq. Current Groq doc￾umentation lists Groq’s TruePoint Numerics for both model
IDs [28], but the experiment logs do not retain a per-run
serving snapshot, so the historical serving configuration cannot
be independently verified; the gpt-4o-mini judge is closed
and assessed only through outputs. The empty-context probe
and retrieval metrics show observed retrieval dependence but
cannot exclude memorization outside the probe.
VII. CONCLUSION
This study evaluated dense, sparse, and graph retrieval for
forensic QA across NTFS and Linux Ext3/FAT32 images.
Dense retrieval reached 50.5% canonical accuracy; the BM25-
enabled configuration reached 57.0% (legacy p=0.0072) and
58.0% under strict judging (p=0.0043). Deterministic Tier-1/2
scoring gave an unadjusted difference (b=11, c=2, p=0.0225;
Holm p=0.0900 if included in expanded m=7), while router￾invariant Tier-2 accuracy was 50.9% vs. 47.3% (p=0.2188).
On the single held-out NVR corpus, the observed differ￾ence was 12.0% vs. 42.0% (Holm p=0.0004). The BM25-
enabled configuration also had higher observed Hit@1,
Hit@5, Recall@5, and MRR (30.0%→34.5%, 44.0%→49.0%,
36.8%→41.9%, and 0.357→0.403); retrieval misses accounted
for 237/374 errors (63.4%).
Under the observed router, the evaluated unpruned two￾hop NetworkX BFS path over structural filesystem graphs
provided no measurable accuracy benefit and incurred 1.47–
2.21× median latency overhead; the oracle found no additional
correct answers from that graph path over dense retrieval. This
does not generalize to graph retrieval. Config B increased
median latency by 16.5% (0.92 s vs. 0.79 s) and had higher
observed accuracy across the three corpora (+2.0, +11.0, +30.0
percentage points).
VIII. FUTURE WORK
Future work includes semantic graph pruning and late￾interaction reranking with independent router scoring,
domain-adapted embeddings and tokenization for rare
identifiers, and evaluation across additional filesystems with
a standardized cross-modal benchmark.
REFERENCES
[1] P. Lewis, E. Perez, A. Piktus, F. Petroni, V. Karpukhin, N. Goyal,
H. Küttler, M. Lewis, W.-t. Yih, T. Rocktäschel, S. Riedel, and D. Kiela,
“Retrieval-augmented generation for knowledge-intensive NLP tasks,” in
Proc. Advances in Neural Information Processing Systems (NeurIPS),
vol. 33, 2020, pp. 9459–9474.
[2] B. Peng, Y. Zhu, Y. Liu, X. Bo, H. Shi, C. Hong, Y. Zhang, and S. Tang,
“Graph retrieval-augmented generation: A survey,” ACM Transactions
on Information Systems, vol. 44, no. 2, pp. 1–52, 2026.
[3] A. Asai, Z. Wu, Y. Wang, A. Sil, and H. Hajishirzi, “Self-RAG: Learning
to retrieve, generate, and critique through self-reflection,” in Proc.
International Conference on Learning Representations (ICLR), 2024.
[4] N. Reimers and I. Gurevych, “Sentence-BERT: Sentence embeddings
using Siamese BERT-networks,” in Proc. Conference on Empirical
Methods in Natural Language Processing (EMNLP-IJCNLP), 2019,
pp. 3982–3992.
[5] L. Gao and J. Callan, “Unsupervised corpus-aware language model pre￾training for dense passage retrieval,” in Proc. 60th Annual Meeting of
the Association for Computational Linguistics (Volume 1: Long Papers),
2022, pp. 2843–2853.
[6] X. Ma, J. Guo, R. Zhang, Y. Fan, and X. Cheng, “Pre-train a discrimi￾native text encoder for dense retrieval via contrastive span prediction,”
in Proc. 45th International ACM SIGIR Conference on Research and
Development in Information Retrieval, 2022, pp. 848–858.
[7] Y. Lei, L. Ding, Y. Cao, C. Zan, A. Yates, and D. Tao, “Unsupervised
dense retrieval with relevance-aware contrastive pre-training,” in Find￾ings of the Association for Computational Linguistics: ACL 2023, 2023,
pp. 10932–10940.
[8] T. Formal, B. Piwowarski, and S. Clinchant, “SPLADE: Sparse lexical
and expansion model for first stage ranking,” in Proc. 44th International
ACM SIGIR Conference on Research and Development in Information
Retrieval, 2021, pp. 2288–2292.
[9] T. Formal, C. Lassance, B. Piwowarski, and S. Clinchant, “Towards
effective and efficient sparse neural information retrieval,” ACM Trans￾actions on Information Systems, vol. 42, no. 5, art. 116, pp. 1–46, 2024.
[10] S. Robertson and H. Zaragoza, “The probabilistic relevance framework:
BM25 and beyond,” Foundations and Trends in Information Retrieval,
vol. 3, no. 4, pp. 333–389, 2009.
[11] N. Thakur, N. Reimers, A. Rücklé, A. Srivastava, and I. Gurevych,
“BEIR: A heterogeneous benchmark for zero-shot evaluation of informa￾tion retrieval models,” in Proc. 35th Conference on Neural Information
Processing Systems (NeurIPS) Datasets and Benchmarks Track, 2021.
[12] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, “Reciprocal rank fusion
outperforms Condorcet and individual rank learning methods,” in Proc.
ACM SIGIR Conference on Research and Development in Information
Retrieval, 2009, pp. 758–759.
[13] K. Santhanam, O. Khattab, J. Saad-Falcon, C. Potts, and M. Zaharia,
“ColBERTv2: Effective and efficient retrieval via lightweight late in￾teraction,” in Proc. 2022 Conference of the North American Chapter
of the Association for Computational Linguistics: Human Language
Technologies, 2022.
[14] M. Yasunaga, H. Ren, A. Bosselut, P. Liang, and J. Leskovec, “QA￾GNN: Reasoning with language models and knowledge graphs for
question answering,” in Proc. 2021 Conference of the North American
Chapter of the Association for Computational Linguistics: Human
Language Technologies (NAACL-HLT), 2021, pp. 535–546.
[15] S. Jeong, J. Baek, S. Cho, S. J. Hwang, and J. C. Park, “Adaptive￾RAG: Learning to adapt retrieval-augmented large language models
through question complexity,” in Proc. 2024 Conference of the North
American Chapter of the Association for Computational Linguistics:
Human Language Technologies (NAACL-HLT), 2024, pp. 7036–7050.
[16] J. Saad-Falcon, O. Khattab, C. Potts, and M. Zaharia, “ARES: An
automated evaluation framework for retrieval-augmented generation
systems,” in Proc. 2024 Conference of the North American Chapter
of the Association for Computational Linguistics: Human Language
Technologies, 2024, pp. 338–354.
[17] S. Es, J. James, L. Espinosa-Anke, and S. Schockaert, “RAGAs: Auto￾mated evaluation of retrieval augmented generation,” in Proc. European
Chapter of the Association for Computational Linguistics (EACL),
System Demonstrations, 2024, pp. 150–158.
[18] B. Sharma, J. Ghawaly, K. McCleary, A. Webb, and I. Baggili, “Foren￾sicLLM: A local large language model for digital forensics,” Forensic
Science International: Digital Investigation, vol. 52, art. 301872, 2025.
[19] M. Scanlon, F. Breitinger, C. Hargreaves, J.-N. Hilgert, and J. Sheppard,
“ChatGPT for digital forensic investigation: The good, the bad, and the
unknown,” Forensic Science International: Digital Investigation, vol. 46,
art. 301609, 2023.
[20] Chroma Core, “Chroma: The AI-native open-source embedding
database,” 2023. [Online]. Available: https://docs.trychroma.com/
[21] A. A. Hagberg, D. A. Schult, and P. J. Swart, “Exploring network
structure, dynamics, and function using NetworkX,” in Proc. 7th Python
in Science Conference (SciPy), 2008, pp. 11–15.
[22] W. Wang, F. Wei, L. Dong, H. Bao, N. Yang, and M. Zhou, “MiniLM:
Deep self-attention distillation for task-agnostic compression of pre￾trained transformers,” in Proc. Advances in Neural Information Pro￾cessing Systems (NeurIPS), vol. 33, 2020, pp. 5776–5788.
[23] N. F. Liu, K. Lin, J. Hewitt, A. Paranjape, M. Bevilacqua, F. Petroni, and
P. Liang, “Lost in the middle: How language models use long contexts,”
Transactions of the Association for Computational Linguistics, vol. 12,
pp. 157–173, 2024.
[24] National Institute of Standards and Technology (NIST), “Computer
forensic reference data sets (CFReDS),” 2009. [Online]. Available:
https://cfreds.nist.gov/
[25] S. L. Garfinkel, P. Farrell, V. Roussev, and G. Dinolt, “Bringing
science to digital forensics with standardized forensic corpora,” Digital
Investigation, vol. 6, pp. S2–S11, 2009.
[26] Marshall University Digital Forensics and Information Assurance Re￾search Laboratory (DFRL), “HeimVision K9604-W 4-channel NVR
forensic image and acquisition log,” 2022.
[27] E. B. Wilson, “Probable inference, the law of succession, and statistical
inference,” Journal of the American Statistical Association, vol. 22,
no. 158, pp. 209–212, 1927.
[28] Groq, “OpenAI GPT-OSS 20B and GPT-OSS 120B model documenta￾tion,” 2026. [Online]. Available: https://console.groq.com/docs/models
