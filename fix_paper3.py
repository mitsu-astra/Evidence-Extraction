import re

with open('research_paper.md', 'r') as f:
    text = f.read()

def replace_loose(old_str, new_str, allow_multiple=False):
    global text
    # Build regex that allows any whitespace and optional punctuation between words
    words = re.findall(r'\w+', old_str)
    if not words: return
    
    # We want to match the exact words, separated by non-word characters
    # e.g., word1\W+word2\W+word3
    pattern = r'\W+'.join(words)
    
    # We also need to capture the exact string so we only replace what matches, 
    # but since we are just substituting new_str, it's fine.
    
    matches = list(re.finditer(pattern, text, re.IGNORECASE))
    if not matches:
        print(f"FAILED TO FIND:\n{old_str[:60]}...")
        return
    
    if not allow_multiple and len(matches) > 1:
        print(f"MULTIPLE MATCHES FOR:\n{old_str[:60]}...")
        # Replace only the first one
        text = text[:matches[0].start()] + new_str + text[matches[0].end():]
    else:
        text = re.sub(pattern, new_str, text, count=0 if allow_multiple else 1, flags=re.IGNORECASE)

# Let's apply all the remaining replacements from the user's checklist
replacements = [
    # 13.
    ("Layer-3 verification judge", "Tier-3 proposition-entailment judge", True),
    # 14.
    ("Tier-3 Judge | openai/gpt-oss-120b | Proposition entailment (Groq API)", "Tier-3 Judge | openai/gpt-oss-120b | Proposition entailment (Groq API, temp=0.1)", False),
    # 15.
    ("deterministic judge", "judge", True),
    ("zero-temperature deterministic", "judge", True),
    # 16.
    ("providing preliminary evidence of agreement between the automated judge and human adjudication", "indicating substantial agreement between the automated judge and the blinded human audit in this calibration sample (κ = 0.864)", False),
    # 17.
    ("self-preference bias", "potential model-family bias", True),
    ("self-judging carries a potential self-preference bias", "using the same model family for generation and evaluation introduces a potential model-family bias", False),
    ("self-judging carries a potential model-family bias", "using the same model family for generation and evaluation introduces a potential model-family bias", False), # in case it was already replaced
    # 18.
    ("HAS_USER, and HAS_INSTANCE", "HAS_USER, and HAS_INSTANCE. Graph node counts exceed file/chunk counts because the graph contains both file nodes and structural metadata entities such as filesystem, user, extension-count, and instance nodes", False),
    # 19.
    ("extracts neighbor node attributes, and appends the subgraph metadata to the retrieved context window alongside vector chunks", "extracts attributes from traversed neighbor nodes and appends the resulting structural metadata to the retrieved context alongside vector-retrieved chunks", False),
    # 20.
    ("When injected alongside vector chunks, these broader graph contexts may displace specific evidence chunks, distracting the LLM from exact factual extraction.", "When injected alongside vector chunks, these broader graph contexts could increase contextual competition and potentially reduce the relative salience of specific evidence chunks. This mechanism was not directly measured in the present experiments.", False),
    # 21.
    ("candidate evidence retrieval quality is necessary but insufficient", "candidate evidence retrieval coverage is informative but insufficient to fully characterize downstream answer quality", False),
    # 22.
    ("even when relevant evidence chunks are retrieved in the top 5", "even when an annotated supporting chunk is retrieved in the top 5", False),
    # 23.
    ("Standardize on Dense + BM25 with Reciprocal Rank Fusion for forensic disk image QA", "**Use a BM25-enabled dense-sparse configuration with Reciprocal Rank Fusion as a strong default baseline for forensic disk-image QA, subject to validation on the target corpus and workload.**", False),
    # 24.
    ("Do not assume that graph augmentation improves forensic QA; evaluate it against a strong dense-sparse baseline under the target workload, as graph traversal introduces substantial latency (over 2×) without demonstrating accuracy gains on this benchmark", "Do not assume that graph augmentation improves forensic QA. In this implementation, graph-enabled configurations incurred approximately 1.45×–1.46× latency in the dual-component comparison and 2.08×–2.27× latency in the all-backend configuration without demonstrating an accuracy advantage", False),
    # 25.
    ("four end-to-end system configurations within a unified RAG framework", "four end-to-end availability configurations within a unified RAG framework, defined by whether BM25 and graph retrieval are available to the shared query-routing pipeline", False),
    # 31.
    ("especially in larger heterogeneous corpora", "particularly in the evaluated larger corpora with strong lexical retrieval demands", False),
    # 37.
    ("adding Graph to Dense+BM25 was associated with a decrease from 40.0% (4/10) to 30.0% (3/10) (1 loss, 0 wins, exact binomial; reported descriptively)", "Config D achieved 30.0% versus 40.0% for Config B; this difference is descriptive because the two configurations can invoke different retrieval paths under the shared router", False),
    # 39.
    ("while adding only 10%--12% latency overhead", "while increasing measured mean end-to-end latency by approximately 10%–12%", False),
    ("while adding only 10%–12% latency overhead", "while increasing measured mean end-to-end latency by approximately 10%–12%", False),
    # 44.
    ("graph-augmented retrieval on relational queries", "graph-enabled retrieval on queries requiring relational or multi-artifact reasoning", True),
    # 46.
    ("Exact substring matching. If the model outputs the rejection string, or if the string is contained within the output, the answer is flagged as a hallucination", "The verifier output was checked for the rejection string using the pre-specified substring rule", False),
    # 49.
    ("statistically significant improvement across query types", "statistically significant overall canonical improvement", True),
    # 54.
    ("full forensic disk image corpora", "parsed forensic report corpora derived from complete disk images", True),
    ("full forensic disk-image corpora", "parsed forensic report corpora derived from complete disk images", True),
    # 61.
    ("Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions", "Evaluated using openai/gpt-oss-120b as an automated proposition entailment judge with explicit rubric instructions (accuracy denotes binary acceptance by the proposition-entailment judge)", False),
    
    # 50. Conclusion
    ("This paper presented an empirical evaluation of hybrid dense-sparse retrieval versus graph-augmented RAG across 250 queries grounded in three forensic disk images (Jimmy Wilson, NPS Jean, and HeimVision DVR). Our results demonstrate that: 1. Dense + BM25 hybrid retrieval achieves statistically significant accuracy gains over dense retrieval in the pre-specified primary test on canonical data (p = 0.0072) and in sequestered IoT testing (Holm-adjusted p = 0.0004). 2. Graph-augmented retrieval did not demonstrate an accuracy benefit on relational queries in the evaluated implementation, while imposing a 2.08×--2.27× latency penalty in the full tri-component configuration. 3. Both Config A and Config B define the non-dominated frontier, with Dense + BM25 providing the most favorable accuracy–latency trade-off for digital forensic question answering.", 
    "This study presented an empirical evaluation of dense-only, BM25-enabled, graph-enabled, and all-backend retrieval configurations for digital forensic question answering across 250 grounded queries from three forensic disk-image corpora.\n\nFirst, the BM25-enabled configuration achieved higher end-to-end accuracy than Dense Only on the pre-specified 200-query canonical benchmark, increasing accuracy from 50.5% to 57.0%. The paired difference was statistically significant under the exact two-sided McNemar test (p = 0.0072). The same configuration achieved a larger improvement on the sequestered HeimVision corpus, increasing accuracy from 12.0% to 42.0% (Holm-adjusted p = 0.0004).\n\nSecond, BM25-enabled retrieval also improved candidate-evidence coverage, increasing overall Hit@5 from 38.8% to 48.4% and HeimVision Hit@5 from 18.0% to 46.0%. These retrieval and end-to-end results indicate that lexical retrieval can be particularly valuable for forensic workloads containing exact paths, identifiers, hashes, filenames, and other corpus-specific lexical signals.\n\nThird, graph-enabled configurations did not demonstrate an accuracy advantage in the evaluated implementation. Graph-enabled retrieval increased measured latency substantially, with the graph-only augmentation configuration requiring approximately 1.45×–1.46× the Dense Only latency and the all-backend configuration requiring approximately 2.08×–2.27×. These results should be interpreted as evidence about the evaluated graph construction, traversal, routing, and context-integration design rather than as evidence that graph retrieval is universally ineffective.\n\nFinally, the observed accuracy–latency frontier consisted of Dense Only as the fastest configuration and the BM25-enabled configuration as the highest-accuracy configuration. Under the evaluated workload, the BM25-enabled configuration therefore provides the strongest empirical accuracy–latency trade-off, while graph augmentation warrants further investigation with improved graph construction, routing, and context-integration strategies.", False)
]

for old, new, multiple in replacements:
    replace_loose(old, new, multiple)

with open('research_paper.md', 'w') as f:
    f.write(text)

