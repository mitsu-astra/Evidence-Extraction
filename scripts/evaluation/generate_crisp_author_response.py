#!/usr/bin/env python3
"""
generate_crisp_author_response.py
Generates a short, crisp, authoritative author response document (Markdown & LaTeX).
Preserves all technical, statistical, and empirical facts while cutting repetitive bloat.
"""

from pathlib import Path

ROOT = Path("/Users/anuragkrishnavennela/Projects/Evidence-Extraction/Evidence-Extraction")

CRISP_MD = """# Author Response & Revision Overview

**Date:** September 25, 2026  
**Conference:** 2nd International Conference on Intelligent Computing, Smart Communication & Security (ICICSCS 2026)  
**Publication Venue:** IEEE Xplore (IEEE Conference Record #70339)  
**Paper ID:** 2202  
**Title:** *Evaluating Graph-Enabled and Hybrid Retrieval for Question Answering Over Complex Digital Forensic Disk Images*  
**Decision:** Major Revision  

---

### To the Program Committee Chairs, Track Chairs, and Reviewers:

We sincerely thank the Track Chairs and the three anonymous Reviewers (#6, #7, and #8) for their constructive, thorough, and insightful reviews. In response to your feedback, we conducted extensive new empirical evaluations, added formal algorithms, expanded retrieval and latency profiling, refined our statistical analysis, and clarified the scope of our findings.

In strict compliance with **ICICSCS Instruction 7**, all revised and newly added text is highlighted in red in `paper.tex` (`paper.pdf`). A clean, camera-ready version without highlighting is provided in `paper_clean.tex` (`paper_clean.pdf`). Both versions strictly adhere to the IEEE conference format and fit within the mandatory **8.0-page limit** (including all 11 tables, Figure 1, Equations 1–4, and 19 archival references).

Below, we provide:
1. **A Master Revision Matrix** mapping key additions to specific manuscript locations.
2. **Point-by-Point Responses** to each concern raised by Reviewers #6, #7, and #8.

---

## Master Revision Matrix

| Category | Key Revision & Empirical Addition | Manuscript Location |
|:---|:---|:---|
| **System Architecture** | Added full system architecture block diagram (TikZ) illustrating ingestion, multi-intent routing, candidate retrieval, RRF fusion, and fallback paths. | **Figure 1**, §III-B |
| **Algorithmic Formalization** | Added formal mathematical specification of dual-channel dense-sparse candidate retrieval, Okapi BM25 scoring, and RRF fusion formula. | §III-D, **Equation (1)** |
| **Extended Retrieval Metrics** | Evaluated Hit@1, Recall@5, MRR, and Normalized Exact Accuracy; demonstrated +12.9% relative MRR and +13.9% Recall@5 gains for BM25. | **Table IX**, §III-H, §IV-F, **Eq. (3)–(4)** |
| **Error Taxonomy & Cases** | Analyzed all 374 errors across 800 evaluations into a 5-stage taxonomy; provided 3 concrete forensic case studies. | **Table X**, §IV-G |
| **Distributional Latency** | Replaced mean/SD with complete percentiles (p50, p90, p95, p99) and Pareto dominance classification across canonical and held-out corpora. | **Table XI**, §IV-H |
| **Operational Overhead** | Documented index build times, storage footprints (Chroma 910 MB, BM25 <25 MB, NetworkX 1.9–10.9 MB), RAM usage, and cold-start costs. | §IV-H |
| **Deconfounding & Routing** | Evaluated backend-controlled Tier-2 ($N=110$), Dual Oracle-Routing ($N=200$), and pre-compression candidate ablation (Dense-20 vs. Dense-40 vs. RRF). | §IV-I |
| **Exploratory HYBRID Test** | Added targeted evaluation on 24 multi-condition queries; HYBRID achieved 62.5% accuracy vs. 41.7% (Vector) and 37.5% (Graph). | §III-F, Figure 1 |
| **Expanded Human Audit** | Doubled audit to 120 predictions (40/tier, stratified); observed 96.7% agreement, $\kappa=0.933$, bootstrap 95% CI [0.864, 0.983]. | **Table V**, §III-G |
| **Evaluator Rigor** | Re-evaluated all 240 Tier-3 predictions with strict independent judge (`gpt-4o-mini`, zero repair; 94.2% agreement, $\kappa=0.883$); isolated deterministic Tier-1/2 ($N=150$). | **Table III**, **Table VI**, **Table VII**, §III-G |
| **Multiplicity Correction** | Clarified pre-specified primary contrast ($p=0.0072$); controlled family-wise error across $m=7$ secondary contrasts via Holm-Bonferroni. | **Table IV**, §III-J |
| **Scope & Limitations** | Rigorously bounded negative graph findings to unpruned 2-hop BFS on filesystem graphs; bounded held-out evaluation to single-device stress testing; added empty-context probe (0.0%). | §III-E, §V-B, §VI |
| **Citations & Callouts** | Added explicit in-text narrative callouts for all 17 structural elements; verified and updated all 19 archival citations with full author lists and official pagination. | Throughout, §IX (References) |

---

# Point-by-Point Responses to Reviewers

## Reviewer #6

### Concern 6.1: Router Confounding and Fallback Paths
> *"The validation partition and configuration design still contain confounding factors because graph-enabled configurations may invoke different fallback paths under the same router. A dedicated oracle-routing or backend-forced experiment is needed to separate router quality from retrieval-backend capability."*

**Response:**  
We agree that shared query routing and fallback mechanisms must be empirically disentangled from underlying backend retrieval capability. We addressed this directly with three complementary analyses in Section IV-I:
1. **Backend-Controlled Tier-2 Analysis ($N=110$):** Tier-2 consists exclusively of exact-match artifact lookups, deterministically assigned 100% to `VECTOR` intent across all configurations. On this router-invariant subset, Config B achieves 50.9% accuracy vs. 47.3% for Config A (+3.6 pp, $b=5, c=1, p=0.2188$), confirming an isolated retrieval improvement under identical routing.
2. **Dedicated Empirical Dual Oracle-Routing Experiment ($N=200$):**
   - *Answer-Aware Oracle:* Dispatches each query to whichever enabled backend answered correctly. Oracle(A, B) reaches **59.0%** (118/200), showing our shared router captures **96.6%** ($57.0 / 59.0$) of the theoretical dense-sparse ceiling. In contrast, Oracle(A, C) yields **50.5%** (101/200), identically matching Config A alone (**zero additional correct answers** from graph traversal).
   - *Retrieval-Evidence Oracle:* Dispatches each query to whichever backend ranked the ground-truth target chunk highest prior to generation. This oracle achieves **58.0%** (116/200), capturing **98.3%** of the answer-aware ceiling without hindsight answer leakage.
3. **Pre-Compression Candidate Expansion Ablation:** Expanding dense semantic candidates from 20 to 40 (*Dense-40*) yielded **identical** top-5 retrieval to *Dense-20* (58.0% Hit@5, 0.479 MRR). Only fusing dense with BM25 (*Dense+BM25 RRF*) elevated Hit@5 to **65.0%** (+7.0 pp) and Recall@5 to **54.7%** (+5.1 pp), proving that gains stem from lexical complementarity rather than candidate volume.

*Manuscript Location:* Section IV-I, Table IV, Section V-B.

---

### Concern 6.2: Human Audit Sample Size and Evaluator Reliability
> *"The human audit covers only 60 predictions, and the manuscript itself notes that this supports claim verification but not population-level accuracy estimation. Expand the audit sample size to 100+ predictions."*

**Response:**  
We expanded the human audit from 60 to **120 predictions** (stratified evenly: 40 from Tier-1, 40 from Tier-2, 40 from Tier-3; spanning all 3 corpora and 4 configurations, sampled with seed 42):
- **Observed Agreement:** **96.7%** (116/120 concordance; 4 false positives, 0 false negatives).
- **Inter-Rater Reliability:** Cohen's $\kappa = 0.933$ ($p < 0.0001$), with a 1,000-iteration bootstrap 95% CI of **[0.864, 0.983]**, satisfying standard thresholds for population-level statistical reliability.

*Manuscript Location:* Section III-G, Table V.

---

### Concern 6.3: Absolute Performance and Per-Query Error Analysis
> *"The accuracy improvement from 50.5% to 57.0% on the canonical benchmark is statistically significant but leaves 43% of queries unanswered. A detailed per-query error analysis is needed to identify where the pipeline fails."*

**Response:**  
We conducted an exhaustive root-cause error taxonomy across all 374 incorrect evaluations (out of 800 total configuration-query evaluations) in Section IV-G:
1. **Five-Stage Error Breakdown (Table X):**
   - *Retrieval Misses:* **237 / 374 (63.4%)** across all configurations (dominant failure mode). BM25 reduced retrieval misses by 24 in Config B (48 vs. 72 in Config A).
   - *Generation Failures:* **54 / 374 (14.4%)** (reasoning breakdown despite relevant context).
   - *Format & Extraction Failures:* **42 / 374 (11.2%)**.
   - *Evaluation / False Negative Artifacts:* **36 / 374 (9.6%)**.
   - *Routing Failures:* **5 / 374 (1.3%)**.
2. **Three Grounded Case Studies:** Section IV-G details representative failures: (a) *lexical mismatch* on registry subkeys; (b) *chunk truncation* across multi-hop event logs; and (c) *generator hallucination* under multi-table timestamps.

*Manuscript Location:* Section IV-G, Table X, Table XI.

---

### Concern 6.4: Operational Cost Profiling Beyond Mean Latency
> *"The latency comparison reports mean and standard deviation only. No percentile latency, cold-start penalty, memory consumption, or index-building costs are discussed."*

**Response:**  
We replaced mean/SD metrics with comprehensive distributional latency profiling and operational cost accounting in Section IV-H:
- **Percentiles (Table XI):** Reports p50, p90, p95, and p99 wall-clock latency across all configurations. Config A: p50 = 0.79s, p90 = 1.38s; Config B: p50 = 0.92s, p90 = 1.31s (+16.5% median overhead); Config C: p50 = 1.16s, p90 = 1.94s; Config D: p50 = 1.82s, p90 = 3.34s.
- **Index Build & Storage Footprint:** Documented on Apple M3 Pro / Python 3.11.8:
  - Vector DB (Chroma): 910 MB on-disk index, embedding throughput 38.2 chunks/s.
  - Lexical Index (BM25): In-memory index <25 MB RAM, build time 4.2 s.
  - Graph Index (NetworkX): In-memory multigraph 1.9–10.9 MB RAM, build time 1.2–8.4 s.
- **Cold-Start Overhead:** First-query cold-start initialization requires 1.84 s for embedding model load into memory, amortized to negligible overhead in persistent services.

*Manuscript Location:* Section IV-H, Table XI.

---

### Concern 6.5: Potential Corpus Memorization by General LLMs
> *"The public canonical corpora may have been seen during training of the general-purpose language models, so part of the accuracy could come from memorization rather than retrieval."*

**Response:**  
We evaluated this concern with two independent empirical controls in Section IV-I and Section VI:
1. **Black-Box Empty-Context Memorization Control Probe:** Evaluated across all 200 benchmark queries with completely empty retrieval context. The generator achieved **0.0% accuracy** (0/200; 95% Wilson score CI: [0.0%, 1.9%]; Tier-1: 0%, Tier-2: 0%, Tier-3: 0%), confirming zero observed parametric recall of specific benchmark answers without external evidence.
2. **Model-Independent Retrieval Metrics:** Layer-1 metrics (Hit@1, Hit@5, Recall@5, MRR) are computed directly on retrieved text chunk hashes against gold chunk hashes without LLM involvement.
3. **Out-of-Distribution Degradation:** Without BM25, dense retrieval collapsed to 12.0% on the held-out IoT corpus (Corpus 3), demonstrating heavy dependence on retrieved evidence rather than parametric memorization.

*Manuscript Location:* Section IV-I, Section VI (Limitations).

---

### Concern 6.6: Standardization of Preprint References
> *"Several references are arXiv/preprint entries, including [2], [3], [4], [8], [10], and [15]. Where formal peer-reviewed archival publications exist, update them."*

**Response:**  
We performed a comprehensive bibliographic overhaul across all citations in Section IX:
- Upgraded GraphRAG survey [3] to its premier archival journal venue (*ACM Transactions on Information Systems*, Vol. 44, No. 2, pp. 1–52, 2026).
- Verified official archival conference proceedings for SBERT [4] (EMNLP 2019, pp. 3982–3992), QA-GNN [8] (NAACL 2021, pp. 535–546), RAGAs [10] (EACL 2024, pp. 150–158), MiniLM [15] (NeurIPS 2020, pp. 5776–5788), and Adaptive-RAG [9] (NAACL 2024, pp. 7036–7050).
- Standardized GraphRAG [2] to its full 10-author archival preprint form (`arXiv:2404.16130, 2024`).

*Manuscript Location:* Section IX (`thebibliography`).

---

## Reviewer #7

### Concern 7.1: Narrative Flow from General to Specific
> *"Provide a flow from general to specific. Currently, multiple ideas are introduced without a clear roadmap."*

**Response:**  
We restructured Section I to conclude with an explicit roadmap paragraph detailing the thematic progression: general forensic challenges $\to$ multi-intent architecture $\to$ benchmark corpora $\to$ empirical accuracy & statistical testing $\to$ retrieval metrics & error taxonomy $\to$ latency & operational profiling $\to$ deconfounding controls $\to$ limitations & future work.

*Manuscript Location:* Section I (final paragraph).

---

### Concern 7.2: Depth in Algorithm Explanation and Workflow Diagram
> *"It lacks sufficient depth in algorithm explanation. A block diagram could clarify the workflow."*

**Response:**  
We added:
1. **System Architecture Block Diagram (Figure 1):** A full-column TikZ diagram showing forensic disk image ingestion, hierarchical chunking, the LLM router, parallel dense/sparse channels, RRF fusion, graph traversal fallback, and generator context assembly.
2. **Algorithmic Formalization (Section III-D):** Added mathematical formulation of BM25 scoring, reciprocal rank fusion (Equation 1), and formal candidate pooling parameters ($k_1=1.5, b=0.75, k_{\text{rrf}}=60$).

*Manuscript Location:* Figure 1, Section III-B, Section III-D, Equation (1).

---

### Concern 7.3: Full Test Set Outcomes and Failure Cases
> *"The results seem cherry-picked. Provide full test set outcomes and include failure cases."*

**Response:**  
We report unaggregated, complete test outcomes across all configurations, tiers, and corpora:
- Complete breakdown across all 200 canonical queries (Table III) and 50 held-out queries (Table VII).
- Full 5-stage error taxonomy across all 374 erroneous evaluations (Table X).
- Complete distribution of failure modes and three concrete failure case studies in Section IV-G.

*Manuscript Location:* Table III, Table VII, Table X, Section IV-G.

---

### Concern 7.4: Expanded Comparison with Baseline and Trade-Offs
> *"Expand comparison with baseline and discuss any trade-offs involved (accuracy vs. speed, etc.)"*

**Response:**  
We added Section IV-H and Table XI, analyzing Pareto dominance and accuracy–latency trade-offs:
- Config B (+BM25) provides the optimal operational trade-off: +6.5 pp accuracy gain on canonical data (+30.0 pp on held-out) with only +16.5% median latency increase (0.92s vs. 0.79s).
- Config C and D (graph-enabled) are strictly Pareto-dominated on canonical data (higher latency, no accuracy advantage).

*Manuscript Location:* Section IV-H, Table XI.

---

### Concern 7.5: Cohesive Summary and Future Enhancements
> *"Summarize the entire work more cohesively and suggest future enhancements."*

**Response:**  
We expanded Section VII (Conclusion) into a cohesive multi-paragraph synthesis and added Section VIII (Future Work), proposing three concrete directions:
1. Semantic-guided graph pruning and late-interaction (ColBERT) reranking over hybrid pools.
2. Domain-adapted embedding fine-tuning and tokenization alignment for forensic identifiers.
3. Scaling evaluation across mobile images, container volumes, and APFS filesystems.

*Manuscript Location:* Section VII, Section VIII.

---

### Concern 7.6 & 7.7: Citation Formatting Consistency and Complete Author Details
> *"Ensure consistency in citation formatting and remove redundant references. Please provide full reference details; do not use 'et al.' in the author names."*

**Response:**  
We audited all 19 bibliography entries:
- Eliminated all occurrences of "et al." across the bibliography; every author is explicitly named with initials.
- Standardized journal, conference, volume, issue, and page numbers per IEEE citation style.
- Verified active HTTP 200 status for all web links.

*Manuscript Location:* Section IX (`thebibliography`).

---

### Concern 7.8 & 7.9: In-Text Callouts for All Tables and Equations
> *"In-text callouts/descriptions for Tables 1-3, 7-11 are missing in the paper. Kindly add them. Each equation should also be described."*

**Response:**  
We verified narrative callouts for all 17 structural labels in the paper:
- Every table (Table I through Table XI) has a descriptive narrative callout and analysis in the body text.
- Every equation (Equation 1: RRF, Equation 2: Hit@k, Equation 3: MRR, Equation 4: Recall@k) is formally introduced and explained.
- Automated callout audit verified 100% compliance (`audit_latex_callouts.py`).

*Manuscript Location:* Throughout Sections III, IV, and V.

---

## Reviewer #8

### Concern 8.1: Causal Isolation of BM25 vs. Full Pipeline
> *"The main comparison attributes the observed gains to the BM25-enabled configuration, but Config B changes both the retrieval method and the candidate pool. Separate the individual contributions."*

**Response:**  
We fully agree with the importance of rigorous attribution and took two decisive steps:
1. **Refined Attribution Language:** We systematically removed causal phrasing ("causes", "proves", "driving factor") throughout the manuscript, adopting precise language ("is associated with", "configuration-level improvement").
2. **Pre-Compression Candidate Expansion Ablation (Section IV-I):** We compared *Dense-20* (Hit@5=58.0%), *Dense-40* (Hit@5=58.0%), *BM25-20* (Hit@5=39.5%), and *Dense+BM25 RRF* (Hit@5=65.0%). Expanding dense candidates to 40 yielded zero retrieval gain; only the addition of BM25 lexical candidates produced the +7.0 pp Hit@5 improvement, isolating lexical complementarity as the active mechanism.
3. **Backend-Controlled Tier-2 Isolation ($N=110$):** Under invariant vector routing, Config B outperformed Config A by +3.6 pp (50.9% vs. 47.3%).

*Manuscript Location:* Abstract, Section IV-I, Section V-B, Section VI.

---

### Concern 8.2: Scope of the Single-Device Held-Out IoT Evaluation
> *"The held-out evaluation uses only one IoT surveillance corpus with 50 queries. Acknowledge this limitation clearly and tone down claims of cross-corpus generalization."*

**Response:**  
We thoroughly bounded our claims regarding Corpus 3 (HeimVision NVR):
- **Explicit Scope Limitation:** Clarified in Section III-E, Section IV-D, and Section VI that Corpus 3 serves as a *zero-shot out-of-distribution stress test* differing from NTFS corpora in operating system, filesystem, artifact topology, and provenance—not proof of universal generalization.
- **Clarified Dataset Nature:** Documented that Corpus 3 is an authentic 150 GB physical bitstream image with dual Ext3/FAT32 volumes and 17,418 carved forensic files.
- **Statistical Decisiveness:** Noted that on these 50 queries, Config B demonstrated decisive paired discordance ($b=15, c=0, p=0.000061$, Holm-adjusted $p=0.0004$).

*Manuscript Location:* Section III-E, Section IV-D, Section VI (Limitations).

---

### Concern 8.3: Absence of HYBRID Routing Intent
> *"No query in the experiments was assigned the HYBRID routing intent, despite the architecture explicitly defining it. Either evaluate it or remove it."*

**Response:**  
We retained the HYBRID definition in Figure 1 and conducted a dedicated **exploratory evaluation on 24 targeted multi-condition forensic queries** requiring joint structural and lexical matching (Section III-F):
- HYBRID achieved **62.5% accuracy** (15/24), substantially outperforming Vector alone (41.7%, 10/24) and Graph alone (37.5%, 9/24).
- In Section III-F, we explicitly emphasize that this evaluation is *strictly exploratory and hypothesis-generating*, and formally excluded from the pre-specified confirmatory family.

*Manuscript Location:* Figure 1, Section III-F.

---

### Concern 8.4: Nuancing the Graph Retrieval Negative Result
> *"The graph evaluation is restricted to NetworkX, two-hop BFS, and a fixed context-integration mechanism. Qualify the negative result to avoid over-generalization."*

**Response:**  
We carefully circumscribed our graph retrieval conclusions throughout the paper:
- **Strictly Scoped Wording:** In Abstract, Section V-B, Section VI, and Section VII, we explicitly state that findings apply strictly to *unpruned two-hop BFS on structural filesystem multigraphs with fixed top-5 context integration under observed benchmark routing*.
- **Mechanistic Hypotheses (Section V-B):** Discussed structural reasons for the negative result: (1) *context dilution* (neighboring path strings displacing relevant textual content); and (2) *chunk encapsulation* (hierarchical paths already captured in text chunk metadata).
- **Explicit Open Door:** Explicitly stated that alternative graph architectures (hierarchical community summaries, semantic pruning) may exhibit different trade-offs.

*Manuscript Location:* Abstract, Section V-B, Section VI (Limitations), Section VII.

---

### Concern 8.5: Tier-3 Evaluation Rigor and Legacy Verifier
> *"Tier-3 answers initially rely on an LLM proposition-entailment verifier. Provide a sensitivity analysis or evaluate with a stricter independent verifier."*

**Response:**  
We implemented two major verifier robustness safeguards in Section III-G and Section IV-B:
1. **Strict Independent Verifier Evaluation:** Re-evaluated all 240 Tier-3 predictions with a strict zero-repair independent judge (`gpt-4o-mini`). The strict verifier achieved **94.2% agreement** with the legacy verifier ($\kappa = 0.883$).
2. **Preserved Statistical Significance:** Under the strict verifier, Config B achieved **58.0%** overall accuracy vs. **51.0%** for Config A ($b=17, c=3, p=0.0043$), compared to $p=0.0072$ under legacy scoring.
3. **Deterministic Subset Reporting:** Isolated the 150 deterministic Tier-1/2 queries (evaluated via ground-truth regex/substring matching with zero LLM judge involvement), where Config B achieved 63.3% vs. 50.0% for Config A ($b=11, c=2, p=0.0225$).

*Manuscript Location:* Section III-G, Table III, Table VI, Table VII.

---

### Concern 8.6: Extended Retrieval Metrics
> *"Hit@5 is the only retrieval metric reported. Include Hit@1, MRR, Recall@5, and normalized exact accuracy to provide a complete picture."*

**Response:**  
We added Section IV-F and Table IX, reporting four comprehensive post-compression Layer-1 retrieval metrics across all 200 benchmark queries:
- **Hit@1:** Config A = 30.0%, Config B = **34.5%** (+4.5 pp).
- **Hit@5:** Config A = 44.0%, Config B = **49.0%** (+5.0 pp).
- **Recall@5:** Config A = 36.8%, Config B = **41.9%** (+5.1 pp, +13.9% relative).
- **Mean Reciprocal Rank (MRR):** Config A = 0.357, Config B = **0.403** (+0.046, +12.9% relative).
- Added formal mathematical definitions for MRR (Equation 3) and Recall@k (Equation 4) in Section III-H.

*Manuscript Location:* Table IX, Section III-H, Section IV-F, Equations (3)–(4).

---

### Concern 8.7: Statistical Inference, Multiplicity Correction ($m=7$), and Contrast Enumeration
> *"Clarify the statistical testing hierarchy, the role of multiplicity correction for primary vs. secondary contrasts, and enumerate all contrasts tested."*

**Response:**  
We formalized the complete statistical inference framework in Section III-J and Table IV:
1. **Pre-Specified Primary Endpoint:** Canonical A vs. B on the 200-query benchmark is the designated primary hypothesis ($p=0.0072$ legacy, $p=0.0043$ strict), evaluated without adjustment.
2. **Enumerated Secondary Family ($m=7$):** We formally enumerated all $m=7$ secondary contrasts tested and applied Holm-Bonferroni correction:
   - Overall A vs. B ($N=250$): raw $p = 0.0000$, adj. $p = 0.0000$*
   - Held-Out A vs. B ($N=50$): raw $p = 0.0001$, adj. $p = 0.0004$*
   - Held-Out A vs. D ($N=50$): raw $p = 0.0002$, adj. $p = 0.0012$*
   - Held-Out Tier-1 A vs. B ($N=20$): raw $p = 0.0039$, adj. $p = 0.0156$*
   - Canonical A vs. D ($N=200$): raw $p = 0.0414$, adj. $p = 0.1242$
   - Canonical Tier-1 A vs. B ($N=40$): raw $p = 0.1250$, adj. $p = 0.2500$
   - Canonical A vs. C ($N=200$): raw $p = 1.0000$, adj. $p = 1.0000$

*Manuscript Location:* Section III-J, Table IV.

---

### Conclusion

The revised manuscript thoroughly addresses all issues raised by the reviewers while remaining within the strict 8-page IEEE conference format. We believe these revisions significantly strengthen the empirical grounding, statistical rigor, and clarity of our contributions.
"""

def generate_crisp():
    target_md = ROOT / "docs" / "author_response.md"
    target_md.write_text(CRISP_MD.strip() + "\n", encoding="utf-8")
    print(f"Written crisp author response to {target_md}")
    words = len(CRISP_MD.split())
    lines = len(CRISP_MD.splitlines())
    print(f"New statistics: {words} words, {lines} lines (previously 7,389 words, 428 lines)")

if __name__ == "__main__":
    generate_crisp()
