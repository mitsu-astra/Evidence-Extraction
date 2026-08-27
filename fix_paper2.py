import re

def fuzzy_replace(text, old_text, new_text):
    old_words = old_text.strip().split()
    if not old_words: return text
    
    # Build a regex pattern that matches the words separated by any whitespace
    pattern = r'\s+'.join(re.escape(w) for w in old_words)
    
    if re.search(pattern, text):
        return re.sub(pattern, new_text, text, count=1)
    else:
        print(f"FAILED TO FIND:\n{old_text[:60]}...")
        return text

with open('research_paper.md', 'r') as f:
    content = f.read()

replacements = [
    (
        "Tier-3 Judge | openai/gpt-oss-120b | Proposition entailment (Groq API)",
        "Tier-3 Judge | openai/gpt-oss-120b | Proposition entailment (Groq API, temp=0.1)"
    ),
    (
        "Context-grounded answer synthesis via openai/gpt-oss-120b (temperature 0.0).",
        "Context-grounded answer synthesis via openai/gpt-oss-120b (temperature 0.0)."
    ),
    (
        "deterministic judge",
        "judge"
    ),
    (
        "zero-temperature deterministic",
        "judge"
    ),
    (
        "self-judging carries a potential self-preference bias",
        "using the same model family for generation and evaluation introduces a potential model-family bias"
    ),
    (
        "four end-to-end system configurations within a unified RAG framework:",
        "four end-to-end availability configurations within a unified RAG framework, defined by whether BM25 and graph retrieval are available to the shared query-routing pipeline:"
    ),
    (
        "especially in larger heterogeneous corpora",
        "particularly in the evaluated larger corpora with strong lexical retrieval demands"
    ),
    (
        "graph-augmented retrieval on relational queries",
        "graph-enabled retrieval on queries requiring relational or multi-artifact reasoning"
    ),
    (
        "statistically significant improvement across query types",
        "statistically significant overall canonical improvement"
    ),
    (
        "17,418 files, 17,420 chunks",
        "17,418 files, 17,420 chunks. Chunk counts exceed file counts where structural overview/statistics chunks are included in addition to per-file records."
    ),
    (
        "Tier 3: Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions",
        "Tier 3: Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions (accuracy denotes binary acceptance by the proposition-entailment judge)"
    )
]

for old, new in replacements:
    content = fuzzy_replace(content, old, new)

# Conclusion
old_conclusion = r"7. Conclusion\n\nThis paper presented an empirical evaluation of hybrid dense-sparse\nretrieval versus graph-augmented RAG across 250 queries grounded in three\nforensic disk images (Jimmy Wilson, NPS Jean, and HeimVision DVR).\n\nOur results demonstrate that:\n1. Dense + BM25 hybrid retrieval achieves statistically significant\naccuracy gains over dense retrieval in the pre-specified primary test on\ncanonical data (p = 0.0072) and in sequestered IoT testing (Holm-adjusted\np = 0.0004).\n2. Graph-augmented retrieval did not demonstrate an accuracy benefit on\nrelational queries in the evaluated implementation, while imposing a\n2.08×--2.27× latency penalty in the full tri-component configuration.\n3. Both Config A and Config B define the non-dominated frontier, with\nDense + BM25 providing the most favorable accuracy–latency trade-off for\ndigital forensic question answering."

new_conclusion = """7. Conclusion

This study presented an empirical evaluation of dense-only, BM25-enabled, graph-enabled, and all-backend retrieval configurations for digital forensic question answering across 250 grounded queries from three forensic disk-image corpora.

First, the BM25-enabled configuration achieved higher end-to-end accuracy than Dense Only on the pre-specified 200-query canonical benchmark, increasing accuracy from 50.5% to 57.0%. The paired difference was statistically significant under the exact two-sided McNemar test (p = 0.0072). The same configuration achieved a larger improvement on the sequestered HeimVision corpus, increasing accuracy from 12.0% to 42.0% (Holm-adjusted p = 0.0004).

Second, BM25-enabled retrieval also improved candidate-evidence coverage, increasing overall Hit@5 from 38.8% to 48.4% and HeimVision Hit@5 from 18.0% to 46.0%. These retrieval and end-to-end results indicate that lexical retrieval can be particularly valuable for forensic workloads containing exact paths, identifiers, hashes, filenames, and other corpus-specific lexical signals.

Third, graph-enabled configurations did not demonstrate an accuracy advantage in the evaluated implementation. Graph-enabled retrieval increased measured latency substantially, with the graph-only augmentation configuration requiring approximately 1.45×–1.46× the Dense Only latency and the all-backend configuration requiring approximately 2.08×–2.27×. These results should be interpreted as evidence about the evaluated graph construction, traversal, routing, and context-integration design rather than as evidence that graph retrieval is universally ineffective.

Finally, the observed accuracy–latency frontier consisted of Dense Only as the fastest configuration and the BM25-enabled configuration as the highest-accuracy configuration. Under the evaluated workload, the BM25-enabled configuration therefore provides the strongest empirical accuracy–latency trade-off, while graph augmentation warrants further investigation with improved graph construction, routing, and context-integration strategies."""

content = fuzzy_replace(content, old_conclusion, new_conclusion)

with open('research_paper.md', 'w') as f:
    f.write(content)
