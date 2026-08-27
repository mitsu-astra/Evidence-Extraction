import re
import sys

with open('research_paper.md', 'r') as f:
    text = f.read()

def replace(pattern, repl):
    global text
    # Convert pattern to a regex that ignores whitespace differences
    regex_pattern = r'\s+'.join(re.escape(word) for word in pattern.split())
    if not re.search(regex_pattern, text):
        print(f"WARNING: Could not find:\n{pattern}")
    else:
        text = re.sub(regex_pattern, repl, text, count=1)

def replace_all(pattern, repl):
    global text
    regex_pattern = r'\s+'.join(re.escape(word) for word in pattern.split())
    if not re.search(regex_pattern, text):
        print(f"WARNING: Could not find:\n{pattern}")
    else:
        text = re.sub(regex_pattern, repl, text)

# 1. & 52. Abstract modifications
replace(
    "We compare four end-to-end retrieval configurations combining dense vector retrieval, BM25 lexical retrieval, and structured graph traversal across 55 summary/aggregation queries (Tier 1), 135 exact keyword/identifier queries (Tier 2), and 60 relational multi-hop queries (Tier 3).",
    "This work presents an empirical evaluation of four end-to-end retrieval configurations across 250 grounded queries comprising 55 summary/aggregation queries (Tier 1), 135 exact keyword/identifier queries (Tier 2), and 60 relational multi-hop queries (Tier 3). The primary pre-specified statistical comparison uses the 200-query canonical subset (Jimmy Wilson E01 and NPS 2008 Jean), while the full 250-query benchmark additionally includes the independent, sequestered HeimVision K9604-W corpus."
)

replace(
    "This work presents an empirical evaluation of dense-sparse hybrid retrieval and graph-augmented retrieval across 250 grounded queries",
    "This work presents an empirical evaluation of four end-to-end retrieval configurations across 250 grounded queries"
)

# 51. Entire results paragraph of the abstract
abstract_results_old = "On the 200-query canonical benchmark, the BM25-enabled end-to-end configuration demonstrated substantially better overall accuracy from 50.5% to 57.0%, with a statistically significant paired difference under an exact two-sided McNemar test using the binomial distribution (p = 0.0072) in the pre-specified primary evaluation. On the independent, sequestered HeimVision corpus, the improvement is larger, increasing accuracy from 12.0% to 42.0% (exact two-sided McNemar p = 6.1 × 10⁻⁵, Holm-Bonferroni adjusted p = 0.0004). Candidate-evidence retrieval shows a corresponding improvement in Hit@5, rising from 18.0% to 46.0% on HeimVision and from 38.8% to 48.4% overall. Across individual corpora, the BM25-enabled configuration demonstrated the largest accuracy differences on large corpora with high lexical competition (NPS Jean: 49.0% to 60.0%, +11.0 pp; HeimVision: 12.0% to 42.0%, +30.0 pp) compared to the smaller corpus (Jimmy Wilson: 52.0% to 54.0%, +2.0 pp). In contrast, in the evaluated implementation, in-memory graph augmentation failed to demonstrate an accuracy benefit and increased latency: the full tri-component configuration required 2.08×--2.27× the Dense-only latency, while Dense + Graph required 1.45×--1.46×. These results suggest that lexical retrieval is particularly valuable when queries depend on exact tokens, identifiers, and corpus-specific lexical signals, especially in larger heterogeneous corpora, while the utility of graph augmentation remains sensitive to graph construction and context integration."
abstract_results_new = "On the 200-query canonical benchmark, the BM25-enabled configuration increased accuracy from 50.5% to 57.0%, with a statistically significant paired difference under the pre-specified exact two-sided McNemar test (p = 0.0072). On the independent, sequestered HeimVision corpus, accuracy increased from 12.0% to 42.0% (exact two-sided McNemar p = 6.1 × 10⁻⁵; Holm-adjusted p = 0.0004). Candidate-evidence Hit@5 increased from 38.8% to 48.4% overall and from 18.0% to 46.0% on HeimVision. The observed BM25-enabled accuracy improvement was largest on NPS Jean (+11.0 percentage points) and HeimVision (+30.0 percentage points), compared with +2.0 percentage points on Jimmy Wilson. Graph-enabled configurations did not demonstrate an accuracy advantage in the evaluated implementation and introduced substantial latency, while the BM25-enabled configuration increased measured mean latency by only approximately 10%–12% over Dense Only."
replace(abstract_results_old, abstract_results_new)

# 2. 1,000 paired system predictions -> 1,000 configuration-query evaluations
replace_all("1,000 paired system predictions", "1,000 configuration-query evaluations")

# 3. Fix router terminology
replace("Queries are classified using an LLM router (openai/gpt-oss-20b) into three primary intents:", "Queries are classified using an LLM router (openai/gpt-oss-20b) into three possible intents:")
replace("Across the 200 canonical queries, the router assigned GRAPH intent to 40 queries (20.0%) and VECTOR intent to 160 queries (80.0%). On HeimVision (N=50), GRAPH intent was assigned to 16 queries (32.0%) and VECTOR intent to 34 queries (68.0%).", "Across the 200 canonical queries, the observed router assignments were GRAPH for 40 queries (20.0%) and VECTOR for 160 queries (80.0%); no queries were assigned HYBRID intent. On HeimVision (N=50), the observed assignments were GRAPH for 16 queries (32.0%) and VECTOR for 34 queries (68.0%); no queries were assigned HYBRID intent.")

# 4. Fix most tier-3 queries
replace("Config B disables BM25 for queries routed to GRAPH. Consequently, while Config B provides BM25 fusion for Tier-1 and Tier-2 queries (which are routed to VECTOR or KEYWORD intents), it falls back to Dense-only retrieval for GRAPH-routed queries (such as most Tier-3 queries).", "Config B disables BM25 for queries routed to GRAPH. Consequently, while Config B provides BM25 fusion for Tier-1 and Tier-2 queries (which are routed to VECTOR or KEYWORD intents), it falls back to Dense-only retrieval for GRAPH-routed queries. In the observed benchmark, queries were routed only to GRAPH or VECTOR. GRAPH-routed queries in Config B fell back to Dense-only retrieval because graph retrieval was disabled.")

# 5. Config labels
# We need to replace Config B (Dense + BM25) and Config C, D
text = re.sub(r'Config\s+B\s*\(Dense\s*\+\s*BM25\)', 'Config B (BM25-Enabled Hybrid)', text)
text = re.sub(r'Config\s+C\s*\(Dense\s*\+\s*Graph\)', 'Config C (Graph-Enabled)', text)
text = re.sub(r'Config\s+D\s*\(Tri-Comp(onent)?\)', 'Config D (All Backends)', text)
text = re.sub(r'Config\s+D\s*\(Tri-Modal\)', 'Config D (All Backends)', text)
text = re.sub(r'Config\s+D\s*\(Tri\)', 'Config D (All Backends)', text)

# 6. Rewrite configuration description for D
replace("Config D (All Backends): Full end-to-end pipeline combining dense vector, BM25 sparse, and structured graph traversal under LLM query routing.", "**Config D (All Backends):** Full end-to-end pipeline in which dense retrieval, BM25 retrieval, and graph traversal are available to the LLM query router. The router determines the retrieval path, and therefore not all three retrieval components necessarily execute for every query.")

# 7. Causal language around BM25
replace("BM25 mitigates this by anchoring retrieval to rare lexical tokens,", "The BM25-enabled configuration appears to mitigate this failure mode by anchoring retrieval to rare lexical tokens,")
replace("Dense + BM25 hybrid retrieval achieves statistically significant accuracy gains", "The BM25-enabled configuration achieves statistically significant accuracy gains")
replace("Dense + BM25 achieves a statistically significant overall accuracy gain", "The BM25-enabled configuration achieves a statistically significant overall accuracy gain")
replace("Dense + BM25 achieved 48.40% overall Hit@5", "The BM25-enabled configuration achieved 48.40% overall Hit@5")
replace("Dense + BM25 providing the most favorable accuracy–latency trade-off", "the BM25-enabled configuration providing the most favorable accuracy–latency trade-off")

# 8. RQ1 wording
replace("RQ1: Does the BM25-enabled configuration demonstrate a statistically significant accuracy gain over dense semantic retrieval across forensic query types?", "**RQ1:** Does the BM25-enabled configuration demonstrate a statistically significant overall accuracy gain over Dense Only on the pre-specified canonical benchmark, and how does the observed difference vary across forensic query tiers?")

# 9. RQ2 wording
replace("RQ2: Under what conditions does graph-augmented retrieval provide measurable benefits on relational forensic queries, and does it justify its operational latency overhead?", "**RQ2:** Does graph-enabled retrieval provide a measurable accuracy benefit on relational forensic queries in the evaluated implementation, and does any observed benefit justify its additional latency?")

# 10. RQ3 wording
replace("RQ3: Does dense-sparse hybrid retrieval transfer effectively to modern, sequestered IoT forensic disk images across non-Windows filesystems (Linux Ext3 and FAT32) without corpus-specific retraining?", "**RQ3:** Does the BM25-enabled retrieval configuration transfer effectively to the modern, sequestered HeimVision IoT forensic corpus across Linux Ext3 and FAT32 filesystems without corpus-specific retraining or parameter tuning?")

# 11 & 30. Graph statement (done in abstract replace mostly, but will double check if it appears elsewhere)

# 12. Graph conclusion
replace("Graph-augmented retrieval did not demonstrate an accuracy benefit on relational queries in the evaluated implementation, while imposing a 2.08×--2.27× latency penalty in the full tri-component configuration.", "Graph-enabled retrieval did not demonstrate an accuracy benefit in the evaluated benchmark, including the evaluated relational-query subset, while imposing a 2.08×–2.27× latency penalty in the full all-backend configuration.")

# 13. Layer-3 verification judge
replace_all("Layer-3 verification judge", "Tier-3 proposition-entailment judge")

# 14. Fix temperature inconsistency. We checked run_ablation_study.py and rag_engine.py - in rag_engine it says temperature=0.1. We will update Table 3.1
replace("Tier-3 Judge | openai/gpt-oss-120b | Proposition entailment (Groq API)", "Tier-3 Judge | openai/gpt-oss-120b | Proposition entailment (Groq API, temp=0.1)")
# And in 3.8
replace("Context-grounded answer synthesis via openai/gpt-oss-120b (temperature 0.0).", "Context-grounded answer synthesis via openai/gpt-oss-120b (temperature 0.0).") # Keep this, only Tier 3 Judge changes

# 15. zero-temperature deterministic
replace_all("deterministic judge", "judge") # Actually "deterministic judge" might not be in the file text, let's search for it.
replace_all("zero-temperature deterministic", "judge")

# 16. Human-audit interpretation
replace("providing preliminary evidence of agreement between the automated judge and human adjudication.", "indicating substantial agreement between the automated judge and the blinded human audit in this calibration sample (κ = 0.864).")

# 17. Self preference bias
replace_all("self-preference bias", "potential model-family bias")
replace("self-judging carries a potential self-preference bias", "using the same model family for generation and evaluation introduces a potential model-family bias")
replace("self-judging carries a potential model-family bias", "using the same model family for generation and evaluation introduces a potential model-family bias")

# 18. Fix Table 3.5 graph node counts
replace("HAS_USER, and HAS_INSTANCE.", "HAS_USER, and HAS_INSTANCE. Graph node counts exceed file/chunk counts because the graph contains both file nodes and structural metadata entities such as filesystem, user, extension-count, and instance nodes.")

# 19. Graph construction wording
replace("extracts neighbor node attributes, and appends the subgraph metadata to the retrieved context window alongside vector chunks.", "extracts attributes from traversed neighbor nodes and appends the resulting structural metadata to the retrieved context alongside vector-retrieved chunks.")

# 20. Graph augmentation claim
replace("When injected alongside vector chunks, these broader graph contexts may displace specific evidence chunks, distracting the LLM from exact factual extraction.", "When injected alongside vector chunks, these broader graph contexts could increase contextual competition and potentially reduce the relative salience of specific evidence chunks. This mechanism was not directly measured in the present experiments.")

# 21. Hit@5 is necessary
replace("This indicates that candidate evidence retrieval quality is necessary but insufficient:", "This indicates that candidate evidence retrieval coverage is informative but insufficient to fully characterize downstream answer quality:")

# 22. Fix sentence
replace("even when relevant evidence chunks are retrieved in the top 5,", "even when an annotated supporting chunk is retrieved in the top 5,")

# 23. Standardize on Dense + BM25
replace("Standardize on Dense + BM25 with Reciprocal Rank Fusion for forensic disk image QA.", "**Use a BM25-enabled dense-sparse configuration with Reciprocal Rank Fusion as a strong default baseline for forensic disk-image QA, subject to validation on the target corpus and workload.**")

# 24. Recommendation #2
replace("Do not assume that graph augmentation improves forensic QA; evaluate it against a strong dense-sparse baseline under the target workload, as graph traversal introduces substantial latency (over 2×) without demonstrating accuracy gains on this benchmark.", "Do not assume that graph augmentation improves forensic QA. In this implementation, graph-enabled configurations incurred approximately 1.45×–1.46× latency in the dual-component comparison and 2.08×–2.27× latency in the all-backend configuration without demonstrating an accuracy advantage.")

# 25. 2x2 configuration matrix
replace("four end-to-end system configurations within a unified RAG framework:", "four end-to-end availability configurations within a unified RAG framework, defined by whether BM25 and graph retrieval are available to the shared query-routing pipeline:")

# 26. Strictly isolated interventions
replace("Methodological Scope Note: Because the LLM router dictates backend invocation and triggers deterministic fallback when a modality is disabled, these four configurations represent end-to-end system variants rather than strictly isolated, additive retrieval-component interventions. Configuration D evaluates the interaction of the router with all available backends, rather than a strict additive combination of B and C.", "")
replace("3.1 End-to-End System Configurations\n\nThe evaluation pipeline compares four distinct", "3.1 End-to-End System Configurations\n\n**Important interpretation note.** The configurations are end-to-end backend-availability variants rather than strictly isolated component ablations. Because the same router determines which backend is invoked, enabling or disabling a backend can change the execution path for a query through deterministic fallback.\n\nThe evaluation pipeline compares four distinct")

# 27 & 28. System-level BM25 contrast
replace("These descriptive contrasts should not be interpreted as causal component effects because routing and fallback behavior differ across configurations. They are reported descriptively; formal hypothesis testing was conducted on paired configuration contrasts.", "This contrast is descriptive only and should not be interpreted as an independently estimated causal effect of BM25 because routing and fallback behavior vary by configuration.")
replace("((50.5% + 57.0%)/2) = −1.00 percentage points.", "((50.5% + 57.0%)/2) = −1.00 percentage points. This contrast is descriptive only and should not be interpreted as a causal estimate of the graph component.")

# 29. Title
replace("Evaluating Dense-Sparse and Graph-Augmented Retrieval for Digital Forensic Question Answering", "An Empirical Evaluation of Dense-Sparse and Graph-Enabled Retrieval for Digital Forensic Question Answering")

# 31. larger heterogeneous corpora
replace("especially in larger heterogeneous corpora", "particularly in the evaluated larger corpora with strong lexical retrieval demands")

# 32. Corpus size causes degradation
replace("The observed degradation is consistent with increased lexical competition and semantic ambiguity as corpus size grows, although embedding-space dispersion was not directly measured.", "The observed pattern is consistent with increased lexical competition and semantic ambiguity in larger corpora; however, these mechanisms were not directly measured and therefore remain hypotheses rather than demonstrated causal explanations.")

# 33. HeimVision generalization
replace("evaluation across a different filesystem environment (Linux Ext3 + FAT32)", "evaluation on a previously sequestered IoT surveillance-device corpus spanning Linux Ext3 and FAT32")

# 34. without parameter tuning
replace("without corpus-specific retraining or parameter tuning:", "without corpus-specific selection of the embedding model, chunking boundaries, BM25 parameters, or routing rules:")

# 35. Statistical language canonical
replace("Confirming that dense-sparse hybrid retrieval provides a statistically significant accuracy improvement (p < 0.01) over dense retrieval alone in the primary pre-specified evaluation.", "The result provides evidence that the BM25-enabled configuration achieved a statistically significant improvement over Dense Only on the pre-specified canonical benchmark.")

# 36. HeimVision result
replace("BM25 achieves 66.7% vs. 6.7%", "The BM25-enabled configuration achieved 66.7% versus 6.7% for Dense Only")

# 37. confusing sentence
replace("adding Graph to Dense+BM25 was associated with a decrease from 40.0% (4/10) to 30.0% (3/10) (1 loss, 0 wins, exact binomial; reported descriptively).", "Config D achieved 30.0% versus 40.0% for Config B; this difference is descriptive because the two configurations can invoke different retrieval paths under the shared router.")

# 38. Table 4.5 interpretation
replace("BM25-enabled configuration demonstrated substantially higher candidate retrieval Hit@5 from 18.00% to 46.00% (+28.00 pp). Across all 250 queries, The BM25-enabled configuration achieved a Hit@5 of 48.40%, up from 38.80% (+9.60 pp).", "The BM25-enabled configuration achieved higher Hit@5 than Dense Only, although the configuration remained subject to the shared router and its fallback mechanics. On HeimVision, Hit@5 increased from 18.00% to 46.00% (+28.00 pp). Across all 250 queries, the BM25-enabled configuration achieved a Hit@5 of 48.40%, up from 38.80% (+9.60 pp).")

# 39. Latency statement
replace("while adding only 10%--12% latency overhead", "while increasing measured mean end-to-end latency by approximately 10%–12%")
replace("while adding only 10%–12% latency overhead", "while increasing measured mean end-to-end latency by approximately 10%–12%")

# 40. Top Acc
replace_all("Top Acc", "Highest Accuracy")

# 42. Explain Config C and A
replace("The sequestered HeimVision dataset provides", "The identical aggregate accuracy reflects the observed predictions rather than an assumption that graph retrieval was unused; graph-enabled execution was available to the router in Config C. The sequestered HeimVision dataset provides")

# 43 & 44. Graph retrieval on relational queries
replace("3.7.1 Tier Stratification & Dataset Distribution", "3.7.1 Tier Stratification & Dataset Distribution\n**Tier labels and router intents represent different dimensions.** Tier 1–3 labels were assigned during benchmark construction based on the information requirement of each query, whereas GRAPH, VECTOR, and HYBRID are runtime routing decisions produced by the LLM router. Therefore, a Tier-3 relational query is not necessarily routed to the graph backend.\n")

# 44
replace_all("graph-augmented retrieval ... on relational queries", "graph-enabled retrieval on queries requiring relational or multi-artifact reasoning")

# 45. HYBRID mismatch
replace("HYBRID: Complex forensic reasoning requiring both structural metadata and specific content.", "HYBRID: Complex forensic reasoning requiring both structural metadata and specific content. Although HYBRID was defined as a valid routing class, no benchmark queries were assigned this class in the observed evaluation runs.")

# 46. Rejection string
replace("Exact substring matching. If the model outputs the rejection string, or if the string is contained within the output, the answer is flagged as a hallucination.", "The verifier output was checked for the rejection string using the pre-specified substring rule.")

# 48. Fixed random seed
replace("All experiments used a fixed random seed of 42.", "All locally controlled sampling procedures and benchmark sampling used random seed 42.")

# 49. statistically significant across query types
replace_all("statistically significant improvement across query types", "statistically significant overall canonical improvement")

# 50. Conclusion
old_conclusion = r"7\. Conclusion\n\nThis paper presented an empirical evaluation of hybrid dense-sparse\nretrieval versus graph-augmented RAG across 250 queries grounded in three\nforensic disk images \(Jimmy Wilson, NPS Jean, and HeimVision DVR\)\.\n\nOur results demonstrate that:\n1\. Dense \+ BM25 hybrid retrieval achieves statistically significant\naccuracy gains over dense retrieval in the pre-specified primary test on\ncanonical data \(p = 0\.0072\) and in sequestered IoT testing \(Holm-adjusted\np = 0\.0004\)\.\n2\. Graph-augmented retrieval did not demonstrate an accuracy benefit on\nrelational queries in the evaluated implementation, while imposing a\n2\.08×--2\.27× latency penalty in the full tri-component configuration\.\n3\. Both Config A and Config B define the non-dominated frontier, with\nDense \+ BM25 providing the most favorable accuracy–latency trade-off for\ndigital forensic question answering\."
new_conclusion = """7. Conclusion

This study presented an empirical evaluation of dense-only, BM25-enabled, graph-enabled, and all-backend retrieval configurations for digital forensic question answering across 250 grounded queries from three forensic disk-image corpora.

First, the BM25-enabled configuration achieved higher end-to-end accuracy than Dense Only on the pre-specified 200-query canonical benchmark, increasing accuracy from 50.5% to 57.0%. The paired difference was statistically significant under the exact two-sided McNemar test (p = 0.0072). The same configuration achieved a larger improvement on the sequestered HeimVision corpus, increasing accuracy from 12.0% to 42.0% (Holm-adjusted p = 0.0004).

Second, BM25-enabled retrieval also improved candidate-evidence coverage, increasing overall Hit@5 from 38.8% to 48.4% and HeimVision Hit@5 from 18.0% to 46.0%. These retrieval and end-to-end results indicate that lexical retrieval can be particularly valuable for forensic workloads containing exact paths, identifiers, hashes, filenames, and other corpus-specific lexical signals.

Third, graph-enabled configurations did not demonstrate an accuracy advantage in the evaluated implementation. Graph-enabled retrieval increased measured latency substantially, with the graph-only augmentation configuration requiring approximately 1.45×–1.46× the Dense Only latency and the all-backend configuration requiring approximately 2.08×–2.27×. These results should be interpreted as evidence about the evaluated graph construction, traversal, routing, and context-integration design rather than as evidence that graph retrieval is universally ineffective.

Finally, the observed accuracy–latency frontier consisted of Dense Only as the fastest configuration and the BM25-enabled configuration as the highest-accuracy configuration. Under the evaluated workload, the BM25-enabled configuration therefore provides the strongest empirical accuracy–latency trade-off, while graph augmentation warrants further investigation with improved graph construction, routing, and context-integration strategies."""
replace(old_conclusion, new_conclusion)

# 52. handled

# 53.
replace("hypothesizing that knowledge graphs are essential for multi-hop reasoning", "proposing that knowledge graphs can improve multi-hop reasoning")

# 54.
replace("full forensic disk-image corpora", "parsed forensic report corpora derived from complete disk images")
replace("full forensic disk image corpora", "parsed forensic report corpora derived from complete disk images")

# 55. 
replace("17,420 files, 17,420 chunks", "17,418 files, 17,420 chunks. Chunk counts exceed file counts where structural overview/statistics chunks are included in addition to per-file records.")

# 56.
replace("100% of all 250 queries (250/250) have pre-annotated, verified supporting chunk IDs indexed in ChromaDB.", "All 250 queries (250/250) have pre-annotated, verified supporting chunk IDs indexed in ChromaDB; these annotations define the benchmark's retrieval-target set and are not claimed to exhaust every context from which a correct answer could be inferred.")

# 57.
replace_all("ground-truth propositions and supporting chunk identifiers", "answer ground truth and supporting chunk sets")

# 58. Terminology table
term_table = """
| Term                 | Meaning                                                             |
| -------------------- | ------------------------------------------------------------------- |
| Query tier           | Benchmark task category: Tier 1, 2, or 3                            |
| Router intent        | Runtime routing decision: GRAPH, VECTOR, or HYBRID                  |
| Answer ground truth  | Expected factual answer/value                                       |
| Supporting chunk set | Annotated chunks judged sufficient to support the query             |
| Hit@5                | Whether at least one annotated supporting chunk appears in top five |
| End-to-end accuracy  | Whether generated/verified answer matches the benchmark criterion   |

3.1"""
replace("3.1", term_table)

# 59. H1
replace("Primary Pre-specified Hypothesis Test: The primary hypothesis (Canonical Config A vs. Config B overall, N = 200)", "Primary Pre-specified Hypothesis Test: **H1:** The BM25-enabled configuration will achieve higher paired correctness than Dense Only on the 200-query canonical benchmark.\n\nThis primary hypothesis (Canonical Config A vs. Config B overall, N = 200)")
replace("was designated a priori and evaluated independently at α = 0.05 using the exact two-sided McNemar test using the binomial distribution computed directly on paired discordant outcomes. This primary test was not multiplicity-adjusted.", "was designated a priori and evaluated independently at α = 0.05 using the exact two-sided McNemar test using the binomial distribution computed directly on paired discordant outcomes, despite directional expectation. This primary test was not multiplicity-adjusted.")

# 60. McNemar
replace("computed directly on paired discordant outcomes", "computed directly on paired discordant outcomes. Because each query was evaluated by both configurations, correctness outcomes were paired at the query level")

# 61.
replace("For Tier 3, accuracy denotes binary acceptance by the proposition-entailment judge.", "For Tier 3, accuracy denotes binary acceptance by the proposition-entailment judge.")
replace("Tier 3: Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions", "Tier 3: Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions (accuracy denotes binary acceptance by the proposition-entailment judge)")

# 62.
replace("a stratified sample of 30 predictions", "an equal-allocation stratified sample of 30 predictions, comprising 10 predictions from each tier")

# 63.
replace("6.1 Small Subtier Sample Sizes on HeimVision", "6.1 Human Audit Calibration Limitation\n\nBecause the human audit intentionally allocated equal numbers of examples across tiers rather than sampling proportionally to benchmark size, the audit agreement estimate should be interpreted as calibration evidence rather than a population-level estimate of judge accuracy.\n\n6.2 Small Subtier Sample Sizes on HeimVision")

# 64.
replace("potential memorization effects on canonical datasets", "potential prior exposure or memorization effects on canonical datasets")

# 65. done
# 66. done
# 67. done
# 68. done

with open('research_paper.md', 'w') as f:
    f.write(text)

