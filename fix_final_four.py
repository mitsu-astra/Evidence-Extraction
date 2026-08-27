import re

with open("research_paper.md", "r") as f:
    text = f.read()

# 1. Config B explanation
old_b = r"- Config B \(Dense \+ BM25\): Hybrid dense-sparse retrieval with RRF across all\s+queries\."
new_b = "- Config B (Dense + BM25): Hybrid dense-sparse retrieval with RRF. Note that because the router can assign queries to GRAPH intent, and GRAPH fallback defaults directly to dense retrieval, Config B disables BM25 for queries routed to GRAPH. Therefore, Config B is not a uniform Dense+BM25 intervention across all queries, but rather an end-to-end configuration operating under the routing pipeline."
text = re.sub(old_b, new_b, text)

# 2. Ground-truth chunk storage explanation
old_gt = r"Ground-truth chunk annotations were used exclusively for scoring Hit@5 and final evaluation metrics; they were entirely hidden and never supplied to the retrieval or generation components during inference\."
new_gt = "Ground-truth chunk annotations were stored in separate evaluation JSON files entirely disconnected from the ChromaDB and NetworkX data stores. They were used exclusively for scoring Hit@5 and final evaluation metrics; they were entirely hidden and never supplied to the retrieval or generation components during inference."
text = text.replace(old_gt, new_gt)

# 3. Verifier application clarification
# Search for: "The verifier was applied after generation and its verified output,"
# Wait, Section 3.8.3 says "The verifier was applied after generation..."
# Section 3.8.2 says "Tier-3 outputs were evaluated using a deterministic Layer-3 verification judge"
old_ver = "The verifier was applied after generation and its verified output, including the rejection string when applicable, constituted the final answer scored in the evaluation."
new_ver = "The verifier was applied strictly to Tier-3 queries after generation. Its verified output, including the rejection string when applicable, constituted the final answer scored in the evaluation. Tier-1 and Tier-2 queries bypassed the LLM verifier and were scored using exact deterministic string matching."
text = text.replace(old_ver, new_ver)

# 4. Reference 19 reformat
old_ref19 = r"\[19\] J\. Trott et al\., \"Chroma: The AI-native Open-source Embedding\nDatabase,\" 2023\. \[Online\]\. Available: https://github\.com/chroma-core/chroma"
new_ref19 = "[19] Chroma Core, \"Chroma: The AI-native open-source embedding database,\" Software Documentation, 2023. [Online]. Available: https://docs.trychroma.com/"
text = re.sub(old_ref19, new_ref19, text)

with open("research_paper.md", "w") as f:
    f.write(text)
print("Applied final 4 fixes.")
