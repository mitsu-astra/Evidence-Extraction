import re

with open("research_paper.md", "r") as f:
    text = f.read()

# 1. Make §3.6 exactly match Appendix A.2 — GRAPH/VECTOR/HYBRID.
old_intents = r"- VECTOR: General semantic and conceptual questions\.\n- KEYWORD: Exact paths, hashes, extensions, and file sizes\.\n- GRAPH: Ownership, containment, and multi-entity relationships\."
new_intents = r"""- GRAPH: Aggregate counts, filesystem metadata, user accounts, and statistics.
- VECTOR: Specific file paths, hashes, histories, and event timelines.
- HYBRID: Complex forensic reasoning requiring both structural metadata and specific content."""
text = re.sub(old_intents, new_intents, text)

# 2. Remove "deterministic" from the T=0.1 verifier description.
text = text.replace("deterministic Layer-3 verification judge", "Layer-3 verification judge")
text = text.replace("(to ensure deterministic rejection behavior)", "(to ensure consistent rejection behavior)")

# 3. Replace "retrieval quality is necessary but insufficient" with "informative but insufficient."
text = text.replace("retrieval quality is necessary but insufficient", "retrieval quality is informative but insufficient")

# 4. Explicitly state that ground-truth chunk IDs were hidden from inference.
hidden_statement = "Ground-truth chunk annotations were used exclusively for scoring Hit@5 and final evaluation metrics; they were entirely hidden and never supplied to the retrieval or generation components during inference."
if "Ground-truth chunk annotations were used exclusively" not in text:
    # Insert at the end of Section 3.6
    # Wait, the user asked to put it in 3.6? The original implementation plan said "Location: Section 3.6".
    # I'll insert it right after the Fallback Mechanics list.
    text = text.replace("as an unstructured text string.", f"as an unstructured text string.\n\n{hidden_statement}")

# 5. Remove "(Llama-3-70b equivalent)" from the gpt-oss-120b description.
text = text.replace(" (Llama-3-70b equivalent)", "")

with open("research_paper.md", "w") as f:
    f.write(text)
print("Applied 5 final fixes.")
