import re

with open("research_paper.md", "r") as f:
    text = f.read()

# 1. Holm-Bonferroni values in Section 3.10
old_list_pattern = r"1\. HeimVision A vs\. D Overall.*?7\. Canonical Tier-1 A vs\. B[^\n]*"
new_list = """1. HeimVision A vs. B Overall (N=50, raw p = 0.000061, adjusted p = 0.0004)
2. HeimVision A vs. D Overall (N=50, raw p = 0.000244, adjusted p = 0.0015)
3. HeimVision Tier-1 A vs. B (N=15, raw p = 0.003906, adjusted p = 0.0195)
4. Canonical A vs. D Overall (N=200, raw p = 0.041389, adjusted p = 0.1656)
5. Canonical Tier-1 A vs. B (N=40, raw p = 0.125000, adjusted p = 0.3750)
6. HeimVision Tier-2 A vs. B (N=25, raw p = 0.125000, adjusted p = 0.3750)
7. Canonical A vs. C Overall (N=200, raw p = 1.000000, adjusted p = 1.0000)"""
text = re.sub(old_list_pattern, new_list, text, flags=re.DOTALL)

# In case the old list was still the 1.0000 list:
old_list_pattern2 = r"1\. HeimVision A vs\. B Overall \(N=50, raw p = 6\.1035 × 10⁻⁵.*?7\. Canonical A vs\. C Overall[^\n]*"
text = re.sub(old_list_pattern2, new_list, text, flags=re.DOTALL)

# Table 4.1 and 4.3 A vs D adjusted p 0.1250 -> 0.1656
text = text.replace("p = 0.1250 (ns)", "p = 0.1656 (ns)")

# 2. Intro Component ablation claim
text = text.replace("controlled 2×2 component-ablation configuration study", 
                    "controlled evaluation of four end-to-end configurations arranged in a 2×2 configuration matrix")
text = text.replace("controlled 2x2 component-ablation configuration study", 
                    "controlled evaluation of four end-to-end configurations arranged in a 2×2 configuration matrix")

# 3. Component Difference wording
text = text.replace("BM25 Component Difference", "BM25-associated system contrast")
text = text.replace("Graph Component Difference", "Graph-associated system contrast")
text = text.replace("These effects are reported descriptively", "These descriptive contrasts should not be interpreted as causal component effects because routing and fallback behavior differ across configurations. They are reported descriptively")

# 4. Kappa calibration
text = text.replace("κ = 0.862", "κ = 0.864")
text = text.replace("confirming strong alignment with human expert assessment", "providing preliminary evidence of agreement between the automated judge and human adjudication")

# 5. Appendix A naming
text = text.replace("6. Appendix: LLM Prompts and Routing Implementations", "Appendix A. LLM Prompts and Routing Implementations")
text = text.replace("6.1 Tier-3 Verification Prompt", "A.1 Tier-3 Verification Prompt")

# 6. Verifier ambiguity
# Old: "The post-generation consistency verifier is an automated evaluation metric component; during live inference, answers are generated directly from retrieved context without recursive self-correction."
# Or: "The post-generation verifier evaluates the answer against the retrieved chunks. If verification fails, the system returns a failure state rather than regenerating. All reported end-to-end accuracies reflect this single-pass, verified generation output."
verifier_pattern = r"The post-generation consistency verifier.*?without recursive self-correction\."
verifier_replacement = "The verifier was applied after generation and its verified output, including the rejection string when applicable, constituted the final answer scored in the evaluation."
text = re.sub(verifier_pattern, verifier_replacement, text, flags=re.DOTALL)

verifier_pattern2 = r"The post-generation verifier evaluates the answer against the retrieved chunks.*?verified generation output\."
text = re.sub(verifier_pattern2, verifier_replacement, text, flags=re.DOTALL)

# 7. Appendix - generation passes through
text = text.replace("all generation passes through a deterministic Layer-3 verifier", "Tier-3 outputs were evaluated using a deterministic Layer-3 verification judge")

# 8. Balanced Representation
text = re.sub(r"Queries are evenly balanced across systems, user profiles, system directories, and video storage partitions\.", "", text)
text = text.replace("balanced across systems, user profiles, system directories, and video storage partitions.", "")
text = text.replace("Queries are evenly balanced across systems, user profiles, system directories, and video storage partitions", "")

# 9. Intro causal-ish language
text = text.replace("to evaluate the empirical contributions of dense, sparse, and graph retrieval components", "to evaluate the empirical performance differences among end-to-end retrieval configurations incorporating dense, sparse, and graph retrieval")

# 10. 5.3 Rename
text = text.replace("5.3 The Retrieval–Generation Gap and Operational Distinctions", "5.3 Retrieval Coverage and Downstream Answer Accuracy")
text = text.replace("5.3 The Retrieval-Generation Gap and Operational Distinctions", "5.3 Retrieval Coverage and Downstream Answer Accuracy")
text = text.replace("5.3 Retrieval-Generation Gap", "5.3 Retrieval Coverage and Downstream Answer Accuracy")

# 11. Section 5.1 qualification
old_51 = r"A plausible explanation is that thousands of unrelated file records share broad semantic characteristics.*?this interpretation remains provisional\."
new_51 = "A plausible explanation is that larger corpora contain more records with overlapping semantic characteristics, increasing retrieval competition; however, embedding-space dispersion and retrieval-score distributions were not directly measured, so this interpretation remains provisional."
text = re.sub(r"A plausible explanation is that thousands.*?this interpretation remains provisional\.", new_51, text, flags=re.DOTALL)

# 12. RQ2 rewrite
rq2_pattern = r"RQ2: Under what conditions does graph-augmented retrieval provide measurable benefits.*?\?"
new_rq2 = "RQ2: Does graph-augmented retrieval demonstrate measurable benefits for the evaluated relational forensic queries, and do those benefits justify its latency overhead?"
text = re.sub(rq2_pattern, new_rq2, text)

# 13. Conclusion overgeneralize
old_concl = "Dense + BM25 hybrid retrieval achieves statistically significant accuracy gains over Dense-only retrieval"
new_concl = "Dense + BM25 achieved statistically significant accuracy gains over Dense-only in the pre-specified canonical comparison and in the sequestered HeimVision comparison"
text = text.replace(old_concl, new_concl)

# 14. Reproducibility details for Appendix A
app_details = """
The verification prompt was executed via the Groq API using the `openai/gpt-oss-120b` (Llama-3-70b equivalent) identifier with the following reproducibility parameters:
- Temperature: `0.1` (to ensure deterministic rejection behavior)
- Max tokens: `4000`
- Response parsing: Exact substring matching. If the model outputs the rejection string, or if the string is contained within the output, the answer is flagged as a hallucination.
- Any `<think>` reasoning tokens generated by the model are automatically stripped before final string comparison.
"""
if "The verification prompt was executed via" not in text:
    text = text.replace("The exact prompt template is:", "The exact prompt template is:\n" + app_details)

with open("research_paper.md", "w") as f:
    f.write(text)
print("Finished rewriting research_paper.md")
