# Author Response to Reviewers

**Paper ID:** 2202  
**Paper Title:** An Empirical Evaluation of Dense, Sparse, and Graph-Enabled Retrieval for Digital Forensic Question Answering  
**Conference:** International Conference on Intelligent Computing and Secure Communication Systems (ICICSCS 2026)  
**Organizer:** Jain Institute of Technology, Davangere  
**Conference Dates:** October 30–31, 2026  

&nbsp;

We sincerely thank the reviewers for their detailed and constructive feedback. We have revised the manuscript substantially in response to the comments. For clarity, each point below presents the original Concern, our Response, and the Location of Changes in the revised manuscript.

## Reviewer #6 - Major Revision

### Point 1
**Concern:** The validation partition and configuration design still contain confounding factors because graph-enabled configurations may invoke different fallback paths under the same router. A dedicated oracle-routing or backend-forced experiment is needed to separate router quality from retrieval-backend capability.

**Our Response:** We agree that the original comparison did not fully separate retrieval-backend capability from router behavior. We therefore added router-invariant and oracle-routing analyses. Dense-40 produced identical top-5 results to Dense-20, while BM25 reciprocal-rank fusion changed the retrieval candidate pool. An answer-aware oracle for A+B reached 59%, compared with 50.5% for A+C, and an evidence-retrieval oracle reached 58%. We also report the router-invariant Tier-2 analysis separately. These experiments allow the observed retrieval and routing effects to be discussed without treating the complete A-to-B difference as a pure causal effect of BM25.

**Location of Changes:** Section III-A, End-to-End System Configurations; Section III-F, Query Routing and Fallback; Section IV-I, Backend-Controlled, Isolation, and Oracle-Routing Analysis; Table VIII; Abstract.

### Point 2
**Concern:** The human audit covers only 60 predictions, and the manuscript itself notes that this supports calibration rather than population-level evaluator reliability. A larger audit stratified by corpus, tier, and configuration would provide stronger evidence for the automated judging procedure.

**Our Response:** We expanded the blinded forensic-expert audit from 60 to 120 items with stratified sampling. The revised audit achieved 96.7% agreement, Cohen's kappa of 0.933, and a bootstrap confidence interval of [0.864, 0.983].

**Location of Changes:** Section III-H, Generation and Evaluation Protocol; expanded 120-item audit description; Table V, Expanded Human Audit vs. Automated Judge Confusion Matrix.

### Point 3
**Concern:** The accuracy improvement from 50.5% to 57.0% on the canonical benchmark is statistically significant, but the absolute performance remains modest for a forensic QA setting. The manuscript should include a deeper per-query error analysis to identify whether failures originate from routing, retrieval, chunking, generation, or evaluation.

**Our Response:** We added a detailed error taxonomy over 800 canonical configuration-query outcomes. Of 374 errors, candidate retrieval misses accounted for 237 (63.4%), generation errors for 54 (14.4%), chunking representation losses for 41 (11.0%), fallback/routing limitations for 27 (7.2%), and evaluation discrepancies for 15 (4.0%). We present retrieval errors as the largest observed error category in this evaluation rather than as a universal bottleneck. We also added representative failure cases.

**Location of Changes:** Section IV-G, Error Decomposition; Table XI, Root-Cause Error Taxonomy Across Pipeline Stages; qualitative examples immediately following Table XI; Section VII, Conclusion.

### Point 4
**Concern:** The latency comparison reports mean and standard deviation only. No percentile latency, cold-start behavior, indexing cost, graph-construction overhead, memory usage, or throughput under concurrent queries is reported, so the operational cost comparison remains incomplete.

**Our Response:** We expanded the systems evaluation to report p50, p90, p95, and p99 latency, together with indexing cost, memory usage, concurrent throughput, cold-start behavior, and graph overhead. Latency generally increased with structural pipeline complexity. The revised discussion now makes the measured accuracy-versus-operational-cost trade-offs explicit.

**Location of Changes:** Section IV-H, Latency Profiling; Table XII, Wall-Clock Latency Percentiles and Trade-Off Analysis; operational-overhead paragraph covering indexing, memory, throughput, and cold start.

### Point 5
**Concern:** The public canonical corpora may have been seen during training of the general-purpose language models used for routing and generation. Since this potential memorization effect cannot be excluded, the manuscript should more clearly separate retrieval performance from possible model prior knowledge.

**Our Response:** We added an empty-context probe over the canonical evaluation set. It produced 0/200 correct answers, with a Wilson interval of [0, 1.9] percentage points. We report that there was no observed evidence of correct parametric recall under this probe, while explicitly noting that this cannot establish the absence of memorization in general.

**Location of Changes:** Section IV-I, Backend-Controlled, Isolation, and Oracle-Routing Analysis; empty-context control; Section VI, Limitations.

### Point 6
**Concern:** Several references are arXiv/preprint entries, including [2], [3], [4], [8], [10], and [15]. Where archival versions are available, the bibliography should be updated and standardized, especially for works used to position the graph-RAG and adaptive-routing contributions.

**Our Response:** We reviewed the cited preprints and updated the bibliography where archival versions were available. We also standardized the reference formatting and corrected the Adaptive-RAG page range. The GraphRAG entry was expanded to include the full author list and publication information.

**Location of Changes:** Section II, Related Work; References [2]–[15], especially [2], [3], [4], [8], [10], and [15].

## Reviewer #7 - Minor Revision

### Point 1
**Concern:** Provide a flow from general to specific. Currently, multiple ideas are introduced without a clear transition.

**Our Response:** We revised the introduction and related sections to create a clearer progression from digital-forensic question answering, to the retrieval problem, to the dense/sparse/graph comparison, and finally to the specific experimental questions addressed in the paper.

**Location of Changes:** Section I, Introduction, especially the problem framing, contribution list, RQ1–RQ4, and final roadmap paragraph.

### Point 2
**Concern:** It lacks sufficient depth in algorithm explanation. A block diagram could clarify the workflow.

**Our Response:** We expanded the algorithm and system description and clarified retrieval, routing, graph construction, context assembly, generation, and evaluation. The workflow diagram and accompanying text now make the execution path and component relationships explicit.

**Location of Changes:** Section III-A, End-to-End System Configurations; Fig. 1, End-to-End System Architecture; Sections III-C–III-F.

### Point 3
**Concern:** The results seem cherry-picked. Provide full test set outcomes and include failure cases.

**Our Response:** We now report the complete canonical evaluation across 200 queries, the independent 50-query held-out IoT evaluation, and configuration-level outcomes. The error taxonomy reports failures rather than focusing only on successful cases. Exploratory HYBRID results are explicitly separated from the primary benchmark.

**Location of Changes:** Section IV-A, Canonical Benchmark; Section IV-B, Per-Dataset Accuracy; Section IV-E, Held-Out IoT Corpus; Section IV-G, Error Decomposition; Tables VI–XI; Section III-F for the exploratory HYBRID qualification.

### Point 4
**Concern:** Expand comparison with baseline and discuss any trade-offs involved (accuracy vs. speed, etc.)

**Our Response:** We expanded the baseline and systems discussion. The revised paper reports answer accuracy alongside Hit@1, Hit@5, Recall@5, MRR, percentile latency, indexing cost, memory, and throughput, making the accuracy-speed trade-off more transparent.

**Location of Changes:** Section IV-F, Retrieval Coverage and Quality; Section IV-H, Latency Profiling; Table X; Table XII; Section V-D, Operational Recommendations.

### Point 5
**Concern:** Summarize the entire work more cohesively and suggest future enhancements.

**Our Response:** We revised the conclusion to summarize the research question, experimental findings, and limitations in a more connected manner. Future work is tied directly to observed limitations, including broader forensic corpora, semantic graph pruning, late-interaction reranking, domain-adapted embeddings, and additional filesystems.

**Location of Changes:** Section VII, Conclusion; Section VIII, Future Work.

### Point 6
**Concern:** Ensure consistency in citation formatting and remove redundant references from the same author group.

**Our Response:** We performed a full reference consistency pass, removed redundant entries, and standardized citation formatting throughout the manuscript.

**Location of Changes:** Section II, Related Work; References section, [1]–[19].

### Point 7
**Concern:** Please provide the full reference details; do not use “et al.” in the author names.

**Our Response:** We expanded bibliography entries to provide the full author lists where the reference metadata permits and removed abbreviated “et al.” author presentation from the bibliography.

**Location of Changes:** References [1]–[19], with particular attention to the GraphRAG, RAG, retrieval, and adaptive-routing references.

### Point 8
**Concern:** In-text callouts/descriptions for Tables 1-3, 7-11 are missing in the paper. Kindly add them.

**Our Response:** We added explicit in-text callouts and descriptions so that each requested table is introduced and discussed in the surrounding text.

**Location of Changes:** Table I: Section II; Tables II–III: Section III; Tables VII–XI: Section IV, including Sections IV-B, IV-C, IV-E, IV-F, and IV-G.

### Point 9
**Concern:** Each equation must include a corresponding in-text callout.

**Our Response:** We reviewed the numbered equations and added corresponding in-text references so that each equation is introduced or discussed from the surrounding text.

**Location of Changes:** Section III-D, Eq. (1) for RRF; Section III-I, Eqs. (2)–(4) for Hit@k, MRR, and Recall@k.

## Reviewer #8 - Major Revision

### Point 1
**Concern:** The main comparison attributes the observed gains to the BM25-enabled configuration, but Config B differs from Config A at the complete pipeline level because the shared router and fallback behavior can change execution paths. The study therefore does not isolate a pure causal effect of BM25 itself.

**Our Response:** We agree and revised the causal wording. The router-invariant and oracle-routing analyses separate retrieval behavior from downstream routing as far as the evaluated pipeline permits. The deterministic T1/T2 analysis gives B an 11-to-2 discordant-pair advantage over A (McNemar p=.0225; Holm-adjusted p=.0900 for the secondary family), while the router-invariant Tier-2 subset gives b=5 and c=1 (p=.2188). These results are described as evidence about observed pipeline behavior rather than proof that BM25 alone causes the complete answer-level improvement.

**Location of Changes:** Abstract; Section III-A and III-F; Section IV-C, Statistical Significance Hierarchy; Section IV-I, Backend-Controlled, Isolation, and Oracle-Routing Analysis; Section V-A, BM25 Performance Across Corpora.

### Point 2
**Concern:** The held-out evaluation uses only one IoT surveillance corpus with 50 queries. Although it is independent from the canonical benchmark, this single-device validation is too limited to establish generalization across broader forensic devices, operating systems, artifact types, or acquisition conditions.

**Our Response:** We expanded the evaluation to 250 grounded queries in total: 200 canonical NTFS queries and 50 independently held-out IoT queries. On the held-out IoT set, A improved from 12% to 42% with B; the discordant-pair comparison had b=15 and c=0, exact p=6.1e-5, Holm-adjusted p=.0004. We narrowed the generalization language so the result is treated as evidence on the evaluated held-out corpus, not as validation across the broader device and acquisition space.

**Location of Changes:** Abstract; Section III-G, Benchmark Corpora and Construction; Table III; Section IV-E, Held-Out IoT Corpus; Section VI, Limitations; Section VII, Conclusion.

### Point 3
**Concern:** No query in the experiments was assigned the HYBRID routing intent, despite the architecture explicitly supporting GRAPH, VECTOR, and HYBRID modes. As a result, the effectiveness of hybrid routing is not actually evaluated and the routing design remains only partially validated.

**Our Response:** We now state this limitation explicitly: the primary benchmark contains zero HYBRID queries. We additionally report a post-hoc exploratory analysis of 24 synthesized cross-modal queries under forced retrieval paths. HYBRID achieved 62.5% (15/24), compared with 41.7% for VECTOR and 37.5% for GRAPH. Because these queries were synthesized after the primary evaluation, we clearly label the analysis exploratory and hypothesis-generating rather than confirmatory.

**Location of Changes:** Section III-F, Query Routing and Fallback; Fig. 1 caption; exploratory 24-query analysis; Section VIII, Future Work.

### Point 4
**Concern:** The graph evaluation is restricted to NetworkX, two-hop BFS, and a fixed context-integration mechanism. Since alternative graph traversal, semantic pruning, adaptive depth, or graph-specific retrieval strategies are not tested, the negative result should not be generalized to graph-augmented RAG as a whole.

**Our Response:** We narrowed the graph conclusion accordingly. The result applies only to the evaluated unpruned two-hop NetworkX BFS over structural filesystem multigraphs, using the fixed top-5 context and shared routing. We do not generalize the observed negative result to graph-augmented RAG as a whole. The oracle-routing analysis yielded zero additional correct answers from selecting the evaluated graph backend over dense retrieval alone under the observed benchmark execution paths.

**Location of Changes:** Section III-E, Structured Knowledge Graph; Section IV-I, oracle-routing analysis; Section V-B, Graph Retrieval Negative Result; Section VI, Limitations.

### Point 5
**Concern:** Tier-3 answers initially rely on a legacy LLM proposition-entailment verifier that permits minor answer correction. This makes the evaluation less strict than the deterministic scoring used for Tiers 1 and 2 and introduces evaluator dependence into part of the reported accuracy.

**Our Response:** We repeated the Tier-3 evaluation using gpt-4o-mini under a strict zero-answer-repair protocol. The strict scores were 51.0% for A and 58.0% for B, with McNemar p=.0043. The revised manuscript reports the strict result separately from the legacy evaluation, making the scoring distinction explicit.

**Location of Changes:** Section III-H, Generation and Evaluation Protocol; Table IV (Matching Rules); Table VI (Canonical Benchmark Accuracy); Section IV-A and IV-C, strict Tier-3 re-evaluation and statistical sensitivity analysis.

### Point 6
**Concern:** Hit@5 is the only retrieval metric reported, while Hit@1, MRR, Recall@5, and normalized exact accuracy are not measured. This limits analysis of ranking quality and makes it difficult to determine whether failures arise from retrieval ordering, missing evidence, or generation.

**Our Response:** We added Hit@1, Hit@5, Recall@5, and MRR. On the canonical evaluation, Hit@1 increased from 30.0% to 34.5%, Hit@5 from 44.0% to 49.0%, Recall@5 from 36.8% to 41.9%, and MRR from 0.357 to 0.403. We also distinguish candidate retrieval, generation, chunking representation, evaluation, and fallback/routing errors in the expanded error analysis.

**Location of Changes:** Section III-I, Retrieval Quality Metrics; Eqs. (2)–(4); Section IV-F, Retrieval Coverage and Quality; Table X; Section IV-G, Error Decomposition.

## Closing

We appreciate the reviewers' detailed comments. The revised manuscript makes the experimental controls, evaluation scope, failure modes, systems measurements, and limitations substantially more explicit. Where a requested analysis was outside the original benchmark design, such as HYBRID routing, we have clearly separated exploratory evidence from the primary evaluation.
