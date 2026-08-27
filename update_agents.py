import re

# Update .agents/context.md
with open(".agents/context.md", "r") as f:
    text = f.read()

text = text.replace("200-query ground-truth benchmark", "250-query ground-truth benchmark (200 canonical + 50 sequestered)")
text = text.replace("800 system evaluations", "1000 system evaluations")
text = text.replace("Complete 2x2 ablation design (Dense vs. Dense+BM25 vs. Dense+Graph vs. Full Tri-Modal).", 
                    "Evaluation of four end-to-end configurations arranged in a 2x2 configuration matrix.")
text = text.replace("Cohen's Kappa $N=20$ human audit ($\\kappa = 1.000$)", 
                    "Cohen's Kappa $N=30$ human audit ($\\kappa = 0.864$)")
text = re.sub(r"- \*\*Tier 2 \(Keyword Recovery\):\*\* BM25 integration accounts for almost the entirety of the performance gain.*?\n", 
              "- **Tier 2 (Keyword Recovery):** Dense+BM25 defines the non-dominated frontier alongside Dense-only, achieving significant accuracy gains in the sequestered HeimVision dataset (Holm $p=0.0004$) despite the LLM routing architecture preventing pure causal isolation.\n", text)
text = text.replace("2x2 ablation design", "2x2 configuration matrix")

with open(".agents/context.md", "w") as f:
    f.write(text)

# Update .agents/context/paper_context.md
with open(".agents/context/paper_context.md", "r") as f:
    text2 = f.read()

text2 = text2.replace("2. **Secondary Dataset:** `NPS 2008 Jean` (Massive dataset involving over 34,000 files, focusing heavily on document structures, emails, and deep metadata relationships).",
                      "2. **Secondary Dataset:** `NPS 2008 Jean` (Massive dataset involving over 34,000 files).\n3. **Sequestered Dataset:** `HeimVision` (Used strictly for testing generalization, N=50 queries).")
text2 = text2.replace("200-query benchmark", "250-query benchmark")
text2 = text2.replace("Rigorous Ablation Design:", "2x2 Configuration Matrix:")
text2 = text2.replace("800-query experiment (200 queries * 4 configs)", "1000-query experiment (250 queries * 4 configs)")
text2 = text2.replace("Cohen's Kappa ($N=20$)", "Cohen's Kappa ($N=30$, $\\kappa = 0.864$)")
text2 = text2.replace("Exact McNemar two-sided p-value, matched-pairs Odds Ratio, Newcombe 95% Confidence Intervals",
                      "Exact McNemar two-sided p-value with strictly pre-registered Holm-Bonferroni step-down correction for multiplicity")

# Add a rule about methodology
rule = """
## strict Methodological Guidelines for Future Updates
1. **Never claim pure causal ablation**: The system uses a dynamic LLM query intent router. Therefore, configurations are evaluated as "end-to-end system contrasts" rather than isolated components.
2. **Hit@5 vs Accuracy**: Retrieval quality is informative but insufficient. A perfect Hit@5 does not guarantee the LLM will generate the correct answer.
3. **No Pareto-optimality claims**: Use "non-dominated frontier".
4. **Sequestered data integrity**: Ground-truth chunk IDs are strictly hidden from retrieval and generation during inference.
"""
if "## strict Methodological Guidelines" not in text2:
    text2 += "\n" + rule

with open(".agents/context/paper_context.md", "w") as f:
    f.write(text2)
print("Updated .agents context files.")
