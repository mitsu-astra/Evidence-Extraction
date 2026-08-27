with open("research_paper.md", "r") as f:
    text = f.read()

# Replace causal phrasing in the abstract
text = text.replace("Across individual corpora, BM25 provides the\nlargest accuracy gains",
                    "Across individual corpora, the BM25-enabled configuration demonstrated the\nlargest accuracy differences")

# Replace causal phrasing in Section 4.2
text = text.replace("Confirming that dense-sparse hybrid retrieval provides a statistically\nsignificant performance increase",
                    "Confirming that the BM25-enabled end-to-end configuration demonstrated a statistically\nsignificant performance difference")

# Replace causal phrasing in Section 5.1 (HeimVision)
text = text.replace("On the 17,420-chunk HeimVision corpus, BM25 substantially improves candidate\nretrieval",
                    "On the 17,420-chunk HeimVision corpus, the BM25-enabled configuration demonstrated substantially higher candidate\nretrieval")

# Replace causal phrasing in Section 5.1 (Hit@5)
text = text.replace("BM25 improves Hit@5 from 38.80% to 48.40% (+9.60 pp).",
                    "The BM25-enabled configuration achieved a Hit@5 of 48.40%, up from 38.80% (+9.60 pp).")

with open("research_paper.md", "w") as f:
    f.write(text)
print("Updated causal remnants.")
